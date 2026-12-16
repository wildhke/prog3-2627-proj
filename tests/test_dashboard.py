"""This test was AI generated. Claude Opus 5.6"""

import json
import unittest
from unittest.mock import patch

from src.dashboard import dashboard, replay_data
from src.vehicle import Vehicle
from tests.signals import measurement


class TestReplayData(unittest.TestCase):
    """Signals are reduced to the replay rate and prepared for JSON."""

    def setUp(self) -> None:
        self.vehicle = Vehicle(measurement())  # 2 Hz

    def test_every_sample_at_the_same_rate(self) -> None:
        data = replay_data(self.vehicle, rate=2)
        self.assertEqual(data["time"], [0.0, 0.5, 1.0, 1.5, 2.0])
        self.assertEqual(data["speed"], [0.0, 36.0, 72.0, 108.0, 72.0])
        self.assertEqual(data["accel"], [0.0, 1.0, 1.0, 1.0, 0.0])

    def test_lower_rate_skips_samples(self) -> None:
        self.assertEqual(replay_data(self.vehicle, rate=1)["time"], [0.0, 1.0, 2.0])

    def test_no_gps_fix_becomes_none(self) -> None:
        data = replay_data(self.vehicle, rate=2)
        self.assertEqual(data["latitude"], [None, 47.5, 47.51, 47.52, 47.53])

    def test_scale_limits_are_rounded_up(self) -> None:
        data = replay_data(self.vehicle)
        self.assertEqual(data["max_speed"], 120)  # 108 km/h -> next multiple of 20
        self.assertEqual(data["max_accel"], 1.0)

    def test_result_can_be_sent_as_json(self) -> None:
        self.assertIn("null", json.dumps(replay_data(self.vehicle)))


class TestDashboard(unittest.TestCase):
    """The HTML template is filled, Streamlit is replaced by a mock."""

    @patch("src.dashboard.st")
    def test_template_is_filled(self, streamlit) -> None:
        dashboard(Vehicle(measurement()), channel="replay-1", height=300)

        html = streamlit.iframe.call_args.args[0]
        self.assertNotIn("__REPLAY_DATA__", html)
        self.assertNotIn("__CHANNEL__", html)
        self.assertIn('"replay-1"', html)
        self.assertEqual(streamlit.iframe.call_args.kwargs["height"], 300)


if __name__ == "__main__":
    unittest.main()
