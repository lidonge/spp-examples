# ASC Lab insurance rule card

Pricing (pricing-service Tariff): base price per selected cover = the first rule of the tariff whose condition holds (cover not
priced when none), then every percent markup whose condition holds multiplies every cover price and rounds HALF_UP to 2 places
in rule order (a price that is still null makes the original throw NullPointerException: classified departure). Total = sum of
priced covers. Base prices are not rounded. Tariffs are the four demo tariffs (TRI travel, HSI house, FAI farm, CAR car); the
MVEL formula engine itself is out of scope.

Termination (policy-service Policy.terminate): the date must lie in the last version's cover period (inclusive) else
TERMINATION_DATE_OUTSIDE_VALIDITY_PERIOD. New version = last number + 1, cover period from the last cover start to the date,
validity from the day after the date to the last validity end, prices = old price * (new cover days / old cover days, 20
digits HALF_UP) rounded HALF_UP to 2 places, total = sum of the new prices. The last version of a chain is the highest number.

Policy account (payment-service PolicyAccount.balanceAt): entries effective on or before the date; received payments add,
expected and released payments subtract.

Offer (policy-service Offer.isExpired): created + 30 days is before the date.
