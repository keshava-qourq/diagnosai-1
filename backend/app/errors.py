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


# POST /api/ingest/bundles
BUNDLE_FILE_NOT_FOUND = ApiError(
    status=404,
    code="bundle_file_not_found",
    message="No bundle file was found for one of the supplied keys.",
)
BUNDLE_NOT_PARSEABLE = ApiError(
    status=422,
    code="bundle_not_parseable",
    message="The bundle file is not a parseable FHIR R4 bundle.",
)
