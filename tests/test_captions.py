"""Offline tests. Run from the project folder: uv run python -m unittest discover tests"""
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

import captions  # noqa: E402
from youtube_transcript_api import RequestBlocked, TranscriptsDisabled  # noqa: E402

VID = "abcdefghi_1"


def line(start, text):
    return SimpleNamespace(start=start, text=text)


class VideoId(unittest.TestCase):
    def test_accepts_youtube_links(self):
        for link in (
            VID,
            f"  https://www.youtube.com/watch?v={VID}  ",
            f"https://m.youtube.com/watch?t=5&v={VID}",
            f"youtube.com/shorts/{VID}",
            f"https://www.youtube.com/live/{VID}?feature=share",
            f"https://youtu.be/{VID}?si=x",
        ):
            with self.subTest(link=link):
                self.assertEqual(captions.video_id(link), VID)

    def test_rejects_everything_else(self):
        for link in (
            "",
            "hello",
            "https://[bad",
            f"https://example.com/watch?v={VID}",
            f"https://notyoutube.com/watch?v={VID}",
            "https://www.youtube.com/@channel",
        ):
            with self.subTest(link=link), self.assertRaises(captions.CaptionError):
                captions.video_id(link)


class Output(unittest.TestCase):
    def test_stamp(self):
        self.assertEqual(captions.stamp(65.9), "01:05")
        self.assertEqual(captions.stamp(3725), "1:02:05")

    def test_blocks_merge_short_lines_and_skip_blanks(self):
        lines = [line(0, "one\ntwo"), line(5, "  "), line(19, "three"), line(20, "four")]
        self.assertEqual(captions.to_blocks(lines), [(0, "one two three"), (20, "four")])


class Fetch(unittest.TestCase):
    def failure(self, error):
        with mock.patch.object(captions, "get_title", return_value=("T", "C")), \
             mock.patch.object(captions, "get_captions", side_effect=error), \
             self.assertRaises(captions.CaptionError) as caught:
            captions.fetch(VID)
        return str(caught.exception)

    def test_errors_are_plain(self):
        self.assertIn("no captions", self.failure(TranscriptsDisabled(VID)))
        self.assertIn("refused", self.failure(RequestBlocked(VID)))
        self.assertIn("(OSError)", self.failure(OSError("private detail")))
        self.assertNotIn("private detail", self.failure(OSError("private detail")))


if __name__ == "__main__":
    unittest.main()
