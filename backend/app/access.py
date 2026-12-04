"""Who may open a patient's case: the clinician and the signed-in application user.

The demo viewer is not listed, so it stays refused on these views (it has the replay only).
"""

from app.auth import CLINICIAN_ROLE, USER_ROLE, require_roles

case_user = require_roles(CLINICIAN_ROLE, USER_ROLE)
