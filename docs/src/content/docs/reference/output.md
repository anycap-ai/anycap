---
title: JSON Output and Error Handling
description: Read file paths, video task IDs, Drive links, and credit charges from the correct fields in AnyCap CLI results.
---

## Save the result once

Capability commands write a final JSON document to stdout. Progress and diagnostics go to stderr. Keep the streams separate so you can inspect the response again without repeating a paid request.

```bash
anycap status > status.json
jq -e '.status == "success"' status.json
```

The examples here use [jq](https://jqlang.org/). Keep response files private. They may contain account information or temporary download links.

## Interpret a result

For an image request, these shortened examples show which field to read from `result.json`. On success, open the returned file.

```json
{"status":"success","local_path":"./paper-crane.png"}
```

A server error can carry a nested code and message.

```json
{"status":"error","error":{"code":"insufficient_credit","message":"not enough credits"}}
```

```bash
jq -r 'if .status == "success" then .local_path
       elif .status == "error" then [.error.code, .error.message] | @tsv
       else .status end' result.json
```

For the second example, check the account balance before trying again. If the command produced no JSON, check its exit status and [stderr log](/reference/cli/#output-streams).

## Find the field you need

| Command | JSON fields |
| --- | --- |
| `image generate`, `edit`, `upscale` | `.local_path` for the first file, `.outputs[].local_path` for multiple files |
| `video generate --no-wait`, `video tasks get` | `.data.task_id`, `.data.status`, `.data.poll_after_ms` |
| `video generate` or `video tasks wait` after a local timeout | `.status` is `pending`, with `.task_id`, `.wait_command`, and `.poll_command` |
| Completed video download | `.task_id`, `.local_path` |
| `music generate`, `audio generate` | `.outputs[].local_path` |
| `actions image-read`, `video-read`, `audio-read` | `.content` |
| `search --query`, `search --prompt` | `.data.results` for pages, `.data.content` for the answer |
| `social profile`, `get`, `list`, `search` | `.data.profile`, `.data.content`, or `.data.items` |
| `drive upload`, `drive share` | `.file_id` for the upload, `.data.url` for the share link |

When reported, generation commands return `credits_used`. Media analysis returns `credit_cost`. For web and social requests, check `data.credit_cost`. A missing charge field alone does not establish that a request was free.

## Read downloaded files

If you saved a generation response to `result.json`, print the paths from that response.

```bash
jq -r '(.outputs[]?.local_path // .local_path) // empty' result.json
```

For audio, a successful generation can include an individual download failure. Inspect each entry before deciding whether you need to retry.

```bash
jq '.outputs[]? | select(.error) | {local_path, error}' result.json
```

## Track a video task

A successful submission or status lookup can describe a task that is still running. Read `data.status` to check the task itself. For `queued`, `running`, or `publishing`, [resume the existing task](/capabilities/video/#resume-a-video-task).

The CLI writes `invocation_started` to stderr for model calls and `task_submitted` when the server accepts a video task. The latter includes an ID and resume commands in case the local process exits.

## Handle errors

Check the command's exit status and the returned `error`, `message`, `hint`, and `details` when present. A failed video task can report its error under `data.error`. If `retry_same_request` is `false`, do not automatically submit the same request again.

Preserve `trace_id`, `request_id`, `task_id`, `upstream_request_id`, and `stage` when available. Redact secrets and signed URLs before [sending diagnostics](/reference/feedback/).
