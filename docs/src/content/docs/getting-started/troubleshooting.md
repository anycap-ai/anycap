---
title: Troubleshooting
description: Resolve AnyCap installation, authentication, local-file, model-schema, rate-limit, and output issues.
---

## `anycap` is not found

```bash
ls -la ~/.local/bin/anycap
export PATH="$HOME/.local/bin:$PATH"
command -v anycap
```

Reload your shell profile after confirming the binary exists.

## Authentication fails

```bash
anycap status
anycap login --headless
```

In CI, confirm `ANYCAP_API_KEY` exists in the process environment without printing it. Remember that an environment value takes precedence over persistent credentials.

## A model rejects a parameter

Inspect the model, operation, and mode together. For example, an image edit can accept a mask while an upscale rejects it.

```bash
anycap image models nano-banana-3 schema --operation edit --mode image-to-image
```

Pass only fields and enum values advertised by the current schema. If you see `MODEL_RETIRED`, [check the suggested replacement](/reference/models/#retired-models) and choose it explicitly.

## A video is pending or the download failed

Look for a `task_id` in the response or the `task_submitted` event on stderr. [Resume that task](/capabilities/video/#resume-a-video-task). A task in `publishing` has already generated the video. Avoid a second generation charge.

## A request hits a limit

For a rate limit, follow the wait time in the response. For insufficient credits, check the account with `anycap status` and review [pricing](https://anycap.ai/pricing). If a charge is uncertain, keep the request ID and contact support before repeating a paid request.

## A local file is not accepted

- Confirm the path exists.
- Use `--file` for media understanding and the documented `--param` field for generation.
- In MCP, confirm the canonical file path is under an effective allowed root.
- Do not upload to Drive merely to feed a local file into another AnyCap command.

## A local video is too large

`actions video-read --file` accepts files up to 100 MB. Compress an oversized file first:

```bash
ffmpeg -i input.mp4 -vcodec libx264 -crf 28 output.mp4
```

## Capture diagnostics

Keep `trace_id`, `request_id`, `task_id`, `upstream_request_id`, and `stage` fields from failed calls. Redact credentials, signed URLs, and private content.

[Read the error response](/reference/output/#handle-errors) and [prepare a diagnostic report](/reference/feedback/#structured-diagnostics) with the IDs from the failed call.
