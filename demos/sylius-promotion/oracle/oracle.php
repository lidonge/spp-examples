<?php
// Oracle: runs the ORIGINAL Sylius v2.3.3 promotion classes (PromotionProcessor, PromotionRulesEligibilityChecker, PromotionApplicator, the six rule checkers,
// the five action commands, UnitsPromotionAdjustmentsApplicator, Integer/ProportionalInteger/MinimumPrice distributors, price range/taxon/product filters,
// and the Core/Order models Order, OrderItem, OrderItemUnit, Adjustment, Shipment, ProductVariant, ChannelPricing) on carts read from jsonl.
// Stubs only for persistence / container: the pre-qualified promotions provider (= repository query ORDER BY priority DESC; cases list promotions in that order),
// OrderRepository::countByCustomer (nth order rule), the lowest-price display checker (display only, unused by calculate()).
// Usage (in docker, tools/run-oracle.sh): php oracle.php cases.jsonl expected.jsonl
declare(strict_types=1);
error_reporting(E_ALL & ~E_USER_DEPRECATED & ~E_DEPRECATED);
require '/w/vendor/autoload.php';

use Sylius\Component\Core\Model\{Adjustment, AdjustmentInterface, CatalogPromotion, Channel, ChannelPricing, Customer, Order, OrderItem, OrderItemUnit, Product, ProductTaxon, ProductVariant, Promotion, Shipment, Taxon};
use Sylius\Component\Customer\Model\CustomerGroup;
use Sylius\Component\Promotion\Model\{PromotionRule, PromotionAction, PromotionSubjectInterface};
use Sylius\Component\Promotion\Provider\PreQualifiedPromotionsProviderInterface;
use Sylius\Component\Promotion\Processor\PromotionProcessor;
use Sylius\Component\Promotion\Checker\Eligibility\PromotionRulesEligibilityChecker;
use Sylius\Component\Promotion\Action\PromotionApplicator;
use Sylius\Component\Promotion\Checker\Comparison\ComparisonOperatorMatcher;
use Sylius\Component\Core\Promotion\Checker\Rule\{CartQuantityRuleChecker, ItemTotalRuleChecker, NthOrderRuleChecker, HasTaxonRuleChecker, CustomerGroupRuleChecker, ContainsProductRuleChecker};
use Sylius\Component\Core\Promotion\Action\{FixedDiscountPromotionActionCommand, PercentageDiscountPromotionActionCommand, UnitFixedDiscountPromotionActionCommand, UnitPercentageDiscountPromotionActionCommand, ShippingPercentageDiscountPromotionActionCommand};
use Sylius\Component\Core\Promotion\Applicator\UnitsPromotionAdjustmentsApplicator;
use Sylius\Component\Core\Promotion\Filter\{PriceRangeFilter, TaxonFilter, ProductFilter};
use Sylius\Component\Core\Distributor\{IntegerDistributor, ProportionalIntegerDistributor, MinimumPriceDistributor};
use Sylius\Component\Core\Calculator\ProductVariantPriceCalculator;
use Sylius\Component\Core\Checker\ProductVariantLowestPriceDisplayCheckerInterface;
use Sylius\Component\Core\Repository\OrderRepositoryInterface;
use Sylius\Component\Order\Factory\AdjustmentFactory;
use Sylius\Resource\Factory\Factory;
use Sylius\Component\Registry\ServiceRegistry;
use Sylius\Component\Promotion\Checker\Rule\RuleCheckerInterface;
use Sylius\Component\Promotion\Action\PromotionActionCommandInterface;

final class GivenPromotions implements PreQualifiedPromotionsProviderInterface {
    public array $list = [];
    public function getPromotions(PromotionSubjectInterface $subject): array { return $this->list; }
}

