# Oracle: runs the ORIGINAL Solidus calculator / promotion rule source files (BSD-3, pinned commit) in plain Ruby, without booting Rails.
# Real files loaded unchanged: core spree/zero, preferences/preferable(+class_methods), spree/calculator, calculator/{flat_rate,default_tax}, tax/tax_helpers,
#   distributed_amounts_handler, legacy_promotions calculator/{flat_percent_item_total,flexi_rate,percent_on_line_item,tiered_flat_rate,tiered_percent,distributed_amount},
#   promotion/rules/{item_total,minimum_quantity}; gems money/monetize/activesupport/bigdecimal as Solidus resolves them.
# Stubs (persistence only): Spree::Base (no ActiveRecord: no-op validation macros, before_validation blocks run by #valid?), Persistable (plain preferences hash),
#   PromotionRule (eligibility_errors), Order / LineItem / Shipment / TaxRate / Promotion with fixed values from the case file.
# usage: ruby oracle.rb cases.jsonl expected.jsonl
gem "bigdecimal", ENV["ORACLE_BIGDECIMAL"] if ENV["ORACLE_BIGDECIMAL"]   # default: newest installed (4.1.3)
require "json"
require "bigdecimal"
require "bigdecimal/util"
require "set"
require "active_support"
require "active_support/core_ext"
require "money"
require "monetize"
SRC = ENV.fetch("SOLIDUS_SRC")
$LOAD_PATH.unshift("#{SRC}/core/lib")
Money.locale_backend = nil
Money.default_currency = Money::Currency.new("USD")
Money.rounding_mode = BigDecimal::ROUND_HALF_EVEN    # core/config/initializers/money.rb
Money.default_currency = Money::Currency.new("USD")   # = Spree::Config.currency default
I18n.enforce_available_locales = false

module Spree; module Preferences; end; end
require "spree/preferences/preferable"
module Spree
  class Base
    class << self
      def belongs_to(*) = nil
      def validate(*) = nil
      def validates(*) = nil
      def before_validation(&block) = (@bv ||= []) << block
      def before_validation_blocks = (superclass.respond_to?(:before_validation_blocks) ? superclass.before_validation_blocks : []) + (@bv || [])
      def model_name = nil
    end
    attr_accessor :preferences, :calculable
    def initialize(attrs = {})
      self.preferences = respond_to?(:default_preferences, true) ? default_preferences.merge({}) : {}
      attrs.each { |k, v| send("#{k}=", v) }
    end
    def valid? = (self.class.before_validation_blocks.each { |b| instance_exec(&b) }; true)
  end
  module Config; def self.currency = "USD"; end
  module Preferences; module Persistable; extend ActiveSupport::Concern; included { include Spree::Preferences::Preferable }; end; end
  class PromotionRule < Base
    include Spree::Preferences::Persistable
    class Errors; def initialize = @e = []; def add(*a, **k) = @e << a; def empty? = @e.empty?; end
    attr_accessor :promotion
    def eligibility_errors = (@errors ||= Errors.new)
    def eligibility_error_message(*) = "msg"
  end
  class Promotion < Base
    attr_accessor :rules, :actionable_ids
    def line_item_actionable?(_order, li) = actionable_ids.include?(li.id)
    module Rules; end
  end
  class Order
    attr_accessor :currency, :item_total, :line_items, :tax_address, :amount
  end
  class LineItem
    attr_accessor :id, :amount, :currency, :order, :quantity, :total_before_tax, :tax_category, :variant_tax_category_id
  end
  class Money; def initialize(*, **) = nil; def to_s = ""; end   # message formatting only (out of scope)
  class Shipment; attr_accessor :order, :total_before_tax, :tax_category_id, :currency; end
  class ShippingRate < Shipment; end
  class TaxRate
    class Scope; def initialize(rates) = @rates = rates; def item_level = self; def for_address(_) = @rates; end
    class << self; attr_accessor :pool; def item_level = Scope.new(pool); end
    attr_accessor :amount, :included_in_price, :tax_categories, :act
    def active? = act
  end
end
load "#{SRC}/core/lib/spree/zero.rb"
load "#{SRC}/core/app/models/spree/calculator.rb"
load "#{SRC}/core/app/models/spree/tax/tax_helpers.rb"
%w[core/app/models/spree/distributed_amounts_handler core/app/models/spree/calculator/flat_rate core/app/models/spree/calculator/default_tax
   legacy_promotions/app/models/spree/calculator/flat_percent_item_total legacy_promotions/app/models/spree/calculator/flexi_rate
   legacy_promotions/app/models/spree/calculator/percent_on_line_item legacy_promotions/app/models/spree/calculator/tiered_flat_rate
   legacy_promotions/app/models/spree/calculator/tiered_percent legacy_promotions/app/models/spree/calculator/distributed_amount
   legacy_promotions/app/models/spree/promotion/rules/item_total legacy_promotions/app/models/spree/promotion/rules/minimum_quantity].each { |f| load "#{SRC}/#{f}.rb" }

def d(s) = s.nil? ? nil : BigDecimal(s.to_s)
def calc(klass, prefs)
  c = klass.new
  prefs.each { |k, v| c.public_send("preferred_#{k}=", v) }
  c.valid?
  c
end
def order_of(h) = Spree::Order.new.tap { |o| o.currency = h["currency"]; o.item_total = d(h["item_total"]); o.amount = d(h["amount"]) }
def object_of(h)
  if h["kind"] == "order" then order_of("currency" => h["order_currency"], "item_total" => h["item_total"], "amount" => h["amount"])
  else Spree::LineItem.new.tap { |li| li.amount = d(h["amount"]); li.order = order_of("currency" => h["order_currency"], "item_total" => h["item_total"], "amount" => h["item_total"]) }
  end
