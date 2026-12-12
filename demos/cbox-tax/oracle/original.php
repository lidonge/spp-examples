<?php

declare(strict_types=1);
require __DIR__.'/../.scratch/vendor/autoload.php';

use Brick\Math\BigDecimal;
use Brick\Money\Money;
use Cbox\Geo\Testing\ArrayJurisdictionRepository;
use Cbox\Geo\ValueObjects\CountryCode;
use Cbox\Geo\ValueObjects\Jurisdiction;
use Cbox\Tax\Contracts\TaxRateSource;
use Cbox\Tax\DefaultTaxCalculator;
use Cbox\Tax\Enums\CustomerType;
use Cbox\Tax\Enums\ExemptionType;
use Cbox\Tax\Enums\Pricing;
use Cbox\Tax\Enums\RateKind;
use Cbox\Tax\Enums\RoundingScope;
use Cbox\Tax\Enums\TaxClass;
use Cbox\Tax\Exceptions\UnresolvedTaxRate;
use Cbox\Tax\Regime\Concerns\AppliesTaxRate;
use Cbox\Tax\Regime\EuVatRegime;
use Cbox\Tax\Registry\DefaultRegimeRegistry;
use Cbox\Tax\ValueObjects\OssStatus;
use Cbox\Tax\ValueObjects\SellerRegistrations;
use Cbox\Tax\ValueObjects\SupplyLine;
use Cbox\Tax\ValueObjects\TaxAssessment;
use Cbox\Tax\ValueObjects\TaxExemption;
use Cbox\Tax\ValueObjects\TaxOrder;
use Cbox\Tax\ValueObjects\TaxQuery;
use Cbox\Tax\ValueObjects\TaxRate;

final class FixtureRates implements TaxRateSource
{
    private array $rates = [];

    public function __construct(array $rows)
    {
        foreach ($rows as $row) {
            $this->rates[$row['country']][strtolower($row['category'])] = new TaxRate(
                BigDecimal::ofUnscaledValue($row['bps'], 2),
                RateKind::from(strtolower($row['band'])),
            );
        }
    }

    public function rateFor(Jurisdiction $jurisdiction, TaxClass $category, ?DateTimeImmutable $at = null): ?TaxRate
    {
        $bands = $this->rates[$jurisdiction->country->value] ?? [];
        return $bands[$category->value] ?? $bands[TaxClass::GeneralGoods->value] ?? null;
    }
}

final class SplitDriver
{
    use AppliesTaxRate {
        split as public evaluate;
    }
}

function money(int $cents): Money
{
    return Money::ofMinor($cents, 'EUR');
}

function amounts(Money $net, Money $tax, Money $gross): array
{
    return [
        'net' => $net->getMinorAmount()->toInt(),
        'tax' => $tax->getMinorAmount()->toInt(),
        'gross' => $gross->getMinorAmount()->toInt(),
    ];
}

function assessment(TaxAssessment $result): array
{
    $rate = $result->rate;
    return amounts($result->net, $result->tax, $result->gross) + [
        'place' => $result->placeOfSupply->country->value,
        'treatment' => strtoupper($result->treatment->value),
        'band' => $rate ? strtoupper($rate->kind->value) : null,
        'rateBps' => $rate?->percentage->multipliedBy(100)->toInt() ?? 0,
    ];
}

function dateOrNull(?string $date): ?DateTimeImmutable
{
    return $date === null ? null : new DateTimeImmutable($date, new DateTimeZone('UTC'));
}

function price(array $line): Pricing
{
    return Pricing::from(strtolower($line['pricing']));
}

$jurisdictions = [];
foreach (['DE', 'DK', 'FR', 'NL'] as $country) {
    $jurisdictions[$country] = ArrayJurisdictionRepository::vat($country);
}
$geo = new ArrayJurisdictionRepository($jurisdictions);
$splitter = new SplitDriver();
$registry = new DefaultRegimeRegistry(['eu-vat' => new EuVatRegime($geo)]);

while (($line = fgets(STDIN)) !== false) {
    $case = json_decode($line, true, flags: JSON_THROW_ON_ERROR);
    $in = $case['input'];
    $rows = $case['rates'] ?? [];
    $tax = new DefaultTaxCalculator($registry, new FixtureRates($rows), jurisdictions: $geo);

    switch ($case['unit']) {
        case 'split':
            $query = new TaxQuery(
                amount: money($in['priceCents']), pricing: price($in), place: $jurisdictions['FR'],
                customer: CustomerType::Consumer, seller: new SellerRegistrations(new CountryCode('FR')),
            );
            $rate = new TaxRate(BigDecimal::ofUnscaledValue($in['rateBps'], 2));
            $result = amounts(...$splitter->evaluate($query, $rate, money($in['taxableCents'])));
            break;

        case 'supply':
            $item = $in['line'];
            $oss = match ($in['oss']) {
                'UNSTATED' => null,
                'BELOW' => new OssStatus(),
                'OPTED_IN' => new OssStatus(registered: true),
                'ABOVE' => new OssStatus(thresholdExceeded: true),
            };
            $certificate = $in['certificate'] === null ? null : new TaxExemption(
                ExemptionType::Other, 'case-certificate',
                countries: [new CountryCode($in['certificate']['country'])],
                validFrom: dateOrNull($in['certificate']['starts']),
                validUntil: dateOrNull($in['certificate']['ends']),
            );
            $query = new TaxQuery(
                amount: money($item['priceCents']), pricing: price($item), place: $jurisdictions[$in['buyer']],
                customer: $in['businessBuyer'] ? CustomerType::Business : CustomerType::Consumer,
                seller: new SellerRegistrations(new CountryCode($in['seller']), oss: $oss),
                category: TaxClass::from(strtolower($item['category'])),
                customerTaxIdValidated: $in['validated'],
                exemption: $certificate, suppliedAt: dateOrNull($in['suppliedOn']),
            );
            try {
                $result = assessment($tax->assess($query));
            } catch (UnresolvedTaxRate) {
                $result = ['treatment' => 'MISSING_RATE'];
            }
            break;

        case 'invoice':
            $lines = array_map(static fn (array $item): SupplyLine => new SupplyLine(
                $item['key'], money($item['priceCents']), TaxClass::from(strtolower($item['category'])),
                price($item),
            ), $in['lines']);
            $order = $tax->assessOrder(new TaxOrder(
                place: $jurisdictions[$in['country']], customer: CustomerType::Consumer,
                seller: new SellerRegistrations(new CountryCode($in['country'])),
                pricing: Pricing::Exclusive, lines: $lines, suppliedAt: new DateTimeImmutable('2026-09-22T12:00:00Z'),
                roundingScope: $in['invoiceRounding'] ? RoundingScope::Invoice : RoundingScope::Line,
            ));
            $result = amounts($order->net(), $order->tax(), $order->gross());
            $result['lines'] = array_map(static fn ($item): array =>
                ['key' => $item->id] + assessment($item->assessment), $order->lines);
            break;

        default:
            throw new InvalidArgumentException($case['unit']);
    }
    echo json_encode($result, JSON_THROW_ON_ERROR), PHP_EOL;
}
