"""Coordinate-frame helpers for the Open Humanoid Interoperability Standard (OHIS).

OHIS-CF is right-handed with +X forward, +Y left and +Z up (metres, radians).
The glTF 2.0 / VRM 1.0 / SOMA character frame is right-handed with +X left,
+Y up and +Z forward.  This module converts the latter into OHIS-CF.
"""

from __future__ import annotations

import math
from typing import Iterable, Sequence

# Row-major rotation matrix mapping a Y-up source vector into OHIS-CF.
YUP_RH_TO_OHIS = (
    (0.0, 0.0, 1.0),
    (1.0, 0.0, 0.0),
    (0.0, 1.0, 0.0),
)

# Quaternion for the same frame change, in OHIS order [x, y, z, w].
Q_YUP_RH_TO_OHIS = (0.5, 0.5, 0.5, 0.5)


def quat_normalize(q: Sequence[float]) -> tuple[float, float, float, float]:
    if len(q) != 4:
        raise ValueError("a quaternion must have four components")
    try:
        values = tuple(float(v) for v in q)
    except OverflowError as exc:
        raise ValueError("quaternion components must be finite floats") from exc
    if not all(math.isfinite(v) for v in values):
        raise ValueError("quaternion components must be finite")
    # Scale first so even a very large or subnormal input has a usable norm.
    scale = max(abs(v) for v in values)
    if scale == 0.0:
        raise ValueError("zero quaternion")
    x, y, z, w = (v / scale for v in values)
    n = math.hypot(x, y, z, w)
    return (x / n, y / n, z / n, w / n)


def quat_conj(q: Sequence[float]) -> tuple[float, float, float, float]:
    x, y, z, w = q
    return (-x, -y, -z, w)


def quat_mul(a: Sequence[float], b: Sequence[float]) -> tuple[float, float, float, float]:
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    )


def quat_to_matrix(q: Sequence[float]) -> tuple[tuple[float, float, float], ...]:
    x, y, z, w = quat_normalize(q)
    return (
        (1.0 - 2.0 * (y * y + z * z), 2.0 * (x * y - w * z), 2.0 * (x * z + w * y)),
        (2.0 * (x * y + w * z), 1.0 - 2.0 * (x * x + z * z), 2.0 * (y * z - w * x)),
        (2.0 * (x * z - w * y), 2.0 * (y * z + w * x), 1.0 - 2.0 * (x * x + y * y)),
    )


def quat_rotate(q: Sequence[float], v: Sequence[float]) -> tuple[float, float, float]:
    """Rotate a 3-vector by a unit quaternion."""
    r = quat_to_matrix(q)
    x, y, z = v
    return (
        r[0][0] * x + r[0][1] * y + r[0][2] * z,
        r[1][0] * x + r[1][1] * y + r[1][2] * z,
        r[2][0] * x + r[2][1] * y + r[2][2] * z,
    )


def position_yup_to_ohis(position: Sequence[float]) -> tuple[float, float, float]:
    """Convert (x=left, y=up, z=forward) metres to OHIS (x=forward, y=left, z=up)."""
    if len(position) != 3:
        raise ValueError("a position must have three components")
    x, y, z = (float(v) for v in position)
    return (z, x, y)


def rotation_yup_to_ohis(q: Sequence[float]) -> tuple[float, float, float, float]:
    """Convert an absolute or relative orientation from Y-up RH to OHIS-CF.

    Use this for an orientation that is already expressed relative to the
    OHIS T-pose (or for a delta that has no T-pose reference to remove).
    """
    q = quat_normalize(q)
    return quat_normalize(
        quat_mul(quat_mul(Q_YUP_RH_TO_OHIS, q), quat_conj(Q_YUP_RH_TO_OHIS))
    )


def orientation_delta_yup_to_ohis(
    q_current_global: Sequence[float],
    q_tpose_global: Sequence[float],
) -> tuple[float, float, float, float]:
    """Convert a global source orientation into an OHIS T-pose-relative rotation.

    ``q_current_global`` and ``q_tpose_global`` are both expressed in the
    right-handed Y-up source frame.  The returned quaternion is a global
    orientation delta in OHIS-CF, with identity at the T-pose.
    """
    q_current = quat_normalize(q_current_global)
    q_ref = quat_normalize(q_tpose_global)
    q_delta = quat_mul(q_current, quat_conj(q_ref))
    return rotation_yup_to_ohis(q_delta)


def validate_unit_quaternion(q: Iterable[float], tolerance: float = 1e-6) -> bool:
    try:
        values = tuple(float(v) for v in q)
    except (TypeError, ValueError, OverflowError):
        return False
    if len(values) != 4:
        return False
    norm = math.hypot(*values)
    return math.isfinite(norm) and 1.0 - tolerance <= norm <= 1.0 + tolerance
