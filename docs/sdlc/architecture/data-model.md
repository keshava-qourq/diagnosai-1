# Data Model

<!-- sdlc:auto:start entities -->
### users

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| email | citext unique | False | — | False |
| password_hash | text | False | — | False |
| must_set_password | boolean | False | — | False |
| role | text (clinician\|demo_viewer) | False | — | False |
| display_name | text | False | — | False |
| is_active | boolean | False | — | False |
| created_at | timestamptz | False | — | False |

### sessions

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| user_id | uuid | False | users.id | False |
| token_hash | text unique | False | — | False |
| created_at | timestamptz | False | — | False |
| last_activity_at | timestamptz | False | — | False |
| idle_expires_at | timestamptz | False | — | False |
| revoked_at | timestamptz | False | — | True |

### patients

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| dataset_patient_id | text unique | False | — | False |
| display_name | text | False | — | False |
| birth_date | date | False | — | True |
| persona_key | text (synth-hero-01..06 or null) | False | — | True |
| cohort_label | text (journey type or look-alike type) | False | — | True |
| simulated_diagnosis_date | date | False | — | True |
| earliest_reachable_date | date | False | — | True |
| dataset_version | text | False | — | False |
| is_synthetic | boolean | False | — | False |

### fhir_resources

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| resource_type | text | False | — | False |
| resource_fhir_id | text | False | — | False |
| effective_date | date | False | — | True |
| primary_codes | text[] (indexed ICD-10 / LOINC codes) | False | — | True |
| resource | jsonb (untouched source resource) | False | — | False |
| source_file | text | False | — | False |
| loaded_at | timestamptz | False | — | False |

### claim_lines

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| claim_line_ref | text | False | — | False |
| service_date | date | False | — | False |
| diagnosis_codes | text[] | False | — | True |
| procedure_codes | text[] | False | — | True |
| place_of_service | text | False | — | True |
| provider_name | text | False | — | True |
| provider_type | text | False | — | True |
| raw | jsonb (untouched claim line) | False | — | False |

### intake_answers

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| question_key | text | False | — | False |
| question_text | text | False | — | False |
| answer_value | jsonb (value or body-map selection) | False | — | True |
| is_unknown | boolean (I am not sure) | False | — | False |
| answered_at | timestamptz | False | — | False |
| reported_event_date | date (for self-reported care) | False | — | True |

### timeline_items

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| item_date | date | False | — | False |
| category | text (back_pain\|eye\|medication\|lab\|imaging\|visit\|other) | False | — | False |
| description | text | False | — | False |
| source_tags | text[] (Record\|Insurance claim\|You told us) | False | — | False |
| source_refs | jsonb (list of {source_type, source_ref_id}) | False | — | False |
| not_in_records_or_claims | boolean | False | — | False |

### timeline_gaps

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| kind | text (unreachable_history\|gap) | False | — | False |
| start_date | date | False | — | True |
| end_date | date | False | — | False |
| duration_months | integer | False | — | False |

### condition_packs

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| name | text | False | — | False |
| version | text | False | — | False |
| content | jsonb (parsed pack file) | False | — | False |
| checksum | text | False | — | False |
| is_active | boolean | False | — | False |
| loaded_at | timestamptz | False | — | False |

### model_scores

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| model_name | text | False | — | False |
| model_version | text | False | — | False |
| score | numeric | False | — | False |
| imported_at | timestamptz | False | — | False |

### risk_assessments

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| condition_pack_id | uuid | False | condition_packs.id | False |
| as_of_date | date | False | — | False |
| tier | text (high\|moderate\|low\|insufficient_history) | False | — | False |
| rules_score | numeric | False | — | False |
| model_score | numeric | False | — | True |
| combination_rule | text | False | — | False |
| threshold_used | numeric | False | — | False |
| reason_line | text (one-line worklist reason) | False | — | False |
| alternatives | jsonb (named look-alike patterns with supporting items) | False | — | True |
| counter_evidence_rules_fired | jsonb (rule, trigger, tier adjustment) | False | — | True |
| what_we_need | jsonb (missing inputs for insufficient history) | False | — | True |
| suggested_workup | jsonb (item, reason, already_done, result) | False | — | True |
| is_current | boolean | False | — | False |
| created_at | timestamptz | False | — | False |

