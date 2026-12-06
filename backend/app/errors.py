"""The error codes the API's endpoints return.

One constant per error an endpoint can raise, each carrying the HTTP status and a short
message. A route declares these in its `responses` so the generated client and the tests
know every failure the endpoint can return before a handler exists.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ApiError:
    """An error an endpoint returns: an HTTP status and a short, fixed message."""

    status: int
    code: str
    message: str


# POST /api/auth/login (the same refusal for an unknown email and a wrong password)
ACCESS_REFUSED = ApiError(
    status=401,
    code="access_refused",
    message="Access refused.",
)

# GET /api/auth/me, POST /api/auth/password, POST /api/auth/logout
# (also any request whose session was signed out, idle past the inactivity period, or
# belongs to a deactivated account)
NOT_SIGNED_IN = ApiError(
    status=401,
    code="not_signed_in",
    message="Sign in first.",
)

# POST /api/auth/password
CURRENT_PASSWORD_INCORRECT = ApiError(
    status=403,
    code="current_password_incorrect",
    message="The current password is not correct.",
)
NEW_PASSWORD_NOT_ACCEPTED = ApiError(
    status=422,
    code="new_password_not_accepted",
    message="The new password is not acceptable.",
)

# Any route that returns patient data
PASSWORD_CHANGE_REQUIRED = ApiError(
    status=403,
    code="password_change_required",
    message="Set a new password before continuing.",
)

# Any route whose view the signed-in role does not allow (also by direct address)
ROLE_NOT_ALLOWED = ApiError(
    status=403,
    code="role_not_allowed",
    message="Your role does not allow this view.",
)

# POST /api/patients/{patient_id}/links
PATIENT_NOT_FOUND = ApiError(
    status=404,
    code="patient_not_found",
    message="No patient was found for this identifier.",
)

# GET /api/sources/{source_type}/{source_ref_id}
SOURCE_NOT_FOUND = ApiError(
    status=404,
    code="source_not_found",
    message="No source was found for this reference.",
)
SOURCE_TYPE_NOT_SUPPORTED = ApiError(
    status=422,
    code="source_type_not_supported",
    message="The source type must be record, claim or intake.",
)

# DELETE /api/links/{link_id}
LINK_NOT_FOUND = ApiError(
    status=404,
    code="link_not_found",
    message="No link was found for this identifier.",
)

# Opening a link that is revoked, expired or whose token is altered
LINK_NO_LONGER_VALID = ApiError(
    status=410,
    code="link_no_longer_valid",
    message="This link is no longer valid.",
)

# GET /api/demo/personas (a selected persona that is not one of the six heroes)
DEMO_PERSONA_UNKNOWN = ApiError(
    status=422,
    code="demo_persona_unknown",
    message="The persona must be one of synth-hero-01 to synth-hero-06.",
)

# POST /api/condition-pack/reload (the message names the offending field and line;
# the previously loaded pack stays in force)
CONDITION_PACK_INVALID = ApiError(
    status=422,
    code="condition_pack_invalid",
    message="The condition pack was rejected; the previous pack stays in force.",
)
CONDITION_PACK_FILE_NOT_FOUND = ApiError(
    status=404,
    code="condition_pack_file_not_found",
    message="The condition pack file was not found.",
)

# GET /api/condition-pack/active
NO_ACTIVE_CONDITION_PACK = ApiError(
    status=404,
    code="no_active_condition_pack",
    message="No condition pack is loaded.",
)

# POST /api/ingest/claims
CLAIMS_FILE_NOT_FOUND = ApiError(
    status=404,
    code="claims_file_not_found",
    message="No claims file was found for the supplied key.",
)
CLAIMS_NOT_PARSEABLE = ApiError(
    status=422,
    code="claims_not_parseable",
    message="The claims file is not a parseable synthetic claims file.",
)

# POST /api/ingest/model-scores
MODEL_SCORES_FILE_NOT_FOUND = ApiError(
    status=404,
    code="model_scores_file_not_found",
    message="No model scores file was found for the supplied key.",
)
MODEL_SCORES_NOT_PARSEABLE = ApiError(
    status=422,
    code="model_scores_not_parseable",
    message="The model scores file is not parseable or lacks a model name and version.",
)

# POST /api/ingest/bundles
BUNDLE_FILE_NOT_FOUND = ApiError(
    status=404,
    code="bundle_file_not_found",
    message="No bundle file was found for one of the supplied keys.",
)
BUNDLE_FILE_REQUIRED = ApiError(
    status=422,
    code="bundle_file_required",
    message="A bundle file is required: supply at least one key.",
)
BUNDLE_NOT_PARSEABLE = ApiError(
    status=422,
    code="bundle_not_parseable",
    message="The bundle file is not a parseable FHIR R4 bundle.",
)

# GET /api/worklist
WORKLIST_STATUS_INVALID = ApiError(
    status=422,
    code="worklist_status_invalid",
    message="Status must be High, Moderate, Insufficient history or Low.",
)

# POST /api/patients/{patient_id}/decisions
DECISION_REASON_REQUIRED = ApiError(
    status=422,
    code="decision_reason_required",
    message="A reason is required for disagree and need more info.",
)

# POST /api/portal/{token}/intake/answers
INTAKE_ANSWER_REQUIRED = ApiError(
    status=422,
    code="intake_answer_required",
    message="An answer is needed, or choose I'm not sure.",
)
INTAKE_QUESTION_UNKNOWN = ApiError(
    status=422,
    code="intake_question_unknown",
    message="This question is not part of the intake.",
)

# POST /api/patients/{patient_id}/outcomes (the message names the missing result)
OUTCOME_RESULT_MISSING = ApiError(
    status=422,
    code="outcome_result_missing",
    message="A result is missing: HLA-B27, CRP and SI-joint MRI results are all required.",
)

# GET /api/evaluation/runs/{run_id}
EVALUATION_RUN_NOT_FOUND = ApiError(
    status=404,
    code="evaluation_run_not_found",
    message="No evaluation run was found for this identifier.",
)

# POST /api/evaluation/runs
EVALUATION_THRESHOLD_INVALID = ApiError(
    status=422,
    code="evaluation_threshold_invalid",
    message="The threshold must be a number between 0 and 1.",
)

# POST /api/patients/{patient_id}/score
AS_OF_DATE_INVALID = ApiError(
    status=422,
    code="as_of_date_invalid",
    message="The scoring date must be a valid date.",
)
