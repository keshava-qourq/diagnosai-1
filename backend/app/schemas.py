"""Pydantic request and response models.

One pair per entity in the approved data model, plus the placeholder every
generated route returns until it has been implemented. Every model is an ApiModel,
so its JSON uses camelCase names (app/api_model.py).
"""

from typing import Literal

from app.api_model import ApiModel


class StubResponse(ApiModel):
    """What a generated route returns until someone implements it.

    A stub that returns a typed body rather than raising keeps the service
    startable and its OpenAPI document complete, so the frontend can be built
    against the agreed shape while the handlers are still being written.
    """

    endpoint: str
    status: str = "not_implemented"
    detail: str = "Scaffolded from the approved API spec; no behaviour yet."


class UserCreate(ApiModel):
    email: str
    role: str


class UserRead(ApiModel):
    id: str
    email: str
    role: str


class SignInRequest(ApiModel):
    """Email and password of a seeded account."""

    email: str
    password: str


class SignInResponse(ApiModel):
    """The opaque session token, with what the interface needs to route the user.

    `password_change_required` is true while the account holds the placeholder password.
    """

    token: str
    role: str
    password_change_required: bool


class SetPasswordRequest(ApiModel):
    """The current password (the placeholder on first sign-in) and the new one."""

    current_password: str
    new_password: str


class SetPasswordResponse(ApiModel):
    """Confirmation that the new password is stored."""

    password_change_required: bool


class SignOutResponse(ApiModel):
    """Confirmation that the current session is ended and its token no longer works."""

    signed_out: bool


class AccountRead(ApiModel):
    """The signed-in account and its role, for the interface to display."""

    id: str
    email: str
    role: str
    password_change_required: bool


class BundleLoadRequest(ApiModel):
    """Which supplied synthetic FHIR R4 bundle files to load.

    The files are read from object storage by their keys, so one or more keys and the
    dataset version they belong to are all the load needs to begin.
    """

    s3_keys: list[str]
    dataset_version: str | None = None


class SkippedResource(ApiModel):
    """A resource the load did not store: an unused type or one that failed validation.

    Carries the resource's identifier and the reason so the operator can see what was
    left out without the whole file aborting (AC-002).
    """

    resource_type: str
    identifier: str
    reason: str


class BundleLoadReport(ApiModel):
    """The outcome of loading one or more bundle files.

    `counts_by_type` reports how many of each of the eight used resource types were stored
    per the patient identifier; `skipped` lists each skipped or rejected resource;
    `replaced` says whether an already loaded record set was replaced (AC-003).
    """

    ingest_run_id: str
    patient_id: str
    counts_by_type: dict[str, int]
    skipped: list[SkippedResource]
    replaced: bool
    elapsed_ms: int


class FailedBundleFile(ApiModel):
    """A bundle file that could not be loaded; the rest of the load carries on (AC-018)."""

    source_file: str
    reason: str


class BundleLoadResponse(ApiModel):
    """The outcome of a bundle load of one or many files, with the totals (AC-018).

    `reports` has one entry per loaded file; `failed_files` lists each file that failed;
    `patients_loaded` and `failure_count` are the totals; `elapsed_ms` is the whole load.
    """

    reports: list[BundleLoadReport]
    failed_files: list[FailedBundleFile]
    patients_loaded: int
    failure_count: int
    elapsed_ms: int


class ClaimsLoadRequest(ApiModel):
    """Which supplied synthetic claims file to load, read from object storage by its key."""

    s3_key: str
    dataset_version: str | None = None


class UnmatchedClaimIdentifier(ApiModel):
    """A patient identifier in the claims file that matches no loaded FHIR Patient.

    Its claim lines are attached to no patient (AC-005).
    """

    patient_identifier: str
    line_count: int
    reason: str


class ClaimsLoadReport(ApiModel):
    """The outcome of a claims load.

    `lines_stored` counts the claim lines linked to a matched patient; `patient_ids` are
    the patients they were linked to; `errors` lists each unmatched patient identifier.
    """

    ingest_run_id: str
    patient_ids: list[str]
    lines_stored: int
    errors: list[UnmatchedClaimIdentifier]
    elapsed_ms: int


