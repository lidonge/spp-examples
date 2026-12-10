// Oracle: runs the ORIGINAL Medusa code (bundled by build.mjs from the pinned commit) on every case of cases/grid.jsonl.
// usage: node oracle.mjs cases/grid.jsonl expected/grid.jsonl [cases/grid.resolved.jsonl]
// Output per case: {"id", "expect": {path: decimal string | int}} with paths named like the S++ response (camelCase of the Medusa fields); {"id","error"} when the original throws.
import fs from "fs"
import { createRequire } from "module"
const require = createRequire(import.meta.url)
const M = require("./medusa-bundle.cjs")
const { MathBN, decorateCartTotals, getComputedActionsForItems, getComputedActionsForShippingMethods } = M
const camel = (s) => s.replace(/_([a-z])/g, (_, c) => c.toUpperCase())
const dec = (x) => { const v = MathBN.convert(x); const s = v.toFixed(); if (s === "NaN" || s.includes("Infinity")) throw new Error("non finite " + s); return s }
const clone = (o) => JSON.parse(JSON.stringify(o))
const nn = (v) => v !== null && v !== undefined

function cartInput(c) {
  const cart = { currency_code: c.currency, items: c.items.map((i) => {
    const it = { unit_price: i.unit_price, quantity: i.quantity, tax_lines: i.tax_lines.map((t) => ({ rate: t.rate })), adjustments: i.adjustments.map((a) => ({ ...a })) }
    if (nn(i.is_tax_inclusive)) it.is_tax_inclusive = i.is_tax_inclusive
    for (const a of it.adjustments) if (!nn(a.is_tax_inclusive)) delete a.is_tax_inclusive
    if (i.detail) it.detail = { ...i.detail }
    return it }) }
  if (c.shipping_methods) cart.shipping_methods = c.shipping_methods.map((s) => { const m = { amount: s.amount, tax_lines: s.tax_lines.map((t) => ({ rate: t.rate })), adjustments: s.adjustments.map((a) => ({ ...a })) }; if (nn(s.is_tax_inclusive)) m.is_tax_inclusive = s.is_tax_inclusive; return m })
  if (c.credit_lines) cart.credit_lines = c.credit_lines.map((l) => ({ ...l }))
  if (c.region) cart.region = { ...c.region }
  if (c.summary) cart.summary = { transaction_total: c.summary.transaction_total ?? 0 }
  return cart
}
const cfg = (c) => (nn(c.include_taxes) ? { includeTaxes: c.include_taxes } : {})
const ITEM_F = ["subtotal", "total", "original_subtotal", "original_total", "discount_subtotal", "discount_tax_total", "discount_total", "tax_total", "original_tax_total", "refundable_total", "refundable_total_per_unit"]
const DETAIL_F = ["fulfilled_total", "shipped_total", "return_requested_total", "return_received_total", "return_dismissed_total", "write_off_total"]   // the detail rows of an item, in this order
const SHIP_F = ["subtotal", "total", "original_subtotal", "original_total", "discount_total", "discount_subtotal", "discount_tax_total", "tax_total", "original_tax_total"]
const CART_F = ["total", "subtotal", "tax_total", "discount_total", "discount_subtotal", "discount_tax_total", "credit_line_total", "credit_line_subtotal", "credit_line_tax_total", "original_total", "original_subtotal", "original_tax_total", "item_total", "item_subtotal", "item_tax_total", "item_discount_total", "original_item_total", "original_item_subtotal", "original_item_tax_total", "fulfilled_total", "shipped_total", "return_requested_total", "return_received_total", "return_dismissed_total", "write_off_total", "shipping_total", "shipping_subtotal", "shipping_tax_total", "shipping_discount_total", "original_shipping_tax_total", "original_shipping_subtotal", "original_shipping_total"]

