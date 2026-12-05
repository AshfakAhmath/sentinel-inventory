# CSV templates and import examples (SNT-010)

Use these templates to prepare files for the merged [SNT-004 record contract](data-contract.md).
The observation import supports the kinds `snapshots` and `events` in the shared
interface. The verified-count CSV is a handoff or export of `VerifiedFinding`
records from the approved outcome workflow. Runtime import validation and
normalization are tracked in SNT-011 and SNT-012.

| File type | Blank template | Filled synthetic example | Use |
| --- | --- | --- | --- |
| Stock snapshot | [Template](../data/examples/imports/stock_snapshot_template.csv) | [Example](../data/examples/imports/synthetic_stock_snapshots_valid.csv) | Report what the WMS recorded at one instant. |
| Movement event | [Template](../data/examples/imports/movement_event_template.csv) | [Example](../data/examples/imports/synthetic_movement_events_valid.csv) | Report movements or other observed events, such as a failed scanner read. |
| Verified count | [Template](../data/examples/imports/verified_count_template.csv) | [Example](../data/examples/imports/synthetic_verified_counts_valid.csv) | Document a count already verified through the outcome workflow. |

Every filled file under `data/examples/imports/` contains invented synthetic
records, identified by its `synthetic_` filename and synthetic source and IDs.
Stock and movement examples also set `synthetic=true` in every row. The three
header-only templates contain no sample data.

## Prepare a file

1. Copy the relevant blank template. Keep the header as the first row and
   keep all columns, including the columns with optional values. Put one
   record on each following row. Leave optional values empty using consecutive
   delimiters when needed.
2. Save as a comma-delimited UTF-8 `.csv` without a byte order mark. Preserve
   IDs and timestamps as text in spreadsheet editors so leading zeroes and
   offsets survive export. Quote fields containing commas or double quotes,
   and double any double quote inside a quoted field.
3. For a synthetic stock row, use `SYN-SKU-001`, `SYN-LOT-001`, `SYN-A01`,
   `100`, and `each`. Give it a fresh snapshot ID such as
   `synthetic-wms:snapshot:004`, and follow the filled example for timestamps
   and provenance. Keep the original ID on retries of the same observation.
4. Check the product and unit against the source, then check the timestamp and
   ID rules below. Review the CSV as text before sharing it. Keep real warehouse
   exports and reviewer identifiers out of the tracked examples.

### Fields shared by stock snapshots and movement events

| Column | Value required? | What to enter |
| --- | --- | --- |
| `sku`, `lot`, `location` | Yes | Source identifiers for the item, lot and bin. A missing key needs source correction. |
| `unit` | Yes | Explicit source quantity unit. Use the SKU's recorded unit or an independently confirmed conversion. |
| `effective_at` | Yes | When the event occurred or the recorded balance was effective. |
| `available_at` | Yes | When Sentinel could first use the observation. Must be at or after `effective_at`. |
| `source` | Yes | Stable source identity, such as the WMS export source. |
| `device_id`, `transaction_id` | No | Original identifiers if known. Preserve repeated provenance IDs so related signals can be grouped. |
| `synthetic` | Yes | `true` for synthetic data and `false` for actual observed exports. |
| `schema_version` | Yes | `snt-004.draft1` for these templates. |

| Record | Additional column | Value required? | What to enter |
| --- | --- | --- | --- |
| Stock snapshot | `snapshot_id` | Yes | Stable ID for this snapshot. Namespace it by source and record kind. |
| Stock snapshot | `recorded_quantity` | Yes | Finite WMS quantity in the stated unit. Preserve valid negative recorded balances for critical investigation. |
| Movement event | `event_id` | Yes | Stable ID for this event. Namespace it by source and record kind. |
| Movement event | `event_type` | Yes | Source event type. This fixture uses `receipt`, `shipment` and `scan_failure`; the shared record accepts a nonblank string. |
| Movement event | `quantity` | No | Finite quantity in the stated unit, or an empty cell if unknown. The sample uses positive receipts and negative shipments. |

Write numeric values using a decimal point and no thousands separator. Keep a
real zero distinct from an empty cell. The synthetic unit assumptions are
`each` for `SYN-SKU-001` and `SYN-SKU-002`, and `kg` for `SYN-SKU-003`. These
are fixture assumptions. SNT-004 defines no warehouse unit catalog or conversion
table. Keep unknown conversions unresolved.

An identical replay uses the original ID and payload. A changed payload with
the same ID is a conflict and must be reconciled with the source. Do not turn it
into a second observation by minting a new ID. Different observations from one
transaction still have distinct event IDs and can share the same `transaction_id`.

### Timestamp rules

Use a complete ISO 8601 timestamp with `Z` or an explicit UTC offset. For
example, `2026-01-01T09:00:00+05:30` is the same instant as
`2026-01-01T03:30:00Z`. Storage normalizes instants to UTC. Date-only values and
local times without offsets are insufficient. A late arrival keeps its original
`effective_at` and the later time it actually became usable as `available_at`.
The controller uses observations with `available_at` at or before its decision
time. Exclude simulator truth, future events and evaluation labels from control
inputs.

### Verified-count handoff

All six fields are required. Use `snt-004.draft1` for `schema_version`.

| Column | What to enter |
| --- | --- |
| `outcome_id` | Stable ID of the recorded Count outcome. |
| `case_id` | ID matching the case on that outcome. The case identifies the SKU, lot and location. |
| `verified_at` | First time the verified finding became available, at or after Count completion. Apply the timestamp rules above. |
| `source` | Verified finding provenance, such as the count register. |
| `finding` | Verified result text. Include the counted quantity, unit and identification of what was counted. |
| `schema_version` | Version of the persisted finding. |

Copy these values from the `VerifiedFinding` attached to an `Outcome`. The
outcome must reference the actual human approval for the exact plan revision
and Count action. The outcome holds the completion time and actual labour
minutes. A CSV row alone supplies no approval, verified status or authority to
adjust stock. Only verified findings from the outcome service can affect later
decisions or recurrence memory, once per verified outcome.

The shared schema keeps the quantity and unit in `finding` text. A typed numeric
count field and a standalone count import route would require an agreed contract
extension. Avoid deriving hidden labels or automatic stock corrections from
free text.

## Deliberately invalid synthetic files

| Fixture | What to find | Expected treatment |
| --- | --- | --- |
| [Missing key](../data/examples/imports/synthetic_stock_snapshot_invalid_missing_key.csv) | Data row 1 has an empty `lot`. | Flag the missing key and obtain it from the source. |
| [Wrong unit](../data/examples/imports/synthetic_stock_snapshot_invalid_wrong_unit.csv) | Data row 1 uses `kg` for `SYN-SKU-001`, which uses `each` in this fixture. | Flag the unit mismatch. Hold the row until its unit or conversion is confirmed. |
| [Duplicate ID](../data/examples/imports/synthetic_movement_events_invalid_duplicate_id.csv) | Data row 2 repeats row 1, and row 3 uses the same ID with a different quantity. | Recognize the identical repeat without applying movement twice. Flag the conflicting row and prevent an overwrite. |

Data row numbers exclude the header. The expected findings above are reference
cases for the later importer, with no runtime preview results claimed here.
Codex assisted with the templates, synthetic examples, documentation and checks.