class ModelScoresLoadRequest(ApiModel):
    """Which supplied file of pre-computed boosted-tree scores to import, read by its key.

    The file holds one score per patient identifier. `model_name` and `model_version` are
    recorded against every score; when omitted they are read from the file. Import only:
    nothing is trained (AC-036, AC-039).
    """

    s3_key: str
    model_name: str | None = None
    model_version: str | None = None
    dataset_version: str | None = None


class ModelScoresLoadReport(ApiModel):
    """The outcome of a model score import.

    `scores_stored` counts the scores stored against a patient; `patient_ids` are those
    patients; `patients_without_score` lists the loaded patients the file gave no score
    (AC-036); `unmatched_identifiers` lists file identifiers that match no patient.
    """

    ingest_run_id: str
    model_name: str
    model_version: str
    scores_stored: int
    patient_ids: list[str]
    patients_without_score: list[str]
    unmatched_identifiers: list[str]
    elapsed_ms: int


class LinkIssueRequest(ApiModel):
    """Which kind of link to issue ("invite" or "share") and how long it stays valid."""

    kind: str
    expires_in_hours: int


class LinkIssueResponse(ApiModel):
    """The issued link. `token` is the plaintext, returned this once; only its hash is stored."""

    link_id: str
    patient_id: str
    kind: str
    token: str
    expires_at: str


class LinkRevokeResponse(ApiModel):
    """Confirmation that the link is revoked and no longer returns patient data."""

    link_id: str
    revoked: bool


class ShareResponse(ApiModel):
    """The tokenised share link and the QR payload that encodes the same link.

    `token` is the share token (never the invite token) and `link_id` identifies the link
    for DELETE /api/links/{link_id}. `share_link` is the link to hand to the clinician and
    `qr_payload` is the exact text the QR code encodes, equal to `share_link`. Nothing is
    sent by email or SMS.
    """

    label: str
    link_id: str
    token: str
    share_link: str
    qr_payload: str
    expires_at: str


class PortalStoryItem(ApiModel):
    """One dated item of the patient's health story, in plain language.

    `source_tags` are the labels shown ("Record", "Insurance claim", "You told us");
    `detail_lines` are the expandable summary lines. No score, tier or disease name.
    """

    id: str
    date: str | None = None
    description: str
    source_tags: list[str]
    detail_lines: list[str] = []


class PortalStoryGap(ApiModel):
    """A stretch of history worded as records we could not reach."""

    start_date: str
    end_date: str
    message: str


class PortalWorkupUpdate(ApiModel):
    """The calm post-workup update, present only after a negative workup is recorded.

    `tests_done` names each test in plain words, `ruled_out` says what the tests did not
    find and `if_symptoms_change` says what to do if symptoms change. No risk score, tier
    or named-disease statement (AC-115).
    """

    title: str
    summary: str
    tests_done: list[str]
    ruled_out: list[str]
    if_symptoms_change: str
    recorded_at: str | None = None


class PortalHealthStory(ApiModel):
    """The health story for the invite-link holder only, with the synthetic label.

    `workup_update` is None until a negative workup outcome is recorded.
    """

    label: str
    items: list[PortalStoryItem]
    gaps: list[PortalStoryGap] = []
    workup_update: PortalWorkupUpdate | None = None


class IntakeQuestion(ApiModel):
    """One intake question with its 'why we ask' note.

    `answer_type` is "duration", "yes_no", "choice", "text" or "body_map"; `options` lists the
    choices when there are any. Every question can be answered "I'm not sure".
    """

    question_id: str
    text: str
    why_we_ask: str
    answer_type: str
    options: list[str] = []


class IntakeProgress(ApiModel):
    """Where the patient is in the intake: `position` is the 1-based number of the current
    question (or `total` when done), `answered` and `remaining` count the questions."""

    position: int
    answered: int
    remaining: int
    total: int


class IntakeNextResponse(ApiModel):
    """The next unanswered question, or none with `done` true when the intake is complete."""

    label: str
    question: IntakeQuestion | None = None
    progress: IntakeProgress
    done: bool