function runCart(c) {
  if (c.summary && c.summary.auto) {   // resolve transaction_total so that pending_difference lands near the currency epsilon (delta); rounded to 6 places so the request is a plain decimal
    const probe = cartInput({ ...c, summary: { transaction_total: 0 } })
    decorateCartTotals(probe, cfg(c))
    const pending = MathBN.sum(0, ...probe.items.map((i) => i.return_requested_total ?? 0))
    c.summary = { transaction_total: MathBN.add(MathBN.sub(probe.total, pending), c.summary.delta).decimalPlaces(6).toFixed() }
  }
  const cart = cartInput(c)
  decorateCartTotals(cart, cfg(c))
  const e = {}
  for (const f of CART_F) e["cart." + camel(f)] = dec(cart[f] ?? 0)
  e["cart.pendingDifference"] = c.summary ? dec(cart.summary.pending_difference) : "0"
  cart.items.forEach((it, i) => {
    for (const f of ITEM_F) e[`cart.items.${i}.${camel(f)}`] = dec(it[f] ?? 0)
    let j = 0
    for (const f of DETAIL_F) if (nn(it[f])) e[`cart.items.${i}.details.${j++}.total`] = dec(it[f])
  })
  ;(cart.shipping_methods ?? []).forEach((s, i) => { for (const f of SHIP_F) e[`cart.shippingLines.${i}.${camel(f)}`] = dec(s[f] ?? 0) })
  const owners = [["items", cart.items], ["shippingLines", cart.shipping_methods ?? []]]
  for (const [name, list] of owners) list.forEach((o, i) => {
    o.tax_lines.forEach((t, j) => { e[`cart.${name}.${i}.taxLines.${j}.total`] = dec(t.total ?? 0); e[`cart.${name}.${i}.taxLines.${j}.subtotal`] = dec(t.subtotal ?? 0) })
    o.adjustments.forEach((a, j) => { if (a.subtotal !== undefined) { e[`cart.${name}.${i}.adjustments.${j}.subtotal`] = dec(a.subtotal); e[`cart.${name}.${i}.adjustments.${j}.total`] = dec(a.total) } })
  })
  return e
}
const KIND = { addItemAdjustment: "ADD_ITEM_ADJUSTMENT", addShippingMethodAdjustment: "ADD_SHIPPING_METHOD_ADJUSTMENT", campaignBudgetExceeded: "CAMPAIGN_BUDGET_EXCEEDED" }
function promotionObj(p, withTarget) {
  const o = { code: p.code, application_method: { allocation: p.allocation, type: p.type, value: p.value, max_quantity: p.max_quantity }, is_tax_inclusive: p.is_tax_inclusive }
  if (withTarget) o.application_method.target_type = p.target_type
  if (p.budget) o.campaign = { budget: { id: p.budget.id, type: p.budget.type, limit: p.budget.limit, used: p.budget.used } }
  return o
}
function budgetArgs(p) {
  const usage = p.budget && nn(p.budget.attribute_used) ? { used: p.budget.attribute_used } : undefined
  const allotted = new Map(); if (p.budget && nn(p.budget.allotted)) allotted.set(p.budget.id, p.budget.allotted)
  return { usage, allotted }
}
function actionRows(actions, n, key) {
  const e = {}
  for (let k = 0; k < n; k++) {
    const a = actions[k]
    if (!a) continue
    e[`promotion.actions.${k}.kind`] = KIND[a.action]
    if (KIND[a.action] !== "CAMPAIGN_BUDGET_EXCEEDED") { e[`promotion.actions.${k}.amount`] = dec(a.amount); e[`promotion.actions.${k}.target`] = a[key] }
  }
  e["promotion.actions.length"] = actions.length
  return e
}
function runPItems(c) {
  const p = c.promotion
  const items = c.items.map((i) => { const o = { id: i.id, subtotal: i.subtotal, original_total: i.original_total, quantity: i.quantity }; if (nn(i.is_discountable)) o.is_discountable = i.is_discountable; return o })
  const applied = new Map(); for (const i of c.items) if (nn(i.applied)) applied.set(i.id, i.applied)
  const { usage, allotted } = budgetArgs(p)
  const actions = getComputedActionsForItems(promotionObj(p, true), items, applied, undefined, usage, allotted)
  const e = actionRows(actions, c.items.length, "item_id")
  c.items.forEach((i, k) => { e[`promotion.items.${k}.applied`] = dec(applied.get(i.id) ?? 0) })
  e["promotion.allotted"] = dec(p.budget ? allotted.get(p.budget.id) ?? 0 : 0)
  return e
}
function runPShip(c) {
  const p = c.promotion
  const ms = c.methods.map((m) => { const o = { id: m.id }; if (nn(m.subtotal)) o.subtotal = m.subtotal; return o })
  const applied = new Map(); for (const m of c.methods) if (nn(m.applied)) applied.set(m.id, m.applied)
  const { usage, allotted } = budgetArgs(p)
  const actions = getComputedActionsForShippingMethods(promotionObj(p, false), ms, applied, usage, allotted)
  const e = actionRows(actions, c.methods.length, "shipping_method_id")
  c.methods.forEach((m, k) => { e[`promotion.methods.${k}.applied`] = dec(applied.get(m.id) ?? 0) })
  e["promotion.allotted"] = dec(p.budget ? allotted.get(p.budget.id) ?? 0 : 0)
  return e
}
const [, , inF, outF, resF] = process.argv
const out = [], res = []
let errors = 0
for (const l of fs.readFileSync(inF, "utf8").split("\n")) {
  if (!l.trim()) continue
  const c = JSON.parse(l)
  try {
    const e = c.kind === "cart" ? runCart(c) : c.kind === "pitems" ? runPItems(c) : runPShip(c)
    out.push(JSON.stringify({ id: c.id, expect: e })); res.push(JSON.stringify(c))
  } catch (err) { errors++; out.push(JSON.stringify({ id: c.id, error: String(err.message) })); res.push(JSON.stringify(c)) }
}
fs.writeFileSync(outF, out.join("\n") + "\n"); if (resF) fs.writeFileSync(resF, res.join("\n") + "\n")
console.error(`cases ${out.length}, oracle errors ${errors}`)
