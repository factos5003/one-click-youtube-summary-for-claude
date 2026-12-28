"""Fetch a YouTube video's title and timestamped captions."""
import json
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from youtube_transcript_api import (
    AgeRestricted,
    InvalidVideoId,
    IpBlocked,
    NoTranscriptFound,
    PoTokenRequired,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    VideoUnplayable,
    YouTubeTranscriptApi,
)

BLOCK_SECONDS = 20  # merge short caption lines into blocks of about this length


class CaptionError(Exception):
    """A problem to show to the user, in plain words."""


def video_id(link):
    """Return the 11-character video id from a YouTube link or a bare id."""
    link = link.strip()
    if re.fullmatch(r"[\w-]{11}", link):
        return link
    try:
        url = urllib.parse.urlparse(link if "://" in link else "https://" + link)
        host = (url.hostname or "").lower()
    except ValueError:
        raise CaptionError("That does not look like a YouTube video link.") from None
    candidate = ""
    if host in ("youtu.be", "www.youtu.be"):
        candidate = url.path.strip("/").split("/")[0]
    elif host == "youtube.com" or host.endswith(".youtube.com"):
        candidate = urllib.parse.parse_qs(url.query).get("v", [""])[0]
        if not candidate:
            match = re.match(r"/(?:shorts|live|embed)/([^/]+)", url.path)
            candidate = match.group(1) if match else ""
    if re.fullmatch(r"[\w-]{11}", candidate):
        return candidate
    raise CaptionError("That does not look like a YouTube video link.")


def get_title(vid):
    """Return (title, channel). A missing title should not stop the summary."""
    watch = urllib.parse.quote(f"https://www.youtube.com/watch?v={vid}", safe="")
    try:
        with urllib.request.urlopen(
            f"https://www.youtube.com/oembed?format=json&url={watch}", timeout=10
        ) as response:
            data = json.load(response)
        return data["title"], data["author_name"]
    except Exception:
        return "(title unavailable)", "(unknown)"


def get_captions(vid):
    """Prefer English, then the video's first available caption track."""
    tracks = YouTubeTranscriptApi().list(vid)
    try:
        track = tracks.find_transcript(["en", "en-US", "en-GB"])
    except NoTranscriptFound:
        track = next(iter(tracks), None)
        if track is None:
            raise
    return track.fetch()


def explain(error):
    """Turn a caption library error into one plain sentence."""
    if isinstance(error, (NoTranscriptFound, TranscriptsDisabled)):
        return "This video has no captions."
    if isinstance(error, (RequestBlocked, IpBlocked, PoTokenRequired)):
        return "YouTube refused the caption request from this internet connection."
    if isinstance(error, AgeRestricted):
        return "This video is age-restricted, so its captions can't be read."
    if isinstance(error, (VideoUnavailable, VideoUnplayable, InvalidVideoId)):
        return "This video is unavailable. It may be private, deleted or mistyped."
    return f"The captions could not be fetched ({type(error).__name__})."


def stamp(seconds):
    hours, rest = divmod(int(seconds), 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02}:{secs:02}" if hours else f"{minutes:02}:{secs:02}"


def to_blocks(lines):
    """Merge caption lines into (start, text) blocks of about BLOCK_SECONDS."""
    blocks = []
    for line in lines:
        text = " ".join(line.text.split())
        if not text:
            continue
        if blocks and line.start - blocks[-1][0] < BLOCK_SECONDS:
            blocks[-1][1].append(text)
        else:
            blocks.append((line.start, [text]))
    return [(start, " ".join(texts)) for start, texts in blocks]


def fetch(link):
    """Return the title and timestamped captions as text, or raise CaptionError."""
    vid = video_id(link)
    with ThreadPoolExecutor() as pool:
        title_job = pool.submit(get_title, vid)
        caption_job = pool.submit(get_captions, vid)
        title, channel = title_job.result()
        try:
            captions = caption_job.result()
        except Exception as error:
            raise CaptionError(explain(error)) from error
    header = [
        f"Title: {title}",
        f"Channel: {channel}",
        f"Link: https://www.youtube.com/watch?v={vid}",
        f"Captions: {captions.language}",
        "",
    ]
    return "\n".join(header + [f"[{stamp(s)}] {text}" for s, text in to_blocks(captions)])
