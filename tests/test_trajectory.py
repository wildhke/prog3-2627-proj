"""This test was AI generated. Claude Opus 5.6"""

import unittest

import folium
import pandas as pd

from src.exceptions import NoGpsDataError
from src.trajectory import build_trajectory_map
from tests.signals import measurement


def polyline_points(trajectory_map: folium.Map) -> list:
    """Points of the track line. folium has no public access to the elements of a map."""
    children = trajectory_map._children.values()  # pylint: disable=protected-access
    lines = [child for child in children if isinstance(child, folium.PolyLine)]
    return lines[0].locations


class TestTrajectoryMap(unittest.TestCase):
    """Track line, thinning out and the live marker."""

    def setUp(self) -> None:
        self.track = measurement().gps_track

    def test_empty_track_raises(self) -> None:
        with self.assertRaises(NoGpsDataError):
            build_trajectory_map(pd.DataFrame({"latitude": [], "longitude": []}))

    def test_line_starts_and_ends_at_the_track(self) -> None:
        points = polyline_points(build_trajectory_map(self.track))
        self.assertEqual(points[0], [47.50, 10.20])
        self.assertEqual(points[-1], [47.53, 10.23])

    def test_long_track_is_thinned_out(self) -> None:
        track = pd.DataFrame({"latitude": [47.0 + i * 1e-5 for i in range(10_000)], "longitude": [10.0] * 10_000})
        points = polyline_points(build_trajectory_map(track, max_points=100))
        self.assertLessEqual(len(points), 101)  # 100 points + the real end point
        self.assertEqual(points[-1], [track["latitude"].iloc[-1], 10.0])

    def test_live_marker_listens_on_the_channel(self) -> None:
        html = build_trajectory_map(self.track, live_channel="replay-1").get_root().render()
        self.assertIn('BroadcastChannel("replay-1")', html)

    def test_no_live_marker_without_channel(self) -> None:
        html = build_trajectory_map(self.track).get_root().render()
        self.assertNotIn("BroadcastChannel", html)


if __name__ == "__main__":
    unittest.main()
