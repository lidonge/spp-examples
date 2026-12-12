// Differential oracle driver: runs command sequences against the ORIGINAL eShop Ordering.Domain classes (Order, OrderItem, Buyer, PaymentMethod).
// stdin: one JSON object per line   {"id":..,"kind":"order"|"buyer", "create":{..}, "cmds":[{"op":..,..}, ..]}
// stdout: one JSON object per line  {"id":..,"create":{state,events,exception}, "steps":[{"cmd":..,"before":state,"after":state,"events":[..],"exception":null|{type,message},"result":..}]}
// A command that throws leaves the aggregate exactly as the original code left it (partial updates included); "partial":true marks a throwing command that changed state.
using System.Globalization;
using System.Reflection;
using System.Text.Json;
using System.Text.Json.Nodes;
using eShop.Ordering.Domain.AggregatesModel.BuyerAggregate;
using eShop.Ordering.Domain.AggregatesModel.OrderAggregate;
using eShop.Ordering.Domain.Events;
using eShop.Ordering.Domain.Seedwork;

static class P
{
    static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
    static decimal D(JsonNode n) => decimal.Parse(n.GetValue<string>(), NumberStyles.Float, Inv);
    static string S(JsonNode n) => n == null ? null : n.GetValue<string>();
    static int? NI(JsonNode n) => n == null ? null : n.GetValue<int>();
    static JsonNode J(string s) => s == null ? null : JsonValue.Create(s);
    static FieldInfo F(Type t, string name) { for (var x = t; x != null; x = x.BaseType) { var f = x.GetField(name, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public); if (f != null) return f; } throw new Exception(name); }

    static JsonObject OrderState(Order o)
    {
        var items = new JsonArray();
        foreach (var i in o.OrderItems)
            items.Add(new JsonObject { ["productId"] = i.ProductId, ["productName"] = i.ProductName, ["unitPrice"] = i.UnitPrice.ToString(Inv), ["discount"] = i.Discount.ToString(Inv), ["units"] = i.Units });
        return new JsonObject { ["orderId"] = o.Id, ["status"] = o.OrderStatus.ToString(), ["description"] = J(o.Description), ["buyerId"] = o.BuyerId, ["paymentId"] = o.PaymentId, ["items"] = items };
    }
    static JsonObject BuyerState(Buyer b)
    {
        var ms = new JsonArray();
        foreach (var p in b.PaymentMethods)
            ms.Add(new JsonObject { ["alias"] = J((string)F(typeof(PaymentMethod), "_alias").GetValue(p)), ["token"] = J((string)F(typeof(PaymentMethod), "_paymentToken").GetValue(p)) });
        return new JsonObject { ["identity"] = J(b.IdentityGuid), ["name"] = J(b.Name), ["methods"] = ms };
    }
    static JsonArray Events(Entity e, Buyer buyer = null)
    {
        var a = new JsonArray();
        if (e.DomainEvents != null)
            foreach (var ev in e.DomainEvents)
                a.Add(ev switch
                {
                    OrderStartedDomainEvent s => new JsonObject { ["type"] = "OrderStarted", ["userId"] = J(s.UserId), ["userName"] = J(s.UserName), ["paymentToken"] = J(s.PaymentToken) },
                    OrderStatusChangedToAwaitingValidationDomainEvent x => new JsonObject { ["type"] = "AwaitingValidation", ["orderId"] = x.OrderId, ["itemCount"] = x.OrderItems.Count() },
                    OrderStatusChangedToStockConfirmedDomainEvent x => new JsonObject { ["type"] = "StockConfirmed", ["orderId"] = x.OrderId },
                    OrderStatusChangedToPaidDomainEvent x => new JsonObject { ["type"] = "Paid", ["orderId"] = x.OrderId, ["itemCount"] = x.OrderItems.Count() },
                    OrderShippedDomainEvent x => new JsonObject { ["type"] = "Shipped", ["orderId"] = x.Order.Id },
                    OrderCancelledDomainEvent x => new JsonObject { ["type"] = "Cancelled", ["orderId"] = x.Order.Id },
                    BuyerAndPaymentMethodVerifiedDomainEvent x => new JsonObject { ["type"] = "BuyerAndPaymentMethodVerified", ["orderId"] = x.OrderId, ["paymentIndex"] = buyer.PaymentMethods.ToList().IndexOf(x.Payment) },
                    _ => throw new Exception("unknown event " + ev.GetType())
                });
        e.ClearDomainEvents();
        return a;
    }
    static JsonObject Exc(Exception ex) => ex == null ? null : new JsonObject { ["type"] = ex.GetType().Name, ["message"] = ex.Message };

