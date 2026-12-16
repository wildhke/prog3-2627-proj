"""This test was AI generated. Claude Opus 5.6"""

import tempfile
import unittest
from pathlib import Path

from src.exceptions import InvalidMeasurementError
from src.vehicle import GRAVITY, Sample, Vehicle
from tests.signals import measurement, write_csv


class TestVehicle(unittest.TestCase):
    """Units, key figures and the sample generator."""

    def setUp(self) -> None:
        self.vehicle = Vehicle(measurement())

    def test_needs_at_least_two_samples(self) -> None:
        with self.assertRaises(InvalidMeasurementError):
            Vehicle(
                measurement(
                    **{name: [1.0] for name in ("time", "v_x", "a_x", "a_y", "swa", "swa_sign")},
                    curv=[0.0],
                    lat=[0.0],
                    lon=[0.0],
                )
            )

    def test_time_starts_at_zero(self) -> None:
        self.assertEqual(self.vehicle.time.tolist(), [0.0, 0.5, 1.0, 1.5, 2.0])

    def test_acceleration_in_g(self) -> None:
        self.assertEqual(self.vehicle.accel_x_g.tolist(), [0.0, 1.0, 0.0, -1.0, 0.0])
        self.assertEqual(self.vehicle.accel_combined_g.tolist(), [0.0, 1.0, 1.0, 1.0, 0.0])
        self.assertEqual(self.vehicle.max_accel_g, 1.0)

    def test_steering_angle_uses_the_steering_ratio(self) -> None:
        self.assertEqual(self.vehicle.steering_angle.iloc[2], -45.0 / Vehicle.steering_ratio)
        self.assertEqual(self.vehicle.max_steering_wheel_angle, 45.0)

    def test_key_figures(self) -> None:
        self.assertEqual(self.vehicle.n_samples, 5)
        self.assertEqual(self.vehicle.duration, 2.0)
        self.assertEqual(self.vehicle.sample_rate, 2.0)
        self.assertEqual(self.vehicle.max_speed, 108.0)

    def test_samples(self) -> None:
        samples = list(self.vehicle.samples(step=2, start=1))
        self.assertEqual([sample.time for sample in samples], [0.5, 1.5])
        self.assertEqual(samples[0], Sample(0.5, 36.0, 1.0, 0.0, 30.0, 47.50, 10.20))
        self.assertEqual(samples[0].accel_x, 9.81 / GRAVITY)

    def test_iteration_yields_every_sample(self) -> None:
        self.assertEqual(len(list(self.vehicle)), 5)

    def test_from_file(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            vehicle = Vehicle.from_file(write_csv(Path(folder) / "drive.csv"))
        self.assertEqual(vehicle.n_samples, 5)


if __name__ == "__main__":
    unittest.main()
