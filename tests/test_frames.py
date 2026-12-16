import math
import unittest

from ohis.frames import (
    Q_YUP_RH_TO_OHIS,
    YUP_RH_TO_OHIS,
    orientation_delta_yup_to_ohis,
    position_yup_to_ohis,
    quat_conj,
    quat_mul,
    quat_normalize,
    quat_rotate,
    quat_to_matrix,
    rotation_yup_to_ohis,
)


def _assert_vec_close(test, actual, expected, places=7):
    test.assertEqual(len(actual), len(expected))
    for a, b in zip(actual, expected):
        test.assertAlmostEqual(a, b, places=places)


class FrameTests(unittest.TestCase):
    def test_frame_quaternion_matches_matrix(self):
        matrix = quat_to_matrix(Q_YUP_RH_TO_OHIS)
        for row, expected in zip(matrix, YUP_RH_TO_OHIS):
            _assert_vec_close(self, row, expected)

    def test_position_conversion(self):
        # Source +X (left) -> OHIS +Y (left); source +Y (up) -> OHIS +Z;
        # source +Z (forward) -> OHIS +X.
        _assert_vec_close(self, position_yup_to_ohis([1, 0, 0]), [0, 1, 0])
        _assert_vec_close(self, position_yup_to_ohis([0, 1, 0]), [0, 0, 1])
        _assert_vec_close(self, position_yup_to_ohis([0, 0, 1]), [1, 0, 0])

    def test_orientation_conversion_yaw(self):
        # 90 degrees about source up (+Y) becomes 90 degrees about OHIS up (+Z).
        half = math.sqrt(0.5)
        q_source = quat_normalize([0.0, half, 0.0, half])
        q_ohis = rotation_yup_to_ohis(q_source)
        result = quat_rotate(q_ohis, [1.0, 0.0, 0.0])
        _assert_vec_close(self, result, [0.0, 1.0, 0.0], places=6)

    def test_orientation_delta_identity_when_tpose(self):
        q_ref = quat_normalize([0.0, 0.0, 0.0, 1.0])
        q = orientation_delta_yup_to_ohis(q_ref, q_ref)
        _assert_vec_close(self, q, [0.0, 0.0, 0.0, 1.0])

    def test_orientation_delta_round_trip_conjugation(self):
        q = quat_normalize([0.1, 0.2, 0.3, 0.9])
        qm = Q_YUP_RH_TO_OHIS
        _assert_vec_close(
            self,
            rotation_yup_to_ohis(q),
            quat_normalize(quat_mul(quat_mul(qm, q), quat_conj(qm))),
        )


if __name__ == "__main__":
    unittest.main()
