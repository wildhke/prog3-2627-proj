"""This test was AI generated. Claude Opus 5.6"""

import logging
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.vehicle import Vehicle
from tests.signals import measurement, raw_signals, write_csv

APP = str(Path(__file__).parents[1] / "main.py")
TIMEOUT = 30  # s, building the map takes a moment


def quiet_streamlit() -> None:
    """AppTest warns "missing ScriptRunContext" when it starts: harmless, but it clutters the output.
    Every app run resets the log levels, so this is called before every test."""
    for name in ("streamlit.runtime.scriptrunner_utils.script_run_context", "streamlit.runtime.caching.cache_data_api"):
        logging.getLogger(name).setLevel(logging.ERROR)


quiet_streamlit()  # importing main.py warns as well

import main  # pylint: disable=wrong-import-position  # after quiet_streamlit()


class TestReplayChannel(unittest.TestCase):
    """The browser channel name of the replay."""

    def test_one_channel_per_vehicle(self) -> None:
        first, second = Vehicle(measurement()), Vehicle(measurement())
        self.assertEqual(main.replay_channel(first), main.replay_channel(first))
        self.assertNotEqual(main.replay_channel(first), main.replay_channel(second))


class TestApp(unittest.TestCase):
    """The whole app, driven like a user: select, click, check."""

    def setUp(self) -> None:
        quiet_streamlit()
        directory = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)

        data_directory = patch("src.helper.DATA_DIRECTORY", self.folder)
        data_directory.start()
        self.addCleanup(data_directory.stop)

    def load(self, file_name: str) -> AppTest:
        """Starts the app, selects .csv and the file, clicks Load data."""
        app = AppTest.from_file(APP, default_timeout=TIMEOUT).run()
        app.sidebar.selectbox[0].select(".csv").run()
        app.sidebar.selectbox[1].select(self.folder / file_name).run()
        app.sidebar.button[0].click().run()
        return app

    def test_start_page(self) -> None:
        app = AppTest.from_file(APP, default_timeout=TIMEOUT).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.header[0].value, "Vehicle data visualizer")
        self.assertTrue(app.sidebar.button[0].disabled)  # no file selected yet

    def test_file_list_shows_files_of_the_selected_format(self) -> None:
        write_csv(self.folder / "drive.csv")
        (self.folder / "other.mat").touch()
        app = AppTest.from_file(APP, default_timeout=TIMEOUT).run()
        app.sidebar.selectbox[0].select(".csv").run()
        self.assertEqual(app.sidebar.selectbox[1].options, ["drive.csv"])

    def test_load_a_file(self) -> None:
        write_csv(self.folder / "drive.csv")
        app = self.load("drive.csv")

        self.assertFalse(app.exception)
        self.assertEqual(
            [subheader.value for subheader in app.subheader],
            ["Trajectory", "Signals over time", "Driving dynamics", "Naive replay"],
        )
        self.assertIn("5 samples loaded", app.sidebar.markdown[0].value)
        summary = app.sidebar.dataframe[0].value
        self.assertEqual(summary.set_index("Figure").loc["Max speed", "Value"], "108 km/h")

    def test_file_without_gps(self) -> None:
        write_csv(self.folder / "no_gps.csv", raw_signals(lat=[0.0] * 5, lon=[0.0] * 5))
        app = self.load("no_gps.csv")

        self.assertFalse(app.exception)
        self.assertIn("This measurement has no GPS positions.", [info.value for info in app.info])

    def test_broken_file_shows_an_error(self) -> None:
        signals = raw_signals()
        del signals["v_x"]
        write_csv(self.folder / "broken.csv", signals)
        app = self.load("broken.csv")

        self.assertFalse(app.exception)
        self.assertEqual(
            app.sidebar.error[0].value, "Could not load broken.csv: The signal 'v_x' is missing in the file"
        )

    def test_no_signal_selected(self) -> None:
        write_csv(self.folder / "drive.csv")
        app = self.load("drive.csv")
        app.multiselect[0].set_value([]).run()

        self.assertIn("Choose at least one signal.", [info.value for info in app.info])

    def test_naive_replay_plays_every_frame(self) -> None:
        write_csv(self.folder / "drive.csv")
        app = self.load("drive.csv")
        app.select_slider[0].set_value(10).run()  # 10 frames per second: 5 frames take 0.5 s
        app.button[0].click().run()  # Play

        self.assertFalse(app.exception)
        status = [markdown.value for markdown in app.markdown if "frame" in markdown.value]
        self.assertTrue(status[0].startswith("t = **2.0 s** · v = **72 km/h** · frame 4"))  # the last of 5 frames


if __name__ == "__main__":
    unittest.main()
