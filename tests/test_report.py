"""This test was AI generated. Claude Opus 5.6"""

import unittest

from src import report
from src.vehicle import Vehicle
from tests.signals import measurement


class TestReport(unittest.TestCase):
    """Numbers become text with units."""

    def test_status(self) -> None:
        self.assertEqual(report.status(Vehicle(measurement())), "5 samples loaded")

    def test_summary(self) -> None:
        self.assertEqual(
            report.summary(Vehicle(measurement())),
            {
                "Duration": "2.0 s",
                "Sample rate": "2 Hz",
                "Max speed": "108 km/h",
                "Max acceleration": "1.00 g",
                "Max steering wheel angle": "45 deg",
                "GPS fix": "yes",
            },
        )

    def test_summary_without_gps(self) -> None:
        vehicle = Vehicle(measurement(lat=[0.0] * 5, lon=[0.0] * 5))
        self.assertEqual(report.summary(vehicle)["GPS fix"], "no")


if __name__ == "__main__":
    unittest.main()