end
def run(c)
  case c["kind"]
  when "fpit" then calc(Spree::Calculator::FlatPercentItemTotal, flat_percent: d(c["flat_percent"])).compute(object_of(c["obj"]))
  when "flat_rate"
    o = c["has_obj"] ? Spree::LineItem.new.tap { |li| li.currency = c["obj_currency"] } : nil
    calc(Spree::Calculator::FlatRate, amount: d(c["pref_amount"]), currency: c["pref_currency"]).compute(o)
  when "flexi"
    o = Spree::LineItem.new.tap { |li| li.quantity = c["quantity"] }
    calc(Spree::Calculator::FlexiRate, first_item: d(c["first"]), additional_item: d(c["additional"]), max_items: c["max_items"]).compute(o)
  when "pol" then calc(Spree::Calculator::PercentOnLineItem, percent: d(c["percent"])).compute(object_of("kind" => "li", "amount" => c["amount"]))
  when "tfr"
    o = Spree::LineItem.new.tap { |li| li.amount = d(c["amount"]); li.currency = c["obj_currency"] }
    calc(Spree::Calculator::TieredFlatRate, base_amount: d(c["base_amount"]), tiers: c["tiers"], currency: c["pref_currency"]).compute(o)
  when "tp"
    calc(Spree::Calculator::TieredPercent, base_percent: d(c["base_percent"]), tiers: c["tiers"], currency: c["pref_currency"]).compute(object_of(c["obj"]))
  when "dist"
    Money.default_currency = Money::Currency.new(c["default_currency"] || "USD")
    items = c["line_items"].each_with_index.map { |h, i| Spree::LineItem.new.tap { |li| li.id = i + 1; li.amount = d(h["amount"]); li.currency = h["currency"] } }
    order = Spree::Order.new; order.line_items = items; items.each { |li| li.order = order }
    promo = Spree::Promotion.new; promo.actionable_ids = c["line_items"].each_with_index.select { |h, _| h["actionable"] }.map { |_, i| i + 1 }
    k = calc(Spree::Calculator::DistributedAmount, amount: d(c["pref_amount"]), currency: c["pref_currency"]); k.calculable = Struct.new(:promotion).new(promo)
    c["target"].nil? ? k.compute_line_item(nil) : k.compute_line_item(items[c["target"]])
  when "tax_item", "tax_order"
    pool = c["rates"].map { |h| Spree::TaxRate.new.tap { |r| r.amount = d(h["amount"]); r.included_in_price = h["included"]; r.act = h["active"]; r.tax_categories = h["cats"].map { |i| Struct.new(:id).new(i) } } }
    Spree::TaxRate.pool = pool
    rate = pool[c["rate_idx"]]
    k = Spree::Calculator::DefaultTax.new; k.calculable = rate
    order = Spree::Order.new; order.tax_address = :addr
    if c["kind"] == "tax_item"
      h = c["item"]
      item = case h["type"]
             when "line_item" then Spree::LineItem.new.tap { |x| x.variant_tax_category_id = h["cat"] }
             when "shipment" then Spree::Shipment.new.tap { |x| x.tax_category_id = h["cat"] }
             else Spree::ShippingRate.new.tap { |x| x.tax_category_id = h["cat"] }
             end
      item.order = order; item.total_before_tax = d(h["total_before_tax"])
      k.compute(item)
    else
      order.line_items = c["line_items"].map { |h| Spree::LineItem.new.tap { |x| x.total_before_tax = d(h["total_before_tax"]); x.tax_category = rate.tax_categories.find { |t| t.id == h["cat"] } || Struct.new(:id).new(h["cat"]) } }
      k.compute(order)
    end
  when "itemtotal"
    r = calc(Spree::Promotion::Rules::ItemTotal, amount: d(c["pref_amount"]), currency: c["pref_currency"], operator: c["operator"])
    r.eligible?(order_of("currency" => c["order_currency"], "item_total" => c["item_total"]))
  when "minqty"
    items = c["line_items"].each_with_index.map { |h, i| Spree::LineItem.new.tap { |li| li.id = i; li.quantity = h["quantity"] } }
    rule_all = Struct.new(:ids) { def actionable?(li) = ids.include?(li.id) }.new(c["line_items"].each_with_index.select { |h, _| h["actionable"] }.map { |_, i| i })
    promo = Spree::Promotion.new; promo.rules = [rule_all]
    r = calc(Spree::Promotion::Rules::MinimumQuantity, minimum_quantity: c["min"]); r.promotion = promo
    order = Spree::Order.new; order.line_items = items
    r.eligible?(order)
  else raise "unknown kind #{c["kind"]}"
  end
end
def fmt(x)
  case x
  when true, false then x.to_s
  when BigDecimal then x.to_s("F")
  when Integer then x.to_s
  else x.to_d.to_s("F")
  end
end
ok = err = 0
File.open(ARGV[1], "w") do |out|
  File.foreach(ARGV[0]) do |l|
    next if l.strip.empty?
    c = JSON.parse(l)
    begin
      out.puts JSON.generate("id" => c["id"], "result" => fmt(run(c))); ok += 1
    rescue => e
      out.puts JSON.generate("id" => c["id"], "error" => e.class.name + ": " + e.message[0, 80]); err += 1
    end
  end
end
puts "cases #{ok + err} ok #{ok} errors #{err}"