// persistence stub: OrderRepositoryInterface, countByCustomer = previous orders of the case's customer, every other method throws
function stubRepo(): object {
    $r = new ReflectionClass(OrderRepositoryInterface::class); $m = [];
    foreach ($r->getMethods() as $f) {
        $ps = [];
        foreach ($f->getParameters() as $p) {
            $ps[] = ($p->hasType() ? $p->getType() . ' ' : '') . ($p->isVariadic() ? '...' : '') . '$' . $p->getName()
                  . ($p->isOptional() && !$p->isVariadic() ? ' = ' . var_export($p->isDefaultValueAvailable() ? $p->getDefaultValue() : null, true) : '');
        }
        $rt = $f->hasReturnType() ? ': ' . $f->getReturnType() : '';
        $body = $f->getName() === 'countByCustomer' ? 'return $GLOBALS["NTH_COUNT"];' : 'throw new LogicException("repo");';
        $m[] = 'public ' . ($f->isStatic() ? 'static ' : '') . 'function ' . $f->getName() . '(' . implode(', ', $ps) . ')' . $rt . ' { ' . $body . ' }';
    }
    return eval('return new class implements \\' . OrderRepositoryInterface::class . " {\n" . implode("\n", $m) . "\n};");
}
$display = new class implements ProductVariantLowestPriceDisplayCheckerInterface {
    public function isLowestPriceDisplayable(\Sylius\Component\Core\Model\ProductVariantInterface $productVariant, array $context): bool { return false; }
};

$matcher = new ComparisonOperatorMatcher();
$rules = new ServiceRegistry(RuleCheckerInterface::class);
$rules->register('cart_quantity', new CartQuantityRuleChecker($matcher));
$rules->register('item_total', new ItemTotalRuleChecker($matcher));
$rules->register('nth_order', new NthOrderRuleChecker(stubRepo()));
$rules->register('has_taxon', new HasTaxonRuleChecker());
$rules->register('customer_group', new CustomerGroupRuleChecker());
$rules->register('contains_product', new ContainsProductRuleChecker());

$adjFactory = new Factory(Adjustment::class);
$proportional = new ProportionalIntegerDistributor();
$minimum = new MinimumPriceDistributor($proportional);
$unitsApplicator = new UnitsPromotionAdjustmentsApplicator(new AdjustmentFactory($adjFactory), new IntegerDistributor());
$priceRange = new PriceRangeFilter(new ProductVariantPriceCalculator($display));
$actions = new ServiceRegistry(PromotionActionCommandInterface::class);
// same wiring as CoreBundle config/services/promotion.php (the minimum price distributor is passed)
$actions->register('order_fixed_discount', new FixedDiscountPromotionActionCommand($proportional, $unitsApplicator, $minimum));
$actions->register('order_percentage_discount', new PercentageDiscountPromotionActionCommand($proportional, $unitsApplicator, $minimum));
$actions->register('unit_fixed_discount', new UnitFixedDiscountPromotionActionCommand($adjFactory, $priceRange, new TaxonFilter(), new ProductFilter()));
$actions->register('unit_percentage_discount', new UnitPercentageDiscountPromotionActionCommand($adjFactory, $priceRange, new TaxonFilter(), new ProductFilter()));
$actions->register('shipping_percentage_discount', new ShippingPercentageDiscountPromotionActionCommand($adjFactory));

$provider = new GivenPromotions();
$processor = new PromotionProcessor($provider, new PromotionRulesEligibilityChecker($rules), new PromotionApplicator($actions));

function setId(object $o, int $id): void { $p = new ReflectionProperty($o, 'id'); $p->setValue($o, $id); }

