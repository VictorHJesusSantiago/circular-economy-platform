<div align="center">

**🌐 Choose Language / Selecione o Idioma / Elija el Idioma**

[![English](https://img.shields.io/badge/🇺🇸%20English-Current-005CA5?style=for-the-badge)](README.md)&nbsp;&nbsp;&nbsp;[![Português](https://img.shields.io/badge/🇧🇷%20Português-README__PT.md-009C3B?style=for-the-badge)](README_PT.md)&nbsp;&nbsp;&nbsp;[![Español](https://img.shields.io/badge/🇪🇸%20Español-README__ES.md-C60B1E?style=for-the-badge)](README_ES.md)

</div>

---

<div align="center">

<pre>
████ ███ ████ ████ █  █ █     ██  ████
█     █  █  █ █    █  █ █    █  █ █  █
█     █  ███  █    █  █ █    ████ ███ 
█     █  █ █  █    █  █ █    █  █ █ █ 
████ ███ █  █ ████ ████ ████ █  █ █  █
████ ████ ████ █  █ ████ █   █ █  █
█    █    █  █ ██ █ █  █ ██ ██  █ █
███  █    █  █ █ ██ █  █ █ █ █   █ 
█    █    █  █ █  █ █  █ █   █   █ 
████ ████ ████ █  █ ████ █   █   █ 
███  █     ██  █████ ████ ████ ████ █   █
█  █ █    █  █   █   █    █  █ █  █ ██ ██
███  █    ████   █   ███  █  █ ███  █ █ █
█    █    █  █   █   █    █  █ █ █  █   █
█    ████ █  █   █   █    ████ █  █ █   █
</pre>

**Local-first sustainability inventory, scenario modeling, and traceable reporting**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge)](https://www.python.org/)&nbsp;[![SQLite](https://img.shields.io/badge/SQLite-Local-003B57?style=for-the-badge)](https://sqlite.org/)&nbsp;[![UI](https://img.shields.io/badge/UI-HTML%20CSS%20JS-E34F26?style=for-the-badge)](#-technology-stack)

[![Tests](https://img.shields.io/badge/Tests-95%20passed-2E7D32?style=for-the-badge)](#-automated-tests)&nbsp;[![Packages](https://img.shields.io/badge/Runtime%20packages-None-4A5568?style=for-the-badge)](#-technology-stack)&nbsp;[![Network](https://img.shields.io/badge/Network-Loopback%20only-1565C0?style=for-the-badge)](#-security)

![Source files](https://img.shields.io/badge/Source%20files-24-607D8B?style=flat-square)&nbsp;![Effective lines](https://img.shields.io/badge/Effective%20lines-4844-607D8B?style=flat-square)&nbsp;![Files above floor](https://img.shields.io/badge/Files%20%3E%3D101%20lines-24-2E7D32?style=flat-square)&nbsp;![Scale threshold](https://img.shields.io/badge/Scale%20target-24%2F1001%20not%20met-C62828?style=flat-square)

<br/>

> **Traceable values keep their evidence, method, and boundary.**
> The demo keeps measured, estimated, simulated, and missing data distinguishable.

</div>

---
## 📑 Table of Contents

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

<table>
<tr><td><strong>🏗️ System</strong><br/><a href="#-overview">Overview</a> · <a href="#️-system-architecture">Architecture</a> · <a href="#️-data-model">Data model</a> · <a href="#-system-flows">Flows</a></td><td><strong>💼 Business</strong><br/><a href="#-business-rules">Rules</a> · <a href="#-functional-requirements">Functional requirements</a> · <a href="#-non-functional-requirements">Non-functional requirements</a></td></tr>
<tr><td><strong>📦 Modules</strong><br/><a href="#-system-modules">System modules</a> · <a href="#-project-structure">Project structure</a></td><td><strong>📐 Design</strong><br/><a href="#️-technology-stack">Technology stack</a> · <a href="#-design-patterns-applied">Design patterns</a></td></tr>
<tr><td></td><td><strong>🔐 Security &amp; Ops</strong><br/><a href="#-security">Security</a> &middot; <a href="#-installation--execution">Installation</a> &middot; <a href="#-automated-tests">Tests</a> &middot; <a href="#-metrics--monitoring">Metrics</a> &middot; <a href="#️-known-limitations">Known limitations</a> &middot; <a href="docs/FACTOR_REGISTER.md">Factor register</a> &middot; <a href="docs/DATA_DICTIONARY.md">Data dictionary</a></td></tr>
</table>

---

</details>

## 🌟 Overview

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

Circular Economy Platform is a small, local-first application for product, supplier, material, operational-indicator, evidence, and goal records. It combines a JSON HTTP API with a Portuguese browser interface and a durable SQLite database.

Product JSON reports include a unit-separated material composition and indicator-quality assessment. The interface compares compatible simulated scenarios; factor validity is checked against activity periods.

The demonstration walks through product setup, material and supplier attribution, activity indicators, an evidence review queue, a versioned emissions factor, a scenario, and a JSON or CSV report. Scenario items retain their factor and activity provenance so a reader can inspect the basis of every included calculation.

The application does not claim a complete product life-cycle assessment. It has one sourced natural-gas factor and no seeded factors for electricity, materials, water, transport, waste, product use, or end of life. Those uncovered stages appear as missing data instead of assumed zero emissions. Product, supplier, material, evidence, and account records are explicitly synthetic; a seeded synthetic evidence row cannot support a measured claim.

### 🎯 System Objectives

| Objective | Description |
|---|---|
| 🏢 Organization boundary | Persist organizations and their operating facilities. |
| 📦 Product composition | Link product materials, quantities, suppliers, and declared origin. |
| 🧾 Traceable activity | Require period, unit, origin, method, factor version, and quality. |
| 🔎 Evidence review | Let a different reviewer approve or reject a submitted reference. |
| 🧮 Sourced calculations | Multiply only compatible selected indicators and documented factors. |
| 📤 Exportable reports | Preserve provenance and gaps in JSON and spreadsheet-safe CSV. |
| 📏 Audit transparency | Report 24 qualifying files and disclose that 1,001 is unmet. |

---

</details>
## 🏗️ System Architecture

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

The local application routes browser requests through authenticated HTTP handlers into domain services and SQLite. Source-controlled factor data and scenario snapshots preserve calculation provenance.

### Module Diagram

```mermaid
flowchart TB
  subgraph Browser[Browser]
    UI["HTML CSS JavaScript\nResponsive interface"]
    FORMS["Validated forms\nJSON and CSV downloads"]
  end
  subgraph LocalApp[Python loopback application]
    HTTP["Threaded HTTP server\nRequest limits and headers"]
    AUTH["Session and CSRF\nRole authorization"]
    API["JSON route handlers\nValidated payloads"]
    DOMAIN["domain.py and services.py\nBusiness rules and calculations"]
    REPORT["reporting.py\nJSON and CSV serializers"]
  end
  subgraph LocalData[Local persistence]
    DB[(SQLite database)]
    LOG["change_log\nActor and mutation"]
    FACTOR["emission_factors\nVersion and source"]
  end
  UI --> HTTP
  FORMS --> API
  HTTP --> AUTH --> API
  API --> DOMAIN
  DOMAIN --> DB
  DOMAIN --> FACTOR
  API --> REPORT
  DB --> LOG
  REPORT --> UI
  style Browser fill:#1e3a5f,stroke:#1e3a5f,color:#fff
  style LocalApp fill:#1a3a1a,stroke:#1a3a1a,color:#fff
  style LocalData fill:#3a1a1a,stroke:#3a1a1a,color:#fff
  style DOMAIN fill:#3a2a1a,stroke:#3a2a1a,color:#fff
  style REPORT fill:#2a1a3a,stroke:#2a1a3a,color:#fff
```

### Architecture Layers

```mermaid
flowchart LR
  subgraph Presentation[Presentation]
    P1[HTML and CSS]
    P3[Browser API client]
  end
  subgraph Application[Application]
    A1[HTTP routing]
    A2[Auth and permissions]
  end
  subgraph Domain[Domain]
    A3[Business services]
    A4[Report export]
  end
  subgraph Storage[Persistence]
    S1[SQLite schema and records]
  end
  P1 --> P3 --> A1 --> A2 --> A3 --> S1
  A3 --> A4 --> P3
  style Presentation fill:#1565C0,stroke:#1565C0,color:#fff
  style Application fill:#2E7D32,stroke:#2E7D32,color:#fff
  style Domain fill:#6A1B9A,stroke:#6A1B9A,color:#fff
  style Storage fill:#BF360C,stroke:#BF360C,color:#fff
```

---

</details>
## 🛠️ Technology Stack

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

<table>
<thead><tr><th>Layer</th><th>Technology</th><th>Version</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td rowspan="3">Backend</td><td>Python</td><td>3.10+ (tested 3.14.4)</td><td>HTTP server, domain validation, and services</td></tr>
<tr><td>SQLite</td><td>3.50.4 (tested)</td><td>Transactional local persistence</td></tr>
<tr><td>Python standard library</td><td>Built in</td><td>Sessions, hashing, JSON, CSV, and HTTP</td></tr>
<tr><td rowspan="2">Frontend</td><td>HTML5 and CSS</td><td>Browser standard</td><td>Responsive interface and accessible forms</td></tr>
<tr><td>Vanilla JavaScript</td><td>ES modules</td><td>API client, rendering, and downloads</td></tr>
<tr><td rowspan="2">Verification</td><td>Python unittest</td><td>132 tests</td><td>Domain, persistence, HTTP, and reports</td></tr>
<tr><td>Node.js</td><td>24.15.0 (syntax check)</td><td>Parse-only check of the browser script</td></tr>
<tr><td>Environmental data</td><td>UK conversion factor</td><td>2026 release</td><td>One documented natural-gas example</td></tr>
</tbody>
</table>

No third-party Python or JavaScript packages are required at runtime. The browser assets are served directly, with no bundler, transpiler, or remote font.

---

</details>
## 🎨 Design Patterns Applied

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| Pattern | Where | Rationale |
|---|---|---|
| Layered services | `app.py`, `services.py`, `domain.py` | Keep HTTP handling separate from domain rules. |
| Unit of work | `database.py` transaction context | Commit a business write and its history together. |
| Role policy | `app.py`, `auth.py` | Check the authenticated role at the server route. |
| Provenance snapshot | `services.py` scenario items | Preserve factor and activity inputs for later reports. |
| Versioned reference data | `database.py`, `seed.py` | Address each published factor release explicitly. |
| Independent review | `services.py` evidence workflow | Stop submitters from approving their own evidence. |
| Serializer strategy | `reporting.py` | Export the same report as JSON or CSV. |
| Fail-closed validation | `domain.py` | Reject unsupported units, dates, roles, and values. |
| Safe text rendering | `static/app.js` | Display user values as text instead of interpreted HTML. |
| Local-first adapter | `database.py` | Keep durable state in one SQLite boundary. |

---

</details>
## 📁 Project Structure

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

```text
📂 circular-economy-platform/ # Complete local application
├── 📄 app.py # Loopback HTTP API and static asset server
├── 📄 auth.py # Passwords, sessions, roles, and CSRF
├── 📄 database.py # SQLite schema, connections, and transactions
├── 📄 domain.py # Input validation and domain errors
├── 📄 reporting.py # Provenance-aware JSON and CSV exports
├── 📄 seed.py # Synthetic starter records and cited factor
├── 📄 services.py # Product, indicator, evidence, and scenario workflows
├── 📄 PLAN_PROGRESS.md # Implementation stages, checks, and scale counts
├── 📄 .gitignore # Local database, cache, and generated report exclusions
├── 📂 docs/ # Data and factor reference documents
│   ├── 📄 DATA_DICTIONARY.md # Entity, provenance, and retention details
│   └── 📄 FACTOR_REGISTER.md # Source, scope, uncertainty, and version policy
├── 📂 reports/ # Reproducible generated audit output
│   └── 📄 SCALE_AUDIT.tsv # Per-file effective-line classifications
├── 📂 static/ # Browser interface without a build pipeline
│   ├── 📄 app.js # API requests, forms, and safe rendering
│   ├── 📄 index.html # Navigation, accessible forms, and reports
│   └── 📄 styles.css # Responsive layout and focus styling
├── 📂 tests/ # Automated unit and HTTP workflow coverage
│   ├── 📄 test_auth.py # Password and session security behavior
│   ├── 📄 test_domain.py # Domain input and policy validation
│   ├── 📄 test_http_flow.py # Local server authorization and downloads
│   ├── 📄 test_persistence.py # Schema, seed, and transaction checks
│   ├── 📄 test_reporting.py # Provenance and export serialization
│   ├── 📄 test_scale_audit.py # Audit lexer and inventory checks
│   └── 📄 test_services.py # End-to-end domain service operations
├── 📂 tools/ # First-party developer utilities
│   └── 📄 audit_scale.py # Effective source-line and file-count auditor
├── 📄 README.md # English project guide
├── 📄 README_PT.md # Portuguese project guide
└── 📄 README_ES.md # Spanish project guide
```

---

</details>
## 📦 System Modules

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### HTTP server and browser client

`app.py` exposes the local API; `static/` contains the usable product interface.

| Responsibilities | API or parameters |
|---|---|
| Serve browser assets, JSON routes, login, and downloads | Loopback HTTP on port 8000; request bodies capped at 1 MiB |

---

### Authentication and authorization

`auth.py` derives passwords and resolves short-lived browser sessions.

| Responsibilities | API or parameters |
|---|---|
| PBKDF2 password check, token digests, CSRF, role lookup, and revocation | Five roles; eight-hour session; independent evidence review |

---

### SQLite persistence

`database.py` owns the schema, connection configuration, and transaction context.

| Responsibilities | API or parameters |
|---|---|
| Enforce foreign keys and atomically save domain events | SQLite `user_version`; WAL; local database path override |

---

### Domain validation

`domain.py` validates values before they reach business operations.

| Responsibilities | API or parameters |
|---|---|
| Check units, dates, quality, identifiers, text, roles, and booleans | Reject invalid or incompatible values with domain errors |

---

### Sustainability record services

`services.py` implements organization, facility, product, supplier, material, indicator, goal, and certification workflows.

| Responsibilities | API or parameters |
|---|---|
| Persist relationships, validate ownership, add history, and expose lists | Every indicator includes value, unit, period, origin, method, version, and quality |

---

### Factor register and demonstration seed

`seed.py` loads synthetic starter records and one cited factor version.

| Responsibilities | API or parameters |
|---|---|
| Seed demo users, organization, suppliers, materials, evidence, and factor | UK natural-gas factor 2026; source and scope documented in `docs/FACTOR_REGISTER.md` |

---

### Evidence review

Evidence and certificate state transitions are implemented in `services.py`.

| Responsibilities | API or parameters |
|---|---|
| Submit reference, review independently, and derive certificate state | Reviewer role, decision, note, expiry date, and non-demo evidence |

---

### Scenario calculation

`services.py` creates an immutable provenance snapshot for each selected activity.

| Responsibilities | API or parameters |
|---|---|
| Multiply compatible activity by a documented factor and enumerate gaps | Explicit indicator IDs; same product and reporting period; matching units |

---

### Report generation

`reporting.py` serializes product and scenario state for local download.

| Responsibilities | API or parameters |
|---|---|
| Preserve provenance and produce JSON or formula-safe CSV | `format=json` or `format=csv`; missing stages remain visible |

---

### Scale auditor and test suites

`tools/audit_scale.py` inventories first-party source; `tests/` exercises product behavior.

| Responsibilities | API or parameters |
|---|---|
| Count effective lines, list short files, and verify functional flows | Thresholds: 101 lines per file and 1,001 qualifying files |

The indicator service accepts energy, emissions, water, waste, recovery, recycling, transport, lifecycle, and materials categories. Only the documented natural-gas activity has a compatible seeded factor.

---

</details>

## 💼 Business Rules

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Organization and product rules

| # | Rule | Enforcement |
|---|---|---|
| BR-01 | Each product belongs to an organization | Foreign key and service validation |
| BR-02 | Each facility belongs to an organization | Foreign key and service validation |
| BR-03 | A product-material row links one product, material, and supplier | Required identifiers and relational constraints |
| BR-04 | The supplier must belong to the product's organization | Service-layer ownership check |
| BR-05 | Origin declaration is explicit and linked to the material row | Transactional creation |
| BR-06 | Recycled content is a percentage from 0 through 100 | Domain and database checks |

### Indicator and factor rules

| # | Rule | Enforcement |
|---|---|---|
| BR-07 | Every indicator has a value, unit, reporting period, origin, method, factor version, and quality | Required domain fields |
| BR-08 | The period start must not fall after the period end | ISO date validation |
| BR-09 | A factor link requires a compatible activity category and denominator unit | Service validation |
| BR-10 | The selected factor version is retained with the indicator and scenario item | Foreign key and provenance snapshot |
| BR-11 | A missing factor is not replaced with an assumed factor | Scenario gap collection |
| BR-12 | A missing life-cycle stage is not converted to zero | Reported missing-data list |
| BR-13 | Different reporting periods cannot be combined into one scenario | Scenario-period validation |
| BR-14 | The scenario result is simulated, regardless of input quality | Scenario output contract |

### Evidence and certification rules

| # | Rule | Enforcement |
|---|---|---|
| BR-15 | A submitter cannot review their own evidence | Reviewer identity check |
| BR-16 | Only manager and reviewer roles can decide an evidence review | Role policy |
| BR-17 | Synthetic demonstration evidence cannot support a measured indicator | Evidence type and reference guard |
| BR-18 | A certificate is valid only with approved non-demo evidence and an unexpired validity date | Status derivation |
| BR-19 | Evidence references and declared hashes are not treated as independently verified files | Report wording and data model |

---

</details>

## ✅ Functional Requirements

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| ID | Requirement | Priority | Status |
|---|---|---|
| RF-01 | Create and list organizations | 🔴 High | ✅ Implemented |
| RF-02 | Create and list facilities scoped to an organization | 🔴 High | ✅ Implemented |
| RF-03 | Create a product with a declared boundary | 🔴 High | ✅ Implemented |
| RF-04 | Create suppliers and materials | 🔴 High | ✅ Implemented |
| RF-05 | Associate materials and suppliers with a product | 🔴 High | ✅ Implemented |
| RF-06 | Record the supplier and country origin declaration | 🔴 High | ✅ Implemented |
| RF-07 | List versioned factors with source metadata | 🔴 High | ✅ Implemented |
| RF-08 | Create indicators for supported sustainability categories | 🔴 High | ✅ Implemented |
| RF-09 | Require unit, period, source, method, version, and quality for an indicator | 🟡 Medium | ✅ Implemented |
| RF-10 | Enforce approved independent evidence for measured claims | 🟡 Medium | ✅ Implemented |
| RF-11 | Submit evidence references for review | 🟡 Medium | ✅ Implemented |
| RF-12 | Approve or reject evidence with a review note and actor | 🟡 Medium | ✅ Implemented |
| RF-13 | Record certifications with issue, expiry, scope, and evidence fields | 🟡 Medium | ✅ Implemented |
| RF-14 | Record measurable organization or product goals | 🟡 Medium | ✅ Implemented |
| RF-15 | Select scenario activities explicitly | 🟡 Medium | ✅ Implemented |
| RF-16 | Reject incompatible factor units or mixed reporting periods | 🟡 Medium | ✅ Implemented |
| RF-17 | Mark unsupported lifecycle stages as data gaps | 🟡 Medium | ✅ Implemented |
| RF-18 | Generate product and scenario JSON reports | 🟡 Medium | ✅ Implemented |
| RF-19 | Generate spreadsheet-safe CSV reports | 🟢 Low | ✅ Implemented |
| RF-20 | Enforce login, role, session, CSRF, and logout rules | 🟢 Low | ✅ Implemented |
| RF-21 | Persist domain mutations and audit history in SQLite | 🟢 Low | ✅ Implemented |
| RF-22 | Reproduce a source-file threshold audit | 🟢 Low | ⚠️ Partial |

---

</details>
## ⚡ Non-Functional Requirements

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| ID | Category | Requirement | Target |
|---|---|---|---|
| NFR-01 | 📍 Deployment | Local operation | No external service required for application execution |
| NFR-02 | 💾 Reliability | Durable records | SQLite database with foreign keys and schema version |
| NFR-03 | 🔒 Integrity | Atomic updates | Related database writes run inside transactions |
| NFR-04 | 🔒 Security | Password storage | PBKDF2-HMAC-SHA256 with a random per-user salt |
| NFR-05 | 🔒 Security | Bearer-token storage | Session and CSRF values are stored as SHA-256 digests |
| NFR-06 | 🔒 Security | Request integrity | Mutating API routes require a matching CSRF token |
| NFR-07 | 🔒 Security | Role enforcement | Server routes check the authenticated user's role |
| NFR-08 | 🛡 Security | Input bounds | JSON request body is limited to 1 MiB |
| NFR-09 | 🌐 Network | Local exposure | Server binds to loopback and checks origin and host |
| NFR-10 | 🔒 Security | Browser output safety | User strings render as text, not interpreted HTML |
| NFR-11 | 📤 Export safety | Export safety | CSV formula-leading values are escaped and UTF-8 BOM is emitted |
| NFR-12 | ♿ Accessibility | Accessibility | Labels, semantic forms, visible focus, and status regions are present |
| NFR-13 | 📱 Usability | Responsive layout | CSS adapts forms, tables, and navigation to narrow screens |
| NFR-14 | 🧪 Testing | Reproducibility | Standard-library unit tests use temporary isolated databases |
| NFR-15 | 🔎 Traceability | Traceability | Scenario items preserve factor, value, method, period, and source |

---

</details>
## 🗄️ Data Model

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

```mermaid
erDiagram
  ORGANIZATIONS {
    int id PK "Primary key"
    string name "Registered organization"
    string country_code "ISO country code"
  }
  PRODUCTS {
    int id PK "Primary key"
    int organization_id FK "Owning organization"
    string lifecycle_boundary "Declared product scope"
  }
  EMISSION_FACTORS {
    int id PK "Primary key"
    string factor_key "Stable factor identifier"
    string version "Published release"
    float value "Published numeric value"
    string source_url "Public source reference"
  }
  INDICATORS {
    int id PK "Primary key"
    float value "Activity or reported value"
    string unit "Explicit unit"
    string period_start "Inclusive start date"
    string period_end "Inclusive end date"
    string quality "Measured estimated simulated"
  }
  EVIDENCE {
    int id PK "Primary key"
    string reference "User supplied location"
    string status "Pending approved or rejected"
    int submitted_by FK "Submitting user"
  }
  SCENARIOS {
    int id PK "Primary key"
    int product_id FK "Product boundary"
    float total_value "Simulated result"
    string missing_data_json "Uncovered stages"
  }
  SCENARIO_ITEMS {
    int id PK "Primary key"
    int scenario_id FK "Parent scenario"
    int indicator_id FK "Selected activity"
    int factor_id FK "Versioned factor"
    string provenance_json "Calculation snapshot"
  }
  ORGANIZATIONS ||--o{ FACILITIES : contains
  ORGANIZATIONS ||--o{ PRODUCTS : owns
  ORGANIZATIONS ||--o{ SUPPLIERS : registers
  PRODUCTS ||--o{ PRODUCT_MATERIALS : contains
  MATERIALS ||--o{ PRODUCT_MATERIALS : describes
  SUPPLIERS ||--o{ PRODUCT_MATERIALS : supplies
  PRODUCT_MATERIALS ||--|| ORIGIN_DECLARATIONS : records
  PRODUCTS ||--o{ INDICATORS : scopes
  FACILITIES ||--o{ INDICATORS : measures
  EMISSION_FACTORS ||--o{ INDICATORS : contextualizes
  EVIDENCE ||--o{ INDICATORS : supports
  PRODUCTS ||--o{ SCENARIOS : simulates
  SCENARIOS ||--o{ SCENARIO_ITEMS : contains
  INDICATORS ||--o{ SCENARIO_ITEMS : inputs
  EMISSION_FACTORS ||--o{ SCENARIO_ITEMS : snapshots
  USERS ||--o{ SESSIONS : opens
  USERS ||--o{ CHANGE_LOG : acts
  EVIDENCE ||--o{ CERTIFICATIONS : supports
  ORGANIZATIONS ||--o{ GOALS : targets
```

| Entity | Main responsibility | Important links |
|---|---|---|
| `organizations` | Organization name and country boundary | Facilities, products, suppliers, goals |
| `facilities` | Operating site and region | Organization, indicators |
| `products` | Product identity and boundary | Organization, materials, indicators, scenarios |
| `materials` | Material category, base unit, recycled share | Product material associations |
| `suppliers` | Supplier identity and country | Organization and product material rows |
| `origin_declarations` | Country, supplier, material, status, and source | Product material association and evidence |
| `emission_factors` | Published value and complete factor version metadata | Indicators and scenario snapshots |
| `indicators` | Period-bound activity or environmental value | Organization, product, facility, factor, evidence |
| `evidence` | Reference, optional checksum, submitter, and review decision | Indicators, origins, certifications |
| `certifications` | Issuer, scope, dates, and evidence-dependent status | Product or supplier |
| `goals` | Baseline, target, unit, method, and date | Organization and optional product |
| `scenarios` | Simulated total, completeness, and missing data | Product and scenario items |
| `scenario_items` | Activity calculation with source snapshot | Scenario, indicator, factor |
| `users` and `sessions` | Role, password digest, and expiring opaque session | Change events and active browser sessions |
| `change_log` | Actor and durable mutation history | User and entity reference |

### Indicator provenance fields

The indicator contract includes `value`, `unit`, `period_start`, `period_end`, `origin`, `method`, `factor_version`, `quality`, and optional organization, facility, product, factor, and evidence identifiers. The `quality` field is one of `measured`, `estimated`, or `simulated`.

When a factor is not applicable, the version is explicit as `not-applicable` or `unknown`. The system does not infer unit conversions. The full table and column explanation is in [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

---

</details>

## 🔄 System Flows

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Product setup and origin

```mermaid
sequenceDiagram
  autonumber
  actor Analyst as 👤 Analyst
  participant UI as Browser UI
  participant API as Local API
  participant DB as SQLite
  Analyst->>UI: Submit product and boundary
  UI->>API: Authenticated POST with CSRF
  API->>API: Validate role, fields, and organization
  API->>DB: Store product and change event
  DB-->>API: Commit record identifier
  Analyst->>UI: Select supplier and material quantity
  UI->>API: POST product-material association
  API->>DB: Store association and origin declaration
  API-->>UI: Return linked product composition
```

### Evidence review

```mermaid
sequenceDiagram
  autonumber
  actor Submitter as 👤 Submitter
  actor Reviewer as 🧾 Reviewer
  participant API as Evidence service
  participant DB as SQLite
  Submitter->>API: Submit source reference
  API->>DB: Save pending evidence and event
  Reviewer->>API: Approve or reject with note
  API->>API: Check role and different actor
  API->>DB: Save decision and reviewer history
  API-->>Reviewer: Return review state
  Submitter->>API: Create measured indicator
  API->>API: Require approved non-demo evidence
```

### Factor-backed scenario and report

```mermaid
flowchart TD
  ACTIVITY[Selected same-period activity]
  FACTOR[Compatible versioned factor]
  CALC[Activity multiplied by factor]
  TRACE[Saved source snapshot and quality]
  GAP[Unsupported stages listed as missing]
  EXPORT[JSON or safe CSV report]
  ACTIVITY --> CALC
  FACTOR --> CALC
  CALC --> TRACE --> EXPORT
  GAP --> EXPORT
```

### Scenario state lifecycle

```mermaid
stateDiagram-v2
  [*] --> Draft: selected activity IDs
  Draft --> Validated: same period and compatible units
  Validated --> Calculated: documented factor found
  Calculated --> Saved: provenance snapshot committed
  Draft --> Incomplete: missing factor or activity
  Incomplete --> Saved: gaps remain explicit
  Saved --> [*]: report exported
```

---

</details>
## 🔐 Security

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Implemented Controls

| Control | Implementation | Effect |
|---|---|---|
| Password hashing | PBKDF2-HMAC-SHA256 with 310,000 iterations and random salt | Demo passwords are public fixtures |
| Opaque sessions | Random browser token; only its digest is stored | Session lifetime is eight hours |
| CSRF check | Mutating routes compare the CSRF token digest | Browser sends token in a request header |
| Role authorization | Role allowlists run on the server | UI visibility is not authorization |
| Evidence independence | Submitter cannot decide own evidence | Manager or reviewer role is required |
| Synthetic evidence guard | Demo evidence cannot support measured quality | Review approval does not change that rule |
| Request hardening | One MiB body cap, origin and host checks | Server remains loopback-only |
| Browser output | Dynamic values use text nodes | No external JavaScript libraries |
| CSV formula safety | Cells beginning with formula markers are escaped | CSV is still a data export, not an assurance |
| Change history | Actor and mutation are recorded | Evidence contents and secrets are omitted |

### Known Security Limitations

> [!WARNING]
> This server is loopback-only demonstration software. Do not expose it to an untrusted network or load real regulated evidence into the sample database.

| Limitation | Risk | Mitigation path |
|---|---|---|
| No encryption at rest | A copied database can disclose local records | Restrict operating-system file access and encrypt the host disk. |
| No organization row isolation | Local accounts share one workspace | Use isolated databases until tenant authorization exists. |
| Public demo passwords | Anyone with source can authenticate to a seeded account | Replace or remove demo accounts before any real data use. |
| No MFA or password recovery | Account lifecycle is not production-ready | Integrate a reviewed identity provider before deployment. |
| Evidence files are not opened or hashed | A reference or declared digest is not independently verified | Verify files in a trusted repository outside this app. |
| No remote TLS configuration | Network transport is not protected for remote use | Keep loopback binding or terminate TLS in a reviewed deployment. |
| Change log has no tamper-proof archive | A local administrator can alter the database | Export and protect audit records through an external control. |

---

</details>
## 🚀 Installation & Execution

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Prerequisites

- Python 3.10 or newer.
- A current browser with JavaScript enabled.
- Node.js only if you want to run the optional JavaScript syntax check.
- No network connection or package download is required at runtime.

### Build

There is no separate frontend build or third-party package installation. These commands compile Python sources and parse-check the browser client:

```powershell
# Compile application and test modules
python -m compileall -q app.py auth.py database.py domain.py reporting.py seed.py services.py tests tools
# Parse-check browser JavaScript when Node.js is installed
node --check static/app.js
```

### Execution

### Start on Windows PowerShell

```powershell
cd C:\Users\victo\Documents\projects_github\circular-economy-platform
python --version
python app.py
```

Open `http://127.0.0.1:8000/` in a browser on the same machine. The app creates `data/circular_economy.sqlite3` on first start and inserts synthetic accounts, sample organization data, one pending synthetic evidence item, and the sourced factor example. Stop the server with `Ctrl+C` in its terminal.

### Start on macOS or Linux

```sh
cd /path/to/projects_github/circular-economy-platform
python3 --version
python3 app.py
```

The server binds to `127.0.0.1:8000`. To use another local port, inspect the constants in `app.py` and change them deliberately. Do not change the host to `0.0.0.0` for an unreviewed public deployment.

### Demonstration accounts

| Login | Role | Synthetic password |
|---|---|---|
| `demo.admin` | Administrator | `CircularDemo!2026` |
| `demo.manager` | Sustainability manager | `ManagerDemo!2026` |
| `demo.reviewer` | Evidence reviewer | `ReviewerDemo!2026` |
| `demo.analyst` | Analyst | `AnalystDemo!2026` |
| `demo.viewer` | Read-only viewer | `ViewerDemo!2026` |

These are public demo credentials, not secrets. Do not reuse them or place real business data in this sample database.

| Target or script | Command | Purpose |
|---|---|---|
| Local app | `python app.py` | Start the browser UI and JSON API on loopback. |
| Unit and HTTP suite | `python -m unittest discover -s tests -v` | Run all isolated behavior tests. |
| Scale inventory | `python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv` | Write a reproducible file-by-file audit. |
| Database override | `CIRCULAR_ECONOMY_DB=<path>` | Select a local SQLite file. |

| Build configuration | Value |
|---|---|
| Frontend bundler | None |
| Python runtime dependencies | Standard library only |
| Static asset directory | `static/` |
| Default bind address | `127.0.0.1:8000` |

---

</details>
## 🧪 Automated Tests

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Test Architecture

```mermaid
flowchart TB
  T1[Domain validation tests]
  T2[Authentication and authorization tests]
  T3[SQLite persistence tests]
  T4[Service workflow tests]
  T5[HTTP end-to-end tests]
  T6[JSON and CSV report tests]
  T7[Scale auditor self-tests]
  RUN[Python unittest discovery]
  T1 --> RUN
  T2 --> RUN
  T3 --> RUN
  T4 --> RUN
  T5 --> RUN
  T6 --> RUN
  T7 --> RUN
```

| Test module | Main coverage |
|---|---|
| `tests/test_domain.py` | Values, units, periods, roles, quality, and input rejection |
| `tests/test_auth.py` | Password digest, session expiry, CSRF, logout, and revocation |
| `tests/test_persistence.py` | Schema setup, seed repeatability, relationships, and transactions |
| `tests/test_services.py` | Products, materials, evidence review, indicators, goals, and scenarios |
| `tests/test_http_flow.py` | Login, route authorization, CSRF, validation, downloads, and error responses |
| `tests/test_reporting.py` | Provenance, source snapshots, missing data, JSON, and formula-safe CSV |
| `tests/test_scale_audit.py` | Effective-line rules, exclusions, and report inventory behavior |

### Running the Tests

```powershell
python -m unittest discover -s tests -v
python -m compileall -q app.py auth.py database.py domain.py reporting.py seed.py services.py tests tools
node --check static/app.js
python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv
```

Node is optional; if unavailable, omit its check. The application does not have a separate bundle or build step. Python bytecode compilation checks syntax and writes only ignored cache output.

| Manual acceptance check | Expected result |
|---|---|
| Sign in with the synthetic analyst | Workspace opens with analyst permissions. |
| Create a product with supplier and material | Product composition and origin declaration persist. |
| Submit evidence and review from another user | Reviewer decision and actor appear in history. |
| Add compatible factor-backed activity | Indicator shows its period, method, factor version, and quality. |
| Save a scenario with unsupported lifecycle stages | Result stays simulated and gaps remain visible. |
| Export JSON and CSV | Reports include source provenance and safe CSV values. |

---

</details>
## 📊 Metrics and Monitoring

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

There is no external telemetry collector. Operational review uses the database, application responses, test output, scenario records, and the reproducible source audit.

### Runtime signals

| Signal | Source | Interpretation |
|---|---|---|
| HTTP status and structured error | API response | Request outcome and validation failure |
| Change event count | `change_log` table | Recorded mutation activity |
| Evidence review state | `evidence.status` | Pending, approved, or rejected workflow state |
| Indicator quality | `indicators.quality` | Measured, estimated, or simulated input label |
| Scenario completeness | Saved scenario fields | Whether known input gaps remain |
| Scenario item provenance | `scenario_items` | Factor, activity, and method trace |
| Factor release metadata | `emission_factors` | Source, date, period, geography, and unit |
| Database schema revision | `PRAGMA user_version` | Installed schema revision |
| Test run summary | `unittest` output | Automated behavior verification |
| Source-file audit | `tools/audit_scale.py` | Effective line thresholds and project count |

### Codebase metrics

| Audit measure | Verified value |
|---|---:|
| First-party code, test, and script files examined | 24 |
| Effective code lines across those files | 4,844 |
| Files with at least 101 effective lines | 24 |
| Files below 101 effective lines | 0 |
| Requested qualifying file count | 1,001 |
| Requested file-count threshold | Not met |

Effective lines exclude blank lines and comments; Python docstrings and non-code items are excluded by the audit tool. Documentation, config, databases, generated output, caches, dependencies, and build artifacts are not included in the count.

### Diagnostic commands

```powershell
# Inspect API health and current authentication state
Invoke-RestMethod http://127.0.0.1:8000/api/session
# Recreate the source inventory after code changes
python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv
```

| Return or exit status | Meaning |
|---|---|
| HTTP 200 | Read or mutation completed successfully. |
| HTTP 400 | Request body or domain value is invalid. |
| HTTP 401 | Authentication is missing or expired. |
| HTTP 403 | Role authorization, CSRF, origin, or host check failed. |
| HTTP 404 | Requested route or record does not exist. |
| HTTP 409 | Valid request conflicts with workflow constraints. |
| Audit exit 0 | Inventory ran; inspect `file_target_met` for scale status. |
| Audit exit 1 with `--strict` | One or both requested scale limits are unmet. |

---

</details>
## ⚠️ Known Limitations

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

> [!IMPORTANT]
> This repository is a local demonstration. It is not a verified footprint, a complete life-cycle assessment, or a production accounting service.

| Category | Issue | Status |
|---|---|---|
| Factor coverage | Only one sourced factor is seeded, for UK natural-gas combustion | ➕ Intentional |
| Material impacts | No production or recycling-benefit factors are loaded | ⚠️ Open |
| Lifecycle boundary | Product-use and end-of-life stages are not modeled completely | ⚠️ Open |
| Uncertainty | The selected source view has no quantitative uncertainty interval | ➕ Intentional |
| Evidence | The app stores a reference and declared checksum, not the file | ➕ Intentional |
| Allocation | No output-based facility or product allocation engine exists | ⚠️ Open |
| Multi-tenant access | Local accounts share one SQLite workspace | ⚠️ Open |
| Data protection | SQLite is not encrypted at rest | ⚠️ Open |
| Deployment | No remote host or TLS deployment configuration is provided | ➕ Intentional |
| Scale threshold | Audit confirms 24 files, below the requested 1,001 | ⚠️ Open |

> [!TIP]
> The highest-value next step is to add one more factor only after its published value, scope, units, uncertainty, and source have been reviewed and documented.

---

</details>
