# Factor Register

## Loaded factor

| Field | Value |
|---|---|
| Key | `uk-natural-gas-gross-cv` |
| Version | `2026` |
| Activity | Direct Scope 1 natural gas combustion, gross calorific value (CV) |
| Geography | United Kingdom |
| Value | `0.18231` |
| Numerator | `kgCO2e` |
| Denominator | `kWh` |
| Publication date | 2026-06-11 |
| Applicability | Reporting year 2026 |
| Method | Activity in kWh gross CV multiplied by the published UK 2026 factor |
| Source pack | [DESNZ, Greenhouse gas reporting: conversion factors 2026](https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2026) |
| Public worked example | [GOV.UK, Streamlined energy and carbon reporting for colleges](https://www.gov.uk/government/publications/college-corporation-financial-management-good-practice-guides/streamlined-energy-and-carbon-reporting-for-college-corporations) |

The GOV.UK reporting example identifies 0.18231 kgCO2e/kWh gross CV as the 2026 natural-gas factor and applies it to gas consumption for Scope 1 emissions. The application stores the factor pack release date, report year, geography, activity, units, method, and source URL with the factor version.

This record is a direct combustion factor. It is not a full lifecycle natural-gas factor and does not add upstream fuel-chain or infrastructure emissions. Do not apply it to another country, a different calorific basis, or a quantity expressed in another unit without a documented conversion and suitable source.

## Uncertainty and evidence

The application does not claim a quantitative uncertainty range for this factor. Its uncertainty field states that the selected public view does not publish an interval. If the activity quantity is estimated, the scenario stays simulated and its quality statement carries the activity limitation forward.

The numeric factor is a published value. Its presence does not verify the user's activity data, meter, bill, product allocation, or evidence reference. A simulated scenario is never changed into a measurement by approving a synthetic demonstration record.

## Factors intentionally absent

The seed does not invent factors for electricity, water, waste, recycled-content benefits, avoided production, transport, material production, product use, or end-of-life treatment. A scenario reports these as missing when it cannot find a documented, unit-compatible factor and activity record. A missing stage is not treated as zero.

## Version policy

Factor versions are stored as immutable factor rows keyed by `(factor_key, version)`. Indicators pin a version when they are created. Scenario items snapshot the factor value, source, geography, method, factor version, activity quantity, period, origin, data quality, and result so later reporting can reproduce the calculation trace.

When a new official publication is adopted, add a separate version after documenting its exact value, unit, geography, period, method, and source. Do not edit a historical factor in place. This demonstration currently exposes only the single verified seed row.