class IntakeAnswerRequest(ApiModel):
    """One answer. Send `unknown` true for "I'm not sure" (stored as unknown, not as a No).

    `answer` is the value for every other question; `body_map_areas` holds the affected areas
    of the body map question.
    """

    question_id: str
    answer: str | None = None
    unknown: bool = False
    body_map_areas: list[str] = []


class IntakeAnswerResponse(ApiModel):
    """Confirmation that the answer is saved; `unknown` says it was stored as unknown."""

    label: str
    saved: bool
    unknown: bool
    progress: IntakeProgress
    done: bool


class VisitPrepPattern(ApiModel):
    """One pattern worth raising at the visit; `dates` are the ISO dates behind it."""

    title: str
    description: str
    dates: list[str] = []


class VisitPrepQuestion(ApiModel):
    """One suggested question to ask, for example 'Could this be inflammatory back pain?'."""

    text: str


class VisitPrepSummary(ApiModel):
    """The visit-prep summary for the invite-link holder only.

    `history_account` is the plain-language account of the history, `patterns` the patterns
    worth raising and `questions` the suggested questions. No risk score, tier or named
    disease statement (AC-068); all three parts are present with or without the wording pass.
    """

    label: str
    history_account: str
    patterns: list[VisitPrepPattern]
    questions: list[VisitPrepQuestion]


class DemoPersona(ApiModel):
    """One hero persona (synth-hero-01..06) of the demo persona picker."""

    patient_id: str
    name: str
    summary: str | None = None


class DemoPersonasResponse(ApiModel):
    """The six hero personas; `invite_link` is set only when a persona was selected."""

    label: str
    personas: list[DemoPersona]
    selected_patient_id: str | None = None
    invite_link: LinkIssueResponse | None = None


class IngestRunRead(ApiModel):
    """One entry of the ingest run log."""

    id: str
    kind: str
    source_file: str
    status: str
    counts_by_type: dict[str, int]
    failures: list[SkippedResource]
    elapsed_ms: int
    patients_loaded: int = 0
    failure_count: int = 0
    patient_id: str | None = None
    ingest_to_summary_ms: int | None = None
    started_at: str


class TimelineHeader(ApiModel):
    """The reachability header: how far back the loaded history reaches and from which sources."""

    earliest_reachable_date: str | None = None
    span: str
    sources_present: list[str]
    sources_absent: list[str] = []


class SourceLink(ApiModel):
    """A link from a timeline item to one underlying source.

    `tag` is the label shown: "Record", "Insurance claim" or "You told us".
    `source_type` is "record", "claim" or "intake"; with `source_ref_id` it is what
    GET /api/sources/{source_type}/{source_ref_id} resolves (AC-009 to AC-011).
    """

    tag: str
    source_type: str
    source_ref_id: str


class TimelineItem(ApiModel):
    """One dated timeline item.

    `sources` holds every contributing source tag ("record", "claim", "intake"); a record
    and a claim line for the same service, date and provider are one item with both (AC-007).
    `source_links` has one tagged link per contributing source, so a merged item shows both
    tags (AC-012).
    """

    id: str
    date: str
    description: str
    category: str
    sources: list[str]
    source_links: list[SourceLink] = []
    annotation: str | None = None


class QuoteOffset(ApiModel):
    """The start and end character offsets of a quoted sentence in `text`, for highlighting."""

    start: int
    end: int


class SourceDetail(ApiModel):
    """The underlying source an evidence item, criterion or finding resolves to.

    `source_type` is "record", "claim" or "intake"; `source_tag` is the label shown. `raw_values`
    holds the FHIR resource, claim line or intake answer as stored. For an intake source,
    `question` and `answer` carry the question asked and the answer given. `text` is the report
    text when there is one, and `quote_offsets` mark the quoted sentences in it.
    """

    source_type: str
    source_ref_id: str
    date: str | None = None
    source_tag: str
    raw_values: dict[str, object]
    question: str | None = None
    answer: str | None = None
    text: str | None = None
    quote_offsets: list[QuoteOffset] = []


class FailedEvidenceLink(ApiModel):
    """An evidence item without a resolvable source link, and why."""

    signal_key: str
    source_type: str | None = None
    source_ref_id: str | None = None
    reason: str


