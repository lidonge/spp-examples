# Split a tax-exclusive or tax-inclusive price

Source is Cbox Tax v0.25.2, AppliesTaxRate::split and TaxRate::{taxOnNet,netFromGross}.
Use a two-decimal EUR money context, signed cent amounts up to 100 million cents
in magnitude, and integer basis point rates from 0 through 10000. An optional
taxable portion has the same sign and at most the magnitude of the price.

Exclusive prices preserve net and round the taxable portion times rate, half up.
Inclusive prices preserve gross. With no explicit invoice policy, round the net
of the taxable portion half up, then subtract from that portion to obtain tax.
The untaxed portion is retained. Verify zero, sale, credit, exact ties and
partially taxable prices.
