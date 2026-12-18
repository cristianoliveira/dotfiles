import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

spec = importlib.util.spec_from_file_location(
    "numeric_marks", Path(__file__).resolve().parents[1] / "numeric-marks.py"
)
marks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(marks)


def window(window_id, title="Project [1]", app="com.example.Editor"):
    return {"window-id": window_id, "app-bundle-id": app, "window-title": title}


class NumericMarksTest(unittest.TestCase):
    def test_original_window_wins_even_if_title_changed(self):
        self.assertEqual(
            marks.select_window(window(10), [window(20), window(10, "Renamed")]), 10
        )

    def test_reopened_window_matches_literal_title_and_bundle_id(self):
        self.assertEqual(
            marks.select_window(
                window(10),
                [window(10, app="com.example.Other"), window(20, "Project 1"), window(30)],
            ),
            30,
        )

    def test_only_window_of_app_matches_after_title_change(self):
        self.assertEqual(marks.select_window(window(10), [window(20, "Renamed")]), 20)

    def test_does_not_guess_when_multiple_windows_have_same_title(self):
        self.assertIsNone(marks.select_window(window(10), [window(20), window(30)]))

    def test_does_not_guess_when_multiple_windows_have_different_titles(self):
        self.assertIsNone(
            marks.select_window(window(10), [window(20, "One"), window(30, "Two")])
        )

    def test_does_not_use_another_app_with_the_same_title(self):
        self.assertIsNone(
            marks.select_window(window(10), [window(20, app="com.example.Other")])
        )

    def test_missing_bundle_id_does_not_match_a_replacement(self):
        self.assertIsNone(marks.select_window(window(10, app=""), [window(20, app="")]))

    def test_remarking_a_slot_uses_the_new_app_after_relaunch(self):
        reopened = window(40, app="com.example.Other")
        with tempfile.TemporaryDirectory() as directory:
            cli = Mock(side_effect=["", "", json.dumps([reopened]), ""])
            state = Path(directory)
            marks.mark(cli, state, "3", window(10))
            marks.mark(cli, state, "3", window(20, app="com.example.Other"))
            marks.show(cli, state, "3")

        cli.assert_called_with("aerospace-scratchpad", "show", ".", "-F", "window-id=^40$")

    def test_failed_mark_does_not_replace_saved_target(self):
        with tempfile.TemporaryDirectory() as directory:
            cli = Mock(side_effect=["", subprocess.CalledProcessError(1, "aerospace-marks")])
            state = Path(directory)
            marks.mark(cli, state, "3", window(10))
            with self.assertRaises(subprocess.CalledProcessError):
                marks.mark(cli, state, "3", window(20))
            self.assertEqual(marks.load(state, "3"), window(10))

    def test_live_legacy_mark_still_works_without_saved_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            cli = Mock(side_effect=["10\n", ""])
            marks.show(cli, Path(directory), "3")

        cli.assert_called_with("aerospace-scratchpad", "show", ".", "-F", "window-id=^10$")

    def test_ambiguous_recall_does_not_move_or_open_any_window(self):
        with tempfile.TemporaryDirectory() as directory:
            cli = Mock(return_value="")
            state = Path(directory)
            marks.mark(cli, state, "3", window(10))
            cli.reset_mock()
            cli.return_value = json.dumps([window(20), window(30)])
            with self.assertRaises(LookupError):
                marks.show(cli, state, "3")

        cli.assert_called_once_with(
            "aerospace", "list-windows", "--all", "--json", "--format", marks.WINDOW_FORMAT
        )