class EvidenceLinkCompleteness(ApiModel):
    """The share of evidence items with a resolvable source link (AC-049); target 100%."""

    total: int
    resolvable: int
    percentage: float
    target: float = 100.0
    meets_target: bool
    failures: list[FailedEvidenceLink] = []


class ConditionPackRead(ApiModel):
    """The active condition pack: its name, version and checksum.

    Shown on the case summary and stamped on every result (AC-019, AC-021).
    """

    name: str
    version: str
    checksum: str


class ConditionPackReloadResponse(ApiModel):
    """The outcome of a successful reload: the pack now in force.

    `changed` says whether it differs from the pack that was in force before.
    """

    name: str
    version: str
    checksum: str
    changed: bool


class TimelineGap(ApiModel):
    """A band with no reachable history: `unreachable_history` or a `gap` of 12 months or more."""

    kind: str
    start_date: str
    end_date: str
    months: int


class TimelineResponse(ApiModel):
    """The merged chronological timeline, after the category filter.

    `hidden_count` is the number of items the filter hid (AC-008).
    """

    label: str
    patient_id: str
    header: TimelineHeader
    items: list[TimelineItem]
    gaps: list[TimelineGap]
    hidden_count: int


class SignalItem(ApiModel):
    """One record, claim line or intake answer that contributed to a detected signal."""

    source_type: str
    source_ref_id: str
    date: str | None = None
    description: str
    code: str | None = None
    provider: str | None = None


class DetectedSignal(ApiModel):
    """A signal-map signal found across records, claims and intake answers, counted once.

    `tag` is "Record", "Insurance claim" or "You told us". `date` is the earliest
    qualifying date. `items` lists the contributing items and `source_links` links each
    one to its source. The optional fields are set by the signals that carry them:
    laboratory (`value`, `units`, `reference_range`, `result_date`), care-seeking
    (`visit_count`, `provider_type_count`, `period_start`, `period_end`) and
    patient-reported (`question`, `answer`) (AC-023 to AC-028).
    """

    key: str
    name: str
    category: str
    tag: str
    date: str | None = None
    items: list[SignalItem]
    source_links: list[SourceLink] = []
    value: str | None = None
    units: str | None = None
    reference_range: str | None = None
    result_date: str | None = None
    visit_count: int | None = None
    provider_type_count: int | None = None
    period_start: str | None = None
    period_end: str | None = None
    question: str | None = None
    answer: str | None = None


class CriterionResult(ApiModel):
    """One referral criterion and whether it is met.

    `status` is "met", "not_met" or "unknown"; "unknown" is used when the underlying data is
    absent and is never reported as "not_met" (AC-031). `reason` explains the status, for
    example "unknown — data not available". `dates` and `items` are those that satisfy a met
    criterion (AC-029).
    """

    key: str
    name: str
    status: str
    reason: str | None = None
    resolution: str | None = None
    dates: list[str] = []
    items: list[SignalItem] = []
    source_links: list[SourceLink] = []


class SpartanItemPoints(ApiModel):
    """The points one SPARTAN item contributes, with the points it can give when present.

    `resolution` names what would resolve an unknown item, for example "HLA-B27 never ordered".
    `items` and `source_links` are the evidence behind a met or not met item.
    """

    key: str
    name: str
    points: int
    configured_points: int
    status: str
    reason: str | None = None
    resolution: str | None = None
    items: list[SignalItem] = []
    source_links: list[SourceLink] = []


class SpartanResult(ApiModel):
    """The SPARTAN points: per-item points, the total and the configured threshold result (AC-030).

    `threshold_reached` is None when the patient is over 45 or no threshold is configured.
    """

    items: list[SpartanItemPoints]
    total: int
    threshold: int
    threshold_reached: bool | None = None
    statement: str


class CriteriaResults(ApiModel):
    """The ASAS entry criterion, each additional ASAS flag and the SPARTAN points."""

    asas_entry: CriterionResult
    asas_flags: list[CriterionResult]
    spartan: SpartanResult


