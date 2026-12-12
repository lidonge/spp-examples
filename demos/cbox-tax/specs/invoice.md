# Domestic VAT invoice rounding

Source is Cbox Tax v0.25.2, DefaultTaxCalculator::assessOrder via
AssessesOrders and RoundsInvoices::roundTaxGroups. Assess 1–8 plain domestic
consumer lines in one mainland EU jurisdiction. Each line carries signed EUR
cents, category, its pricing mode and a unique ASCII key.

Under line rounding, apply the independent split. Under invoice rounding group
nonzero bands by numeric rate. Compute each exact tax, truncate toward zero,
round the group total half up and allocate the difference one cent at a time.
Prioritize the largest remainder for positive residuals or smallest for negative
residuals. Ties use the upstream flattened sort key (base64 line ID plus :0).
Preserve the exclusive net and inclusive gross on each line. Compare each line
and all totals in request order. Include mixed rates, mixed pricing, signed
credits and ties with request order different from key order.
