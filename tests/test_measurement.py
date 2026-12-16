"""This test was AI generated. Claude Opus 5.6"""

import unittest

import pandas as pd

from src.exceptions import InvalidMeasurementError
from src.measurement import Measurement
from tests.signals import measurement


class TestMeasurement(unittest.TestCase):
    """Key figures, validation and conversions of one measurement."""

    def test_key_figures(self) -> None:
        data = measurement()
        self.assertEqual(data.n_samples, 5)
        self.assertEqual(data.duration, 2.0)
        self.assertEqual(data.sample_rate, 2.0)

    def test_repr_is_short(self) -> None:
        self.assertEqual(repr(measurement()), "Measurement(5 samples, 2.0 s)")

    def test_signals_of_different_length_are_rejected(self) -> None:
        series = pd.Series([0.0, 1.0, 2.0])
        with self.assertRaises(InvalidMeasurementError):
            Measurement(series, series, series, series, series, series, series, pd.Series([0.0, 1.0]))

    def test_gps_fix(self) -> None:
        self.assertTrue(measurement().has_gps_fix)
        self.assertFalse(measurement(lat=[0.0] * 5, lon=[0.0] * 5).has_gps_fix)

    def test_gps_track_contains_only_samples_with_fix(self) -> None:
        track = measurement().gps_track
        self.assertEqual(list(track.columns), ["latitude", "longitude"])
        self.assertEqual(len(track), 4)  # the first sample has no fix
        self.assertEqual(track["latitude"].iloc[0], 47.50)

    def test_to_dataframe_has_one_column_per_signal(self) -> None:
        table = measurement().to_dataframe()
        self.assertEqual(table.shape, (5, 8))
        self.assertIn("steering_wheel_angle", table.columns)


if __name__ == "__main__":
    unittest.main()