class EvidenceMatch(ApiModel):
    """One record, claim line or intake answer that triggered a rule.

    `source` is the raw "record:Type/id" or "claim:id" reference; `source_type` and
    `source_ref_id` are what GET /api/sources/{source_type}/{source_ref_id} resolves.
    """

    code: str | None = None
    description: str | None = None
    source: str | None = None
    date: str | None = None
    source_type: str | None = None
    source_ref_id: str | None = None


class CounterEvidenceRule(ApiModel):
    """A counter-evidence rule from the condition pack that fired for this patient.

    `name` is the rule as the pack names it, `evidence` lists the items that triggered it
    and `tier_adjustment` states in words the adjustment it caused (AC-052). `points` is
    the score the rule subtracts and `tier_cap` the highest tier it still allows, when it
    caps one (AC-051). `statement` is worded as a consideration, never a diagnosis.
    """

    id: str
    name: str
    points: int = 0
    tier_cap: str | None = None
    tier_adjustment: str
    statement: str | None = None
    evidence: list[EvidenceMatch] = []
    source_links: list[SourceLink] = []


class LookAlike(ApiModel):
    """A look-alike pattern the patient's data fits, naming the alternative (AC-050).

    `alternative` is the named alternative, for example "pattern consistent with osteitis
    condensans ilii". `statement` words it as a consideration, not a diagnosis.
    `tier_cap` is the highest tier the pattern still allows, when it caps one.
    """

    id: str
    name: str
    alternative: str
    statement: str | None = None
    points: int = 0
    tier_cap: str | None = None
    tier_adjustment: str | None = None
    evidence: list[EvidenceMatch] = []
    source_links: list[SourceLink] = []


class ScoreResponse(ApiModel):
    """The patient's score as of the chosen date, with the detected signals.

    Uses only data on or before `as_of_date`; the same patient and date give the same result.
    `tier` is "Insufficient history" when reachable history is below the pack's sufficiency
    threshold, and then never Low, Moderate or High. `what_we_need` names the specific
    missing inputs at that tier (AC-041) and is empty otherwise. `low_tier_notice` is set at
    the Low tier and says the absence of a flag is not a negative finding (AC-043).

    `tier_before_counter_evidence` is the tier the ASAS-style rules alone reached, so the
    pull-down the counter-evidence and look-alike rules caused can be read against the final
    `tier` (AC-050, AC-052). `counter_evidence` lists each fired counter-evidence rule with
    its triggering evidence and its tier adjustment; `look_alikes` lists each look-alike
    pattern with the alternative it names; `named_alternatives` collects those alternatives
    as sentences worded as a consideration, not a diagnosis.
    """

    patient_id: str
    as_of_date: str | None = None
    score: int
    rules_score: int
    model_score: dict[str, object] | None = None
    combination: dict[str, object]
    tier: str
    tier_before_counter_evidence: str | None = None
    what_we_need: list[str] = []
    low_tier_notice: str | None = None
    signals: list[dict[str, object]]
    detected_signals: list[DetectedSignal] = []
    criteria_results: CriteriaResults | None = None
    top_evidence: list[dict[str, object]]
    counter_evidence: list[CounterEvidenceRule] = []
    look_alikes: list[LookAlike] = []
    named_alternatives: list[str] = []
    workup: list[str]
    pack: dict[str, str]
    pack_name: str
    pack_version: str


class ReplayTier(ApiModel):
    """The earliest date one tier ("Moderate" or "High") would first have been reached.

    `reached` is false when the history never reaches the tier; `date` is then None and no
    date is invented. `evidence` is what was present on `date` and nothing dated later.
    """

    tier: str
    reached: bool
    date: str | None = None
    evidence: list[DetectedSignal] = []
    statement: str


class UnconnectedFact(ApiModel):
    """A fact in the history that nobody connected, linked to its source."""

    description: str
    date: str | None = None
    source_links: list[SourceLink] = []