    static void Main()
    {
        string line;
        while ((line = Console.ReadLine()) != null)
        {
            if (line.Trim() == "") continue;
            var req = JsonNode.Parse(line);
            var res = new JsonObject { ["id"] = J(S(req["id"])) };
            var steps = new JsonArray();
            var kind = S(req["kind"]);
            var c = req["create"];
            Order order = null; Buyer buyer = null; Exception cex = null;
            try
            {
                if (kind == "order")
                {
                    var a = new Address(S(c["street"]), S(c["city"]), S(c["state"]), S(c["country"]), S(c["zip"]));
                    order = new Order(S(c["userId"]), S(c["userName"]), a, S(c["paymentToken"]), NI(c["buyerId"]), NI(c["paymentMethodId"]));
                    typeof(Entity).GetProperty("Id").SetValue(order, c["orderId"].GetValue<int>());   // EF assigns the id; fixed here
                }
                else buyer = new Buyer(S(c["identity"]), S(c["name"]));
            }
            catch (Exception ex) { cex = ex; }
            res["create"] = new JsonObject { ["state"] = cex != null ? null : (kind == "order" ? OrderState(order) : BuyerState(buyer)), ["events"] = cex != null ? new JsonArray() : (kind == "order" ? Events(order) : Events(buyer, buyer)), ["exception"] = Exc(cex) };
            if (cex == null)
                foreach (var cmd in req["cmds"].AsArray())
                {
                    var before = kind == "order" ? OrderState(order) : BuyerState(buyer);
                    var beforeText = before.ToJsonString();
                    Exception ex = null; JsonNode result = null;
                    try
                    {
                        switch (S(cmd["op"]))
                        {
                            case "addItem": order.AddOrderItem(cmd["productId"].GetValue<int>(), S(cmd["productName"]), D(cmd["unitPrice"]), D(cmd["discount"]), S(cmd["pictureUrl"]), cmd["units"].GetValue<int>()); break;
                            case "paymentVerified": order.SetPaymentMethodVerified(cmd["buyerId"].GetValue<int>(), cmd["paymentId"].GetValue<int>()); break;
                            case "awaitingValidation": order.SetAwaitingValidationStatus(); break;
                            case "stockConfirmed": order.SetStockConfirmedStatus(); break;
                            case "paid": order.SetPaidStatus(); break;
                            case "shipped": order.SetShippedStatus(); break;
                            case "cancelled": order.SetCancelledStatus(); break;
                            case "stockRejected": order.SetCancelledStatusWhenStockIsRejected(cmd["rejected"].AsArray().Select(x => x.GetValue<int>()).ToList()); break;
                            case "total": result = order.GetTotal().ToString(Inv); break;
                            case "verifyPayment":
                                var pm = buyer.VerifyOrAddPaymentMethod(S(cmd["alias"]), S(cmd["token"]), cmd["orderId"].GetValue<int>());
                                result = buyer.PaymentMethods.ToList().IndexOf(pm); break;
                            default: throw new Exception("bad op");
                        }
                    }
                    catch (Exception e) { ex = e; }
                    var after = kind == "order" ? OrderState(order) : BuyerState(buyer);
                    var st = new JsonObject { ["cmd"] = cmd.DeepClone(), ["before"] = before, ["after"] = after, ["events"] = Events(kind == "order" ? order : buyer, buyer), ["exception"] = Exc(ex), ["result"] = result };
                    if (ex != null && after.ToJsonString() != beforeText) st["partial"] = true;
                    steps.Add(st);
                }
            res["steps"] = steps;
            Console.WriteLine(res.ToJsonString());
        }
    }
}
