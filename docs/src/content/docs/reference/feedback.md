---
title: Feedback and Diagnostics
description: Submit actionable AnyCap bug reports and feature requests with request and trace diagnostics.
---

Start with [troubleshooting](/getting-started/troubleshooting/) and [identify the error fields](/reference/output/#handle-errors) in the original response. For edits to an image or video, [start a review session](/guides/human-feedback/) instead.

## Submit feedback

```bash
printf 'Original request ID: ' && read -r REQUEST_ID &&
  anycap feedback --type bug \
    -m "image generation returned no output" \
    --request-id "$REQUEST_ID"
```

For a feature request, describe the task you want to complete.

```bash
anycap feedback --type feature \
  -m "describe the missing workflow and why it matters"
```

Supported types are `bug`, `feature`, and `other`.

## Structured diagnostics

For a timeout, empty result, or provider failure, replace the sample values below with the original invocation details before submitting.

```bash
anycap feedback --type bug \
  -m "generation returned no downloadable output" \
  --diagnostics '{
    "trace_id":"trc_...",
    "task_id":"task_...",
    "capability":"music.generate",
    "model":"suno-v5",
    "stage":"validate_result",
    "error_code":"UPSTREAM_EMPTY_RESULT"
  }'
```

Useful identifiers include `trace_id`, `request_id`, `task_id`, `upstream_request_id`, `stage`, capability, model, invocation time, and error code.

## Include enough evidence

A useful report states:

1. the intended outcome
2. the command shape without secrets
3. the observed response or missing output
4. diagnostic IDs from the original invocation
5. whether retrying changed the result

Never include API keys, credential files, private share passwords, or unrelated user content.

For example, replace an API key assignment in a log with `ANYCAP_API_KEY=[REDACTED]` and replace the entire signed URL, including its query string, with `[download URL removed]`. Keep the failure stage and request ID so support can locate the failed operation.

## Disable feedback commands

```bash
anycap config set feedback false
```
