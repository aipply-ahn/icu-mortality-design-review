# Fact-extraction schema, rule v13

An AI system reads one report and fills one record per evaluated task (`study_id`, `task_id`, `evaluation_id`).
The record holds time operations and anchors only. It never holds a design label. The temporal design is derived
from the record by code.

| File | Content |
|---|---|
| `extract_schema_v13.json` | JSON Schema (draft 2020-12) for one record |
| `schema_design_v13.py` | `validate`, `to_facts`, `derive`, `fixed_clock_index` |
| `design_rules_v12.py` | `classify(facts)`: the decision sequence (Supplementary Figure S3B) |
| `schema_v13_fixtures.json` | The 35 variants of Supplementary Table S8 and the 49 rule test cases as records, with expected design |
| `build_schema_v13_fixtures.py` | Regenerates the fixtures |
| `test_schema_v13.py` | Tests (`python -I test_schema_v13.py` or `pytest`) |

Notation: S is the start event, T the observed end of the stay, and t the record (prediction) time.
Offsets are in hours from their anchor. Negative values lie before the anchor.

## Fields

| Field | Content and allowed values |
|---|---|
| F01 start event | `kind`: icu_admission, hospital_admission, other_event, kind_not_stated, not_reported; `label` |
| F02 end event | `kind`: icu_end, hospital_end, death, not_applicable, not_reported; `time_source`: recorded_discharge, death_time, other, not_reported |
| F03 record generation | `operation`: fixed_offset, first_observation, observation_count, random_sampling, periodic_update, event_update, fixed_clock, whole_period, other, not_reported. `anchor`: S, T, record, calendar, other, not_reported. `offset_hours`, `interval_hours`, `clock_time` (HH:MM), `clock_period_hours`, `sampling_range` {from, to}, `independent_experiments` (true = separate experiments per landmark; false = one update protocol; null = not stated). Optional: `outcome_conditioned` {applies, decedents, survivors}, `time_of_day_by_outcome` |
| F04 times | `reported_prediction_time` {value_hours, max_hours, anchor, kind: exact, range, acquisition_bound, minimum_offset; printed}, `acquisition_bound_hours` |
| F05–F06 windows | One item per window: `modality` ("all" or a name), `start` and `end` {anchor: S, T, t, other; offset_hours}, `nominal`, `truncated_by_end`, `task_level` |
| F07 sampling rule | `kind`: none, random, regular, event, fixed_clock, observation_order, not_reported; `range`; `n_records` |
| F08a training selection, F08b evaluation selection | `kind`: all, subset_random, subset_regular, start_landmark, end_relative_last, end_relative_range, exclude_last_hours, eligibility_restricted, coverage_not_stated, unknown; `offset_hours`; `exclude_last_hours` |
| F09 aggregation | `kind`: none, max, mean, min, median, other, not_reported. A "last record" choice is a selection and goes in F08 |
| F10 outcome | `start`, `end` (or null) {anchor, offset_hours}; `scope`: icu, hospital, fixed_days, other; `censoring`; optional `outcome_type` |
| F11 eligibility | One item per condition: `quantity`: icu_los, hospital_los, ehr_coverage, age, alive_at_t, other; `operator`; `value_hours`; `anchor`; `scope`: training, evaluation, both, not_reported |
| F12 availability | `end_dependent_inputs` [{name, availability: at_end, after_end, unknown}], `post_prediction_processing` [text], `result_time_used`: yes, no, not_reported |
| F13 evidence | [{field, quote, location_id}] |
| F14 evidence status | For each of F01–F12, two separate properties: `evidence_type` (explicit, structural, protocol, insufficient) and `status` (yes, no, not_reported, unclear, not_applicable, not_assessed, coders_differ) |

An unknown value stays not_reported, unclear or null. It is never written as No or false.
For a protocol that makes one record per patient, F08b is `all`.

## From the record to the design

`to_facts` turns the record into the facts used by `classify`.

1. **Evidence (R05).** This is the weakest `evidence_type` of F03 and F05–F06, counting only fields whose status is not not_applicable. A field with status coders_differ counts as insufficient.
2. **Protocol (R06).** random_sampling gives sampling. periodic_update and event_update give updating. fixed_offset, first_observation and observation_count from S give an independent landmark, or updating when `independent_experiments` is false. fixed_clock from a calendar time gives updating. whole_period, other and not_reported give no protocol.
3. **End placement (R07).** A window bound anchored at T is an end bound. A record placed from T is also end placement: this covers fixed_offset, fixed_clock, first_observation or observation_count with anchor T, and turns its t-anchored bounds into end bounds. If no window is given, the record placement itself is added as an end-bounded window.
4. **Not end placement (R09).** These do not count as end placement:
   - a sampling range that runs from S to T. Only a range whose lower bound is anchored at T is end-relative.
   - a nominal start window truncated by the end, which is flagged.
   - eligibility on a later stay (F11).
   - an outcome window ending at T (F10).
   - exclusion of the last hours from evaluation (F08b), which is flagged.
5. **Outcome-conditioned placement (R10).** F03 `outcome_conditioned.applies = yes` gives an end-anchored design and a flag.
6. **Evaluation selection (R11).** F08b decides the design, and F08a is kept for comparison. unknown leaves the design unclassified unless F03 itself places the evaluated record at a stated time from S or T (fixed_offset, first_observation, observation_count); the coverage is then recorded as not stated and the placement decides. end_relative_last and end_relative_range give an end-anchored design. start_landmark gives start-anchored. exclude_last_hours and coverage_not_stated keep the design within-stay, with a flag. F09 max, mean or another summary gives a patient-level score summary.
7. **Post-prediction input (R08).** An end-dependent input has A(x) ≥ T: at_end means A = T, and after_end means A > T. It is a post-prediction input when A(x) > t. This is unclear when A(x) or t is unknown. A record at S + n, an update or sample within the stay, or a record before T counts as t < T. Processing listed in F12 is a post-prediction input.

`derive` then returns:
- the design, the structure (at start, start-relative, sampled time(s), repeated updates, end-relative, whole stay) and the flags;
- the design prediction time t (R14). This comes from F03 first, then from an exact reported time, then from a common window end. A first observation or an observation count gives no t (from T: t = L, the last observation, and L = T is not assumed); the acquisition bound is kept apart;
- for each window: history L = b − a, lag = t − b, outcome gap g_o = u − t, horizon h = v − u and end offset k = T − t. Each value is null when its anchors cannot be put on a common axis. Fixed-clock records and end-relative sampling give a range for k;
- the update interval and the task-level history;
- whether each eligibility condition uses later information. A stay or coverage duration L_min uses later information when L_min > t − S at the earliest evaluated t. For t = T − g, this holds when g > 0. It is unclear when t is unknown;
- the training and evaluation selections, the aggregation, and a list of unknown states.

`fixed_clock_index(S, T, g, c, P, L)` returns the latest τ = c + mP with S + L ≤ τ ≤ T − g. It returns None when no clock time qualifies, and then no record is made.
For example, take ICU admission at 14:00 on day 1, a 32-h stay, g = 12 h and L = 6 h. The record falls at midnight, 22 h before the end. An exact gap would place it 12 h before the end.