### evidence_items

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| assessment_id | uuid | False | risk_assessments.id | False |
| polarity | text (for\|against\|conflicting_label) | False | — | False |
| signal_key | text | False | — | False |
| label | text | False | — | False |
| item_date | date | False | — | True |
| source_type | text (fhir_resource\|claim_line\|intake_answer\|imaging_finding) | False | — | False |
| source_ref_id | uuid | False | — | False |
| source_tag | text (Record\|Insurance claim\|You told us) | False | — | False |
| rank | integer (top-evidence ordering) | False | — | True |
| link_resolved | boolean | False | — | False |

### criteria_results

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| assessment_id | uuid | False | risk_assessments.id | False |
| framework | text (ASAS\|SPARTAN) | False | — | False |
| criterion_key | text | False | — | False |
| status | text (met\|not_met\|unknown) | False | — | False |
| points | integer | False | — | True |
| resolution_hint | text (what would resolve an unknown) | False | — | True |
| supporting_refs | jsonb (source refs and dates) | False | — | True |

### imaging_findings

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| fhir_resource_id | uuid | False | fhir_resources.id | False |
| report_date | date | False | — | False |
| modality | text | False | — | True |
| matched_phrase | text | False | — | False |
| quoted_sentence | text | False | — | False |
| char_start | integer | False | — | False |
| char_end | integer | False | — | False |

### clinician_decisions

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| assessment_id | uuid | False | risk_assessments.id | False |
| user_id | uuid | False | users.id | False |
| decision | text (agree\|disagree\|need_more_info) | False | — | False |
| reason | text (required unless agree) | False | — | True |
| tier_shown | text | False | — | False |
| pack_version | text | False | — | False |
| created_at | timestamptz | False | — | False |

### workup_outcomes

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| user_id | uuid | False | users.id | False |
| result | text (negative\|positive\|equivocal) | False | — | False |
| tests | jsonb (test, value, date) | False | — | False |
| previous_tier | text | False | — | False |
| new_tier | text | False | — | False |
| applied_rule | text (pack outcome rule name) | False | — | True |
| patient_update_text | text (plain, no tier or score) | False | — | True |
| recorded_at | timestamptz | False | — | False |

### access_links

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| patient_id | uuid | False | patients.id | False |
| kind | text (invite\|share) | False | — | False |
| token_hash | text unique (hash of a high-entropy random token) | False | — | False |
| created_by_user_id | uuid | False | users.id | True |
| expires_at | timestamptz | False | — | False |
| revoked_at | timestamptz | False | — | True |
| created_at | timestamptz | False | — | False |

### ingest_runs

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| kind | text (bundle\|claims\|scores\|cohort) | False | — | False |
| source_file | text (S3 key) | False | — | False |
| status | text (queued\|running\|succeeded\|failed) | False | — | False |
| counts | jsonb (stored per resource type, patients loaded) | False | — | True |
| failures | jsonb (identifier and reason per skipped item) | False | — | True |
| elapsed_ms | integer | False | — | True |
| ingest_to_summary_ms | integer | False | — | True |
| started_at | timestamptz | False | — | False |

### evaluation_runs

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| requested_by_user_id | uuid | False | users.id | False |
| condition_pack_id | uuid | False | condition_packs.id | False |
| dataset_version | text | False | — | False |
| threshold | numeric | False | — | False |
| status | text (queued\|running\|succeeded\|failed) | False | — | False |
| metrics | jsonb (median lead time, sensitivity by journey, false-High rate, PPV at 5% prevalence, insufficient coverage, evidence-link completeness) | False | — | True |
| confusion_matrix | jsonb (cells with patient ids) | False | — | True |
| started_at | timestamptz | False | — | False |
| finished_at | timestamptz | False | — | True |

### audit_log

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | bigserial | True | — | False |
| occurred_at | timestamptz | False | — | False |
| user_id | uuid | False | users.id | True |
| access_link_id | uuid | False | access_links.id | True |
| patient_id | uuid | False | patients.id | True |
| action | text (view_case\|view_story\|drill_down\|export_packet\|record_decision\|sign_in_refused) | False | — | False |
| detail | jsonb | False | — | True |
| client_ip | inet | False | — | True |
<!-- sdlc:auto:end entities -->

