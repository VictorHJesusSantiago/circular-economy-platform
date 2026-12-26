# Data Dictionary

The durable store is a local SQLite database. Every write is committed transactionally. `PRAGMA user_version` identifies the schema revision, foreign keys are enabled for each connection, and write-ahead logging supports concurrent local requests.

## Core entities

| Table | Purpose | Relationships |
|---|---|---|
| `organizations` | Workspace-owned organization and country | Parent of facilities, suppliers, products, indicators, and goals |
| `facilities` | Named physical or operational site and region | Belongs to one organization |
| `products` | Product identity, SKU, description, and declared lifecycle boundary | Belongs to an organization; parent of materials, indicators, and scenarios |
| `materials` | Material category, base unit, and declared recycled-content share | Referenced by product material rows |
| `suppliers` | Supplier identity and country | Belongs to an organization; referenced by product material rows |
| `origin_declarations` | Supplier, material, country, date, and review status | Links one product, supplier, material, and optional evidence |
| `product_materials` | Quantity and unit of a material attributed to a product | Links product, material, supplier, and origin declaration |
| `emission_factors` | Versioned factor value, units, geography, method, source, period, and uncertainty note | Referenced by indicators and scenario items |
| `indicators` | A period-bound value with origin, method, factor version, quality, and optional evidence | May be scoped to organization, facility, and product |
| `evidence` | Local reference, optional SHA-256, submitter, review state, reviewer, and notes | May support indicators, certifications, and origin declarations |
| `certifications` | Certificate name, issuer, scope, entity, dates, evidence, and state | Links a product or supplier and optional evidence |
| `goals` | Baseline, target, metric, unit, period, method, and date | Belongs to an organization and optional product |
| `scenarios` | Simulated total, completeness, missing data, method, and quality note | Belongs to one product |
| `scenario_items` | Calculation result and immutable provenance snapshot | Belongs to a scenario and snapshots one factor and indicator |
| `users` | Login, display name, role, salt, password digest, and enabled state | Parent of sessions and actor history |
| `sessions` | Hashed bearer token, hashed CSRF token, user, and expiry | Belongs to one user |
| `change_log` | Actor, action, entity, compact details, and UTC timestamp | Append-only application history |

## Indicator contract

Each indicator stores a numeric value and explicit `unit`, `period_start`, `period_end`, `origin`, `method`, `factor_version`, and `quality`. It can link a factor, evidence, organization, facility, and product. `quality` is one of `measured`, `estimated`, or `simulated`.

A measured indicator requires evidence whose state is approved by a different reviewer. Synthetic demonstration evidence is barred from measured claims even if someone approves it for demonstrating the review screen. Estimated and simulated values stay labelled and are never upgraded by report generation.

When a factor is not used, `factor_version` is still explicit as `not-applicable` or `unknown`. A factor link requires the version, category, and denominator unit to match the indicator. The application does not infer unit conversions.

## Calculation trace

Scenario calculation uses only product indicators linked to a factor with a matching version, denominator unit, and `kgCO2e` output. It stores the calculation inputs and factor snapshot on each scenario item. The scenario itself is always marked simulated. Missing materials, transport, use, and end-of-life stages remain in `missing_data_json`; they are not converted to zero emissions.

The demonstration does not implement allocation of site totals across product output or a complete life-cycle assessment. Users should enter activity that is already scoped to the product or functional unit when creating the example scenario.

## Evidence and certificates

Evidence rows store a local reference and an optional checksum supplied by the user. The app does not upload, read, or independently hash the referenced file. A reviewer evaluates the source outside the app and records a decision and note. A valid certificate requires an approved non-demo evidence record and an unexpired date; otherwise it remains pending, rejected, or expired.

## Audit and retention

Domain changes add a compact event to `change_log` in the same database transaction. Authentication secrets and evidence contents are never copied into the event details. The default demo database lives under `data/`; back it up with SQLite's backup API while the service is stopped or by a consistent snapshot procedure. The application does not encrypt the database file.