class ReplayResponse(ApiModel):
    """The replay: the actual timeline against the earliest date each tier would have fired.

    `steps` is the actual timeline. `earliest_tiers` has one entry for Moderate and one for
    High. `lead_time_days` is the earliest qualifying tier date to `simulated_diagnosis_date`,
    and is None, with `lead_time_statement` saying why, when there is no simulated diagnosis
    date or no tier was reached (AC-046).
    """

    label: str
    domain_assumption: str | None = None
    patient_id: str
    steps: list[dict[str, object]]
    earliest_tiers: list[ReplayTier]
    earliest_qualifying_date: str | None = None
    simulated_diagnosis_date: str | None = None
    lead_time_days: int | None = None
    lead_time_years: int | None = None
    lead_time_months: int | None = None
    lead_time_statement: str
    unconnected_facts: list[UnconnectedFact] = []


class CaseSummaryResponse(ApiModel):
    """The one-page case summary, the same whether opened from the worklist or a shared link.

    `result` is the scoring as of the summary date (tier, as-of date, pack version, top
    evidence, evidence against, conflicting labels, named alternatives, workup or what we
    need). `asas` holds the ASAS entry criterion and flags, `evidence_items` the stored
    evidence, `imaging_findings` the imaging access, `items` the record items behind the
    timeline and labs. `label` is the synthetic-data label. A consideration, never a diagnosis.
    """

    label: str
    patient_id: str
    patient_name: str | None = None
    asas: dict[str, object] | None = None
    evidence_items: list[dict[str, object]] = []
    imaging_findings: list[dict[str, object]] = []
    counts_by_type: dict[str, int] = {}
    items: list[dict[str, object]] = []
    result: dict[str, object] | None = None


class TopEvidenceItem(ApiModel):
    """One top evidence item of the case summary card, with its date and source tag.

    `source_tag` is "Record", "Insurance claim" or "You told us"; `source_links` resolve
    to the underlying sources.
    """

    key: str
    name: str
    date: str | None = None
    source_tag: str
    source_links: list[SourceLink] = []


class EvidenceAgainstItem(ApiModel):
    """One item of evidence against the flag, with its date and the source that opens it.

    `source_type` and `source_ref_id` are what GET /api/sources/{source_type}/{source_ref_id}
    resolves: a record, claim line, intake answer or quoted report sentence (AC-091, AC-092).
    """

    key: str
    name: str
    statement: str | None = None
    date: str | None = None
    source_tag: str | None = None
    source_type: str | None = None
    source_ref_id: str | None = None
    source_links: list[SourceLink] = []


class ConflictingLabelItem(ApiModel):
    """An existing label in the record that conflicts with the flag, with its date and source (AC-090)."""

    label: str
    date: str | None = None
    source_type: str | None = None
    source_ref_id: str | None = None
    source_links: list[SourceLink] = []


class NamedAlternative(ApiModel):
    """A look-alike pattern to consider, from the pack's configured look-alikes only (AC-096 to AC-098).

    `name` is the pattern as worded, for example "pattern consistent with osteitis condensans
    ilii". `supporting_items` are the evidence behind it, `suggested_next_step` is the review
    suggested (never an order or treatment change) and `statement` says it is a pattern to
    consider and not a diagnosis.
    """

    id: str
    name: str
    supporting_items: list[EvidenceMatch] = []
    source_links: list[SourceLink] = []
    suggested_next_step: str | None = None
    statement: str


class WorkupItem(ApiModel):
    """One suggested test or referral with its one-line reason, or a test already done.

    `status` is "suggested" or "done". `reason` ties the item to the patient's own evidence
    or to the criterion it would resolve. A done item carries `done_date` and `done_result`
    and is not suggested again. A suggestion only: nothing here orders, prescribes,
    schedules or bills (AC-099 to AC-101).
    """

    name: str
    status: str
    reason: str
    done_date: str | None = None
    done_result: str | None = None
    source_links: list[SourceLink] = []


