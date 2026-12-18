---
title: Understand Images, Video, and Audio
description: Extract text, compare images, summarize video, and transcribe audio with AnyCap actions.
---

Understanding actions select a strong default model automatically. Specify `--model` only when you need a particular model.

## Read images

Analyze up to 10 local files and URLs in one request:

```bash
anycap actions image-read \
  --file ./before.png \
  --file ./after.png \
  --instruction "List every visible change" \
  | jq -r '.content'
```

For fine print, crop the relevant area before sending it. Large still images can be resized to fit within 1280 × 720 pixels (720 × 1280 for portrait). When mixing URLs and files, the CLI groups URLs before local files.

## Read video

To review a screen recording with [Codex](https://anycap.ai/for/codex) or [Cursor](https://anycap.ai/for/cursor), run `anycap actions video-read --help` in the agent terminal first. With [MCP](/getting-started/mcp/#authorize-local-files), confirm the recording is inside an allowed folder.

The next command uploads the file for analysis and uses credits. Set `recording` to a local file you have permission to share.

```bash
recording="demo.mp4"
anycap actions video-read \
  --file "$recording" \
  --instruction "List each screen change with an approximate timestamp and the visible heading" \
  | jq -r '.content'
```

Direct video URLs and public YouTube URLs are also supported. Exactly one `--url` or `--file` is required. Local video files must be no larger than 100 MB.

Treat generated timestamps as estimates. Check the original frames before using a timestamp for a cut. Try this with the [sample recording and its analysis](https://anycap.ai/capabilities/video-analysis). For Instagram or X permalinks, see [how to locate a direct video URL](/capabilities/social/#analyze-a-video-from-a-post).

## Read audio

```bash
anycap actions audio-read \
  --file ./meeting.mp3 \
  --instruction "Transcribe the decisions and action items" \
  | jq -r '.content'
```

Use exactly one local file (up to 100 MB), direct audio URL, or supported YouTube URL.

## Response shape

```json
{"status":"success","content":"...model response...","request_id":"req_abc123"}
```

Read `.content` for the answer. Use the [JSON field guide](/reference/output/#find-the-field-you-need) to distinguish a transcript from the path returned by an audio generation command.

## Local-file rule

Pass local files directly with `--file`. Do not upload them to Drive first. The action handles its own upload. Look for `content`, `credit_cost` when reported, and the diagnostic IDs.
