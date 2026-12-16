"""OHIS — Open Humanoid Interoperability Standard reference tooling."""

__version__ = "0.1.0"

from .frames import (  # noqa: F401
    Q_YUP_RH_TO_OHIS,
    YUP_RH_TO_OHIS,
    orientation_delta_yup_to_ohis,
    position_yup_to_ohis,
    quat_mul,
    quat_normalize,
    quat_to_matrix,
    rotation_yup_to_ohis,
)
from .validate import (  # noqa: F401
    ALL_SLOTS,
    CORE_SLOTS,
    OPTIONAL_SLOTS,
    ValidationResult,
    validate_motion,
    validate_motion_file,
    validate_profile,
    validate_profile_file,
    validate_report,
    validate_report_file,
)