class CaseSummaryPageResponse(ApiModel):
    """The one-page case summary: every section a clinician needs for a decision (AC-085 to AC-088).

    `tier`, `as_of_date`, `pack_name` and `pack_version` form the top card, with at most five
    `top_evidence` items. `evidence_against` lists the counter-evidence rules that fired and
    `evidence_against_statement` says explicitly when none was found. `conflicting_labels`
    names labels that disagree. `criteria` holds ASAS and SPARTAN, each met, not met or
    unknown. `named_alternatives` are worded as considerations. `workup` is suggested
    reasoning, never an order, and `workup_reasoning` explains it; `what_we_need` lists the
    missing inputs when the tier is Insufficient history. `statement` words the result as a
    consideration, never a diagnosis. `label` is the synthetic-data label.
    """

    label: str
    domain_assumption: str | None = None
    patient_id: str
    patient_name: str | None = None
    tier: str
    as_of_date: str | None = None
    pack_name: str
    pack_version: str
    statement: str
    top_evidence: list[TopEvidenceItem] = []
    evidence_against: list[CounterEvidenceRule] = []
    evidence_against_statement: str
    conflicting_labels: list[str] = []
    evidence_against_items: list[EvidenceAgainstItem] = []
    conflicting_label_items: list[ConflictingLabelItem] = []
    plain_statements: list[str] = []
    criteria: CriteriaResults | None = None
    named_alternatives: list[str] = []
    alternatives: list[NamedAlternative] = []
    look_alikes: list[LookAlike] = []
    workup: list[str] = []
    workup_reasoning: str | None = None
    workup_items: list[WorkupItem] = []
    what_we_need: list[str] = []


class WorklistRow(ApiModel):
    """One patient row of the worklist, at the tier of the latest scoring (AC-075, AC-078).

    `tier` is the current tier and `last_scored_date` the date it was last scored, so a
    changed tier shows with its new date. `reason` is the one-line reason for the tier,
    `history_span` the reachable history span and `intake_complete` whether the patient's
    intake is complete.
    """

    patient_id: str
    patient_name: str | None = None
    tier: str
    reason: str
    history_span: str
    earliest_reachable_date: str | None = None
    intake_complete: bool
    last_scored_date: str | None = None


class WorklistResponse(ApiModel):
    """The worklist after the status filter and search.

    `items` are ordered High, Moderate, Insufficient history, Low, and `ordering_rule` states
    that rule for display (AC-075). `matching_count` is the number of rows matching the
    filter and search (AC-077).
    """

    label: str
    domain_assumption: str | None = None
    ordering_rule: str
    items: list[WorklistRow]
    matching_count: int


OutcomeResult = Literal["positive", "negative", "equivocal", "borderline"]
OverallOutcome = Literal["positive", "negative", "equivocal"]


class OutcomeCreateRequest(ApiModel):
    """The results of a workup done outside the tool (AC-111, AC-113).

    `hla_b27_result`, `crp_result` and `si_joint_mri_result` are each required; a missing one
    is refused with the result named. `crp_value_mg_l` is the CRP value and `workup_date` the
    ISO date the workup was done.
    """

    hla_b27_result: OutcomeResult | None = None
    crp_result: OutcomeResult | None = None
    crp_value_mg_l: float | None = None
    si_joint_mri_result: OutcomeResult | None = None
    workup_date: str | None = None


class OutcomeRead(ApiModel):
    """A recorded workup outcome and the tier change it caused.

    `outcome` is the overall result (positive, negative or equivocal). `tier` is the tier now
    shown and `previous_tier` the tier before the outcome, kept in the history. `reason` is
    'workup negative' for a negative outcome. `applied_rule` names the pack outcome rule that
    changed the tier and is None when the pack defines no rule. `patient_update_text` is the
    generated patient update, with no tier or score in it.
    """

    id: str
    patient_id: str
    outcome: OverallOutcome
    hla_b27_result: OutcomeResult
    crp_result: OutcomeResult
    crp_value_mg_l: float | None = None
    si_joint_mri_result: OutcomeResult
    workup_date: str | None = None
    tier: str
    previous_tier: str
    reason: str
    applied_rule: str | None = None
    patient_update_text: str
    recorded_by: str
    recorded_at: str


DecisionChoice = Literal["agree", "disagree", "need_more_info"]


class DecisionCreateRequest(ApiModel):
    """The clinician's decision and free-text reason.

    A reason is required for `disagree` and `need_more_info`; a blank reason does not count.
    """

    decision: DecisionChoice
    reason: str | None = None


class DecisionRead(ApiModel):
    """One recorded decision with its author, time, tier shown and pack version (AC-107, AC-109)."""

    id: str
    patient_id: str
    decision: DecisionChoice
    reason: str | None = None
    author_id: str
    author_email: str
    recorded_at: str
    tier_shown: str
    pack_version: str