$in = fopen($argv[1], 'r'); $out = fopen($argv[2], 'w'); $errors = 0;
while (($line = fgets($in)) !== false) {
    if (trim($line) === '') continue;
    $c = json_decode($line, true);
    try {
        $channel = new Channel(); $channel->setCode($c['channel']);
        $order = new Order(); $order->setChannel($channel); $order->setCurrencyCode('USD');
        if ($c['customer'] !== null) {
            $cu = new Customer();
            if ($c['customer']['id'] !== null) setId($cu, $c['customer']['id']);
            if ($c['customer']['group'] !== null) { $g = new CustomerGroup(); $g->setCode($c['customer']['group']); $cu->setGroup($g); }
            $order->setCustomer($cu);
            $GLOBALS['NTH_COUNT'] = $c['customer']['orders'];
        }
        $units = [];
        foreach ($c['items'] as $n => $it) {
            $product = new Product(); $product->setCode($it['product']);
            foreach ($it['taxons'] as $tc) { $t = new Taxon(); $t->setCode($tc); $pt = new ProductTaxon(); $pt->setTaxon($t); $product->addProductTaxon($pt); }
            $variant = new ProductVariant(); $variant->setCode($it['product'] . '-V'); $product->addVariant($variant);
            $cp = new ChannelPricing(); $cp->setChannelCode($c['channel']); $cp->setPrice($it['price']); $cp->setMinimumPrice($it['minPrice']);
            if ($it['catalog']) { $cat = new CatalogPromotion(); $cat->setCode('CAT' . $n); $cp->addAppliedPromotion($cat); }
            $variant->addChannelPricing($cp);
            $item = new OrderItem(); $item->setVariant($variant); $item->setUnitPrice($it['price']);
            for ($q = 0; $q < $it['qty']; $q++) { $units[] = new OrderItemUnit($item); }
            $order->addItem($item);
        }
        $ships = [];
        foreach ($c['shipping'] as $amount) {
            $s = new Shipment(); $order->addShipment($s);
            $a = new Adjustment(); $a->setType(AdjustmentInterface::SHIPPING_ADJUSTMENT); $a->setAmount($amount); $s->addAdjustment($a);
            $ships[] = $s;
        }
        $promos = [];
        foreach ($c['promotions'] as $k => $p) {
            $pr = new Promotion(); $pr->setCode($p['code']); $pr->setName($p['code']); $pr->setExclusive($p['exclusive']); $pr->setAppliesToDiscounted($p['discounted']);
            foreach ($p['rules'] as $r) { $ru = new PromotionRule(); $ru->setType($r['type']); $ru->setConfiguration($r['configuration']); $pr->addRule($ru); }
            foreach ($p['actions'] as $a) { $ac = new PromotionAction(); $ac->setType($a['type']); $ac->setConfiguration($a['configuration']); $pr->addAction($ac); }
            $promos[] = $pr;
        }
        $provider->list = $promos;
        $processor->process($order);

        $e = ['itemsTotal' => $order->getItemsTotal()];
        $byCode = [];
        foreach ($units as $u => $unit) {
            $e["units.$u.ord"] = $unit->getAdjustmentsTotal(AdjustmentInterface::ORDER_PROMOTION_ADJUSTMENT);
            $e["units.$u.unit"] = $unit->getAdjustmentsTotal(AdjustmentInterface::ORDER_UNIT_PROMOTION_ADJUSTMENT);
            $e["units.$u.total"] = $unit->getTotal();
            foreach ($unit->getAdjustments() as $a) { $byCode[$a->getOriginCode()] = ($byCode[$a->getOriginCode()] ?? 0) + $a->getAmount(); }
        }
        foreach ($ships as $k => $s) {
            $e["ships.$k.adj"] = $s->getAdjustmentsTotal(AdjustmentInterface::ORDER_SHIPPING_PROMOTION_ADJUSTMENT);
            foreach ($s->getAdjustments(AdjustmentInterface::ORDER_SHIPPING_PROMOTION_ADJUSTMENT) as $a) { $byCode[$a->getOriginCode()] = ($byCode[$a->getOriginCode()] ?? 0) + $a->getAmount(); }
        }
        foreach ($promos as $k => $pr) {
            $e["promos.$k.applied"] = $order->hasPromotion($pr) ? 'true' : 'false';
            $e["promos.$k.amount"] = $byCode[$pr->getCode()] ?? 0;
        }
        fwrite($out, json_encode(['id' => $c['id'], 'expect' => $e]) . "\n");
    } catch (\Throwable $t) {
        $errors++;
        fwrite($out, json_encode(['id' => $c['id'], 'error' => get_class($t) . ': ' . $t->getMessage()]) . "\n");
    }
}
fwrite(STDERR, "oracle errors: $errors\n");