<!-- sdlc:auto:start relationships -->
| Source | Target | Type |
|---|---|---|
| users | sessions | one-to-many |
| patients | fhir_resources | one-to-many |
| patients | claim_lines | one-to-many |
| patients | intake_answers | one-to-many |
| patients | timeline_items | one-to-many |
| patients | timeline_gaps | one-to-many |
| patients | model_scores | one-to-many |
| patients | risk_assessments | one-to-many |
| condition_packs | risk_assessments | one-to-many |
| risk_assessments | evidence_items | one-to-many |
| risk_assessments | criteria_results | one-to-many |
| fhir_resources | imaging_findings | one-to-many |
| patients | clinician_decisions | one-to-many |
| patients | workup_outcomes | one-to-many |
| patients | access_links | one-to-many |
| users | clinician_decisions | one-to-many |
| condition_packs | evaluation_runs | one-to-many |
| patients | audit_log | one-to-many |
<!-- sdlc:auto:end relationships -->

<!-- sdlc:auto:start er-diagram -->
```mermaid
erDiagram
  users {
    uuid id PK
    citext_unique email
    text password_hash
    boolean must_set_password
    text__clinician_demo_viewer_ role
    text display_name
    boolean is_active
    timestamptz created_at
  }
  sessions {
    uuid id PK
    uuid user_id FK
    text_unique token_hash
    timestamptz created_at
    timestamptz last_activity_at
    timestamptz idle_expires_at
    timestamptz revoked_at
  }
  patients {
    uuid id PK
    text_unique dataset_patient_id
    text display_name
    date birth_date
    text__synth_hero_01__06_or_null_ persona_key
    text__journey_type_or_look_alike_type_ cohort_label
    date simulated_diagnosis_date
    date earliest_reachable_date
    text dataset_version
    boolean is_synthetic
  }
  fhir_resources {
    uuid id PK
    uuid patient_id FK
    text resource_type
    text resource_fhir_id
    date effective_date
    text____indexed_ICD_10___LOINC_codes_ primary_codes
    jsonb__untouched_source_resource_ resource
    text source_file
    timestamptz loaded_at
  }
  claim_lines {
    uuid id PK
    uuid patient_id FK
    text claim_line_ref
    date service_date
    text__ diagnosis_codes
    text__ procedure_codes
    text place_of_service
    text provider_name
    text provider_type
    jsonb__untouched_claim_line_ raw
  }
  intake_answers {
    uuid id PK
    uuid patient_id FK
    text question_key
    text question_text
    jsonb__value_or_body_map_selection_ answer_value
    boolean__I_am_not_sure_ is_unknown
    timestamptz answered_at
    date__for_self_reported_care_ reported_event_date
  }
  timeline_items {
    uuid id PK
    uuid patient_id FK
    date item_date
    text__back_pain_eye_medication_lab_imaging_visit_other_ category
    text description
    text____Record_Insurance_claim_You_told_us_ source_tags
    jsonb__list_of__source_type__source_ref_id__ source_refs
    boolean not_in_records_or_claims
  }
  timeline_gaps {
    uuid id PK
    uuid patient_id FK
    text__unreachable_history_gap_ kind
    date start_date
    date end_date
    integer duration_months
  }
  condition_packs {
    uuid id PK
    text name
    text version
    jsonb__parsed_pack_file_ content
    text checksum
    boolean is_active
    timestamptz loaded_at
  }
  model_scores {
    uuid id PK
    uuid patient_id FK
    text model_name
    text model_version
    numeric score
    timestamptz imported_at
  }
  risk_assessments {
    uuid id PK
    uuid patient_id FK
    uuid condition_pack_id FK
    date as_of_date
    text__high_moderate_low_insufficient_history_ tier
    numeric rules_score
    numeric model_score
    text combination_rule
    numeric threshold_used
    text__one_line_worklist_reason_ reason_line
    jsonb__named_look_alike_patterns_with_supporting_items_ alternatives
    jsonb__rule__trigger__tier_adjustment_ counter_evidence_rules_fired
    jsonb__missing_inputs_for_insufficient_history_ what_we_need
    jsonb__item__reason__already_done__result_ suggested_workup
    boolean is_current
    timestamptz created_at
  }
  evidence_items {
    uuid id PK
    uuid assessment_id FK
    text__for_against_conflicting_label_ polarity
    text signal_key
    text label
    date item_date
    text__fhir_resource_claim_line_intake_answer_imaging_finding_ source_type
    uuid source_ref_id
    text__Record_Insurance_claim_You_told_us_ source_tag
    integer__top_evidence_ordering_ rank
    boolean link_resolved
  }
  criteria_results {
    uuid id PK
    uuid assessment_id FK
    text__ASAS_SPARTAN_ framework
    text criterion_key
    text__met_not_met_unknown_ status
    integer points
    text__what_would_resolve_an_unknown_ resolution_hint
    jsonb__source_refs_and_dates_ supporting_refs
  }
  imaging_findings {
    uuid id PK
    uuid patient_id FK
    uuid fhir_resource_id FK
    date report_date
    text modality
    text matched_phrase
    text quoted_sentence
    integer char_start
    integer char_end
  }
  clinician_decisions {
    uuid id PK
    uuid patient_id FK
    uuid assessment_id FK
    uuid user_id FK
    text__agree_disagree_need_more_info_ decision
    text__required_unless_agree_ reason
    text tier_shown
    text pack_version
    timestamptz created_at
  }
  workup_outcomes {
    uuid id PK
    uuid patient_id FK
    uuid user_id FK
    text__negative_positive_equivocal_ result
    jsonb__test__value__date_ tests
    text previous_tier
    text new_tier
    text__pack_outcome_rule_name_ applied_rule
    text__plain__no_tier_or_score_ patient_update_text
    timestamptz recorded_at
  }
  access_links {
    uuid id PK
    uuid patient_id FK
    text__invite_share_ kind
    text_unique__hash_of_a_high_entropy_random_token_ token_hash
    uuid created_by_user_id FK
    timestamptz expires_at
    timestamptz revoked_at
    timestamptz created_at
  }
  ingest_runs {
    uuid id PK
    text__bundle_claims_scores_cohort_ kind
    text__S3_key_ source_file
    text__queued_running_succeeded_failed_ status
    jsonb__stored_per_resource_type__patients_loaded_ counts
    jsonb__identifier_and_reason_per_skipped_item_ failures
    integer elapsed_ms
    integer ingest_to_summary_ms
    timestamptz started_at
  }
  evaluation_runs {
    uuid id PK
    uuid requested_by_user_id FK
    uuid condition_pack_id FK
    text dataset_version
    numeric threshold
    text__queued_running_succeeded_failed_ status
    jsonb__median_lead_time__sensitivity_by_journey__false_High_rate__PPV_at_5__prevalence__insufficient_coverage__evidence_link_completeness_ metrics
    jsonb__cells_with_patient_ids_ confusion_matrix
    timestamptz started_at
    timestamptz finished_at
  }
  audit_log {
    bigserial id PK
    timestamptz occurred_at
    uuid user_id FK
    uuid access_link_id FK
    uuid patient_id FK
    text__view_case_view_story_drill_down_export_packet_record_decision_sign_in_refused_ action
    jsonb detail
    inet client_ip
  }
  users ||--o{ sessions : "one-to-many"
  patients ||--o{ fhir_resources : "one-to-many"
  patients ||--o{ claim_lines : "one-to-many"
  patients ||--o{ intake_answers : "one-to-many"
  patients ||--o{ timeline_items : "one-to-many"
  patients ||--o{ timeline_gaps : "one-to-many"
  patients ||--o{ model_scores : "one-to-many"
  patients ||--o{ risk_assessments : "one-to-many"
  condition_packs ||--o{ risk_assessments : "one-to-many"
  risk_assessments ||--o{ evidence_items : "one-to-many"
  risk_assessments ||--o{ criteria_results : "one-to-many"
  fhir_resources ||--o{ imaging_findings : "one-to-many"
  patients ||--o{ clinician_decisions : "one-to-many"
  patients ||--o{ workup_outcomes : "one-to-many"
  patients ||--o{ access_links : "one-to-many"
  users ||--o{ clinician_decisions : "one-to-many"
  condition_packs ||--o{ evaluation_runs : "one-to-many"
  patients ||--o{ audit_log : "one-to-many"
```
<!-- sdlc:auto:end er-diagram -->