class DecisionExportEntry(ApiModel):
    """One decision of the feedback export, with its patient, tier and pack version (AC-110)."""

    id: str
    patient_id: str
    decision: DecisionChoice
    reason: str | None = None
    author_id: str
    recorded_at: str
    tier_shown: str
    pack_version: str


class DecisionExportResponse(ApiModel):
    """Every recorded decision, oldest first, for engine tuning."""

    exported_at: str
    count: int
    decisions: list[DecisionExportEntry]


class ReferralPacketResponse(ApiModel):
    """The generated referral packet: a time-limited link to its PDF (AC-117 to AC-119).

    `url` is the pre-signed link and `expires_at` the ISO time it stops working.
    `pack_version` and `generated_at` are the condition pack version and generation date
    printed in the packet; `label` is the synthetic proof-of-concept marker it carries.
    """

    packet_id: str
    url: str
    expires_at: str
    pack_version: str
    generated_at: str
    label: str


class EvaluationRunRequest(ApiModel):
    """Start a full-cohort evaluation at the chosen operating threshold (0 to 1)."""

    threshold: float


class EvaluationRunAccepted(ApiModel):
    """The run is accepted; its figures are read by polling with `run_id`."""

    run_id: str
    threshold: float
    status: str


class ConfusionCell(ApiModel):
    """One cell of the confusion matrix: its patient count and the patients behind it."""

    count: int
    patient_ids: list[str] = []


class ConfusionMatrix(ApiModel):
    """Flagged and not flagged against labelled positive and labelled negative, at `threshold`."""

    threshold: float
    true_positive: ConfusionCell
    false_positive: ConfusionCell
    false_negative: ConfusionCell
    true_negative: ConfusionCell
    total_scored: int


class MedianLeadTime(ApiModel):
    """Median lead time in days between the first flag and the simulated diagnosis date."""

    threshold: float
    median_days: float | None = None
    patients_counted: int = 0


class JourneySensitivity(ApiModel):
    """Sensitivity for one journey type: "strong", "weak" or "side_door"."""

    journey: str
    threshold: float
    sensitivity: float | None = None
    positives: int
    detected: int


class LookAlikeFalseHighRate(ApiModel):
    """The share of one look-alike type (for example fibromyalgia) that scored High."""

    look_alike_type: str
    threshold: float
    rate: float | None = None
    patients: int
    false_high: int


class ReweightedPpv(ApiModel):
    """Positive predictive value re-weighted to the stated prevalence (5%)."""

    threshold: float
    prevalence: float = 0.05
    ppv: float | None = None


class InsufficientHistoryCoverage(ApiModel):
    """How many patients with too little history were given 'Insufficient history'."""

    threshold: float
    coverage: float | None = None
    thin_patients: int
    labelled_insufficient: int


class EvidenceLinkCompletenessMetric(ApiModel):
    """The share of evidence items with a resolvable source link."""

    total: int
    resolvable: int
    percentage: float | None = None


class EvaluationMetrics(ApiModel):
    """Every PRD metric, each computed at the threshold in force."""

    median_lead_time: MedianLeadTime
    journey_sensitivity: list[JourneySensitivity]
    false_high_rates: list[LookAlikeFalseHighRate]
    ppv_at_prevalence: ReweightedPpv
    insufficient_history: InsufficientHistoryCoverage
    evidence_link_completeness: EvidenceLinkCompletenessMetric


class EvaluationRunRead(ApiModel):
    """A polled evaluation run.

    `status` is "queued", "running", "complete" or "failed". `metrics` and
    `confusion_matrix` are None until the run is complete. `synthetic_label` and
    `clinical_note` label every result (synthetic data; mechanical behaviour, not
    clinical accuracy); `dataset_version` and `pack_version` trace it.
    """

    run_id: str
    status: str
    threshold: float
    synthetic_label: str
    clinical_note: str
    dataset_version: str
    pack_version: str
    created_at: str
    metrics: EvaluationMetrics | None = None
    confusion_matrix: ConfusionMatrix | None = None
