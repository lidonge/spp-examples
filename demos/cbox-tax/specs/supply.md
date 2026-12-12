# EU VAT supply

Source is Cbox Tax v0.25.2, DefaultTaxCalculator::assess and EuVatRegime::assess.
Inputs are mainland EU country codes, sale date, goods or scoped service class,
buyer VAT-ID facts, seller OSS status, signed EUR cents and pricing, and an
optional verified country-level exemption certificate with inclusive dates.

1. For validated cross-border business buyers, ordinary dispatched goods are an
   intra-Community supply and services reverse-charge. Both carry no seller tax
   and retain their input amount as net and gross.
2. The other buyers' professional services source at the seller. Goods and
   digital services source at the buyer except for an asserted below-threshold
   seller outside OSS. Medical care without a stated performance location uses the buyer.
3. Use the chosen jurisdiction and class's rate with standard-band fallback.
   Distinguish standard, reduced, zero and exempt bands. A certificate overrides
   ordinary taxable treatment only when valid at the supply date and covering
   the chosen jurisdiction. The already-computed net becomes gross.
4. Return the place, treatment, rate presence, rate and band when present, and
   net, tax and gross. Refuse a missing rate.

Cases span seller/buyer pairs, OSS states, validated and unvalidated IDs, category
bands and fallback, certificate date endpoints and wrong jurisdictions.
