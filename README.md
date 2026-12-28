# One-click YouTube link to captions and summary for Claude

Paste a YouTube link into the Claude desktop app and get a summary with clickable timestamps, usually in seconds.

### [⬇ Download the install file](https://github.com/factos5003/one-click-youtube-summary-for-claude/releases/latest/download/claude-youtube-captions.mcpb)

You only need this one file. Then follow the [install steps](#install). The other files on this page are the source code, which you can ignore unless you want to read or change it.

This is a **Claude desktop extension**: a small add-on that you install in the Claude desktop app. It reads the video's captions through your own internet connection and hands them to Claude, which writes the summary. It needs no API key.

> **Unofficial.** This project is not affiliated with YouTube, Google or Anthropic. See [Limits and caution](#limits-and-caution) before you use it.

## With and without the extension

The same link, pasted into Claude both ways.

**With the extension**, Claude reads what was said, so you get specifics and timestamps:

<img src="docs/with-connector.png" width="546" alt="Claude's summary with the extension: an overview, detailed key highlights with timestamps, and key takeaways">

**Without the extension**, Claude couldn't get a transcript here, so it worked from the video's description and chapter list:

<img src="docs/without-connector.png" width="542" alt="Claude's reply without the extension: a short list of topics, with a note that it couldn't get a transcript">

The second screenshot is cropped to leave out Claude's follow-up questions. This video has a detailed description and chapters, so a video without them may give Claude less to work with.

## Install

You need the [Claude desktop app](https://claude.com/download) on one of these:

- **Windows:** developed and tested on Windows 11.
- **Mac with Apple silicon (M1 or later):** should work, but has not been tried yet. Intel Macs are not supported.

You don't need to install Python. Claude downloads its own copy for this kind of extension.

1. [Download `claude-youtube-captions.mcpb`](https://github.com/factos5003/one-click-youtube-summary-for-claude/releases/latest/download/claude-youtube-captions.mcpb).
2. In Claude, go to **Settings > Desktop app > Extensions > Advanced settings > Install Extension** and choose the file from your Downloads folder.
3. Select **Install**, then **Install** again on the pop-up. Claude shows a security warning first; see [Is it safe?](#is-it-safe)
4. Start a new normal chat and paste a YouTube link.

In older versions of Claude, Extensions is directly under Settings. Double-clicking the file may also work, but on some Windows PCs it doesn't open Claude.

The first start can take a minute while Python and a few packages download.

### Updating

The extension doesn't update by itself. To get a new version, download the install file again and follow the same steps. Claude shows **Update** instead of **Install**, and the new version replaces the old one. Version 1.0.0 was called YouTube Captions.

## Use

**Before you paste a link, check that YouTube Link to Summary is switched on.** In the chat box, open the **+** menu, then **Connectors**. The switch should be blue, like this. If it's grey, click it to turn it on:

<img src="docs/switch-on.png" width="362" alt="YouTube Link to Summary in the Connectors menu with its switch on">

Then paste a link into a normal chat:

```
https://www.youtube.com/watch?v=VIDEO_ID
```

If Claude asks to use **Get YouTube captions**, allow it.

You can also ask for something specific, with the link or afterwards:

- "What does this video say about pricing, and when?"
- "Give me the exact quote where they explain the main idea."
- "Translate the main points into Spanish."
- "Turn this into revision notes."

It works with normal videos, Shorts and past live streams that have captions, including automatic ones.

## Limits and caution

- **Captions only.** Claude reads the words, not the picture. For a video without captions, paste a transcript instead.
- **Desktop only.** The extension runs on your computer, so it does not work in the Claude phone app or website.
- **YouTube may refuse requests**, especially from cloud servers, some VPNs, or after many videos in a short time. If so, wait and try later.
- **It may stop working.** It uses [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api), which relies on an undocumented part of YouTube.
- **YouTube's terms.** [YouTube's Terms of Service](https://www.youtube.com/t/terms) restrict automated access. Read them and decide whether your use is allowed.
- **Check important facts.** Automatic captions contain mistakes, and summaries can too.

## Is it safe?

When you install it, Claude warns that the extension gets "access to everything on your computer". That warning is accurate: the extension runs as a normal program with your user account's access, and Anthropic has not reviewed it. Here is what to weigh up:

- **What its own code does:** it takes a YouTube link, asks YouTube for the title and captions, and passes them to Claude. It does not open your personal files. You can read all of it in [`src`](src); it is two short files.
- **What gets downloaded:** on first start, Claude downloads Python and the packages this extension needs.
- **Other people's code:** it relies on open-source packages, mainly [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) and the [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk). Their exact versions are fixed in [`uv.lock`](uv.lock). On 28 December 2026, none of the 37 listed packages had a known vulnerability in the [OSV database](https://osv.dev).
- **What was read:** Claude, the AI that helped build this, read the code of youtube-transcript-api 1.2.6 (apart from its tests). It contacts only YouTube unless a proxy is set up, which this extension doesn't do, and it doesn't open your files. It does present itself to YouTube as the YouTube Android app, and accepts YouTube's cookie notice automatically if one appears. The other packages, about 400,000 lines plus compiled files, were not read. This was not a professional security audit.

No software is risk-free. Only install the file from this repository's [Releases page](../../releases), not a copy someone sends you. You can remove it at any time under **Settings > Desktop app > Extensions**.

## Privacy

The extension contacts YouTube to get the title and captions. The captions then go into your Claude chat, like anything you paste there. The extension has no analytics and saves no history.

## Change the summary style

Edit `SUMMARY_FORMAT` in [`src/server.py`](src/server.py), then build the package again as shown below.

## Troubleshooting

- **Claude doesn't use the extension:** check that it is switched on in the chat box's **+** menu under **Connectors**, and under **Settings > Desktop app > Extensions**. Then start a new chat.
- **Auto mode blocks the caption lookup:** reply in the chat that Claude may use YouTube Link to Summary for this video.
- **The extension fails to start:** check that your network allows downloads from GitHub and PyPI, which the first start needs. Then quit Claude completely and reopen it.
- **"YouTube refused the caption request":** turn off any VPN, or try again later.

## For developers

You need [uv](https://docs.astral.sh/uv/) and, to build the package, [Node.js](https://nodejs.org/).

```
uv run python -m unittest discover tests
uv run python tests/smoke_test.py "https://www.youtube.com/watch?v=VIDEO_ID"
npx @anthropic-ai/mcpb pack . claude-youtube-captions.mcpb
```

The first command runs offline. The second contacts YouTube.

## Licence

[MIT](LICENSE)
