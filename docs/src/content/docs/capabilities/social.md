---
title: Social Media Lookup
description: Read public Instagram and X profiles, posts, and feeds, search X, and pass a direct video URL to AnyCap video analysis.
---

Use `anycap social` to retrieve public metadata and available media URLs. Each lookup can use credits. If you already have a video file or direct video URL and only need an analysis, go straight to [video-read](/capabilities/media-understanding/#read-video).

| Question | Command | Result |
| --- | --- | --- |
| What is on this profile? | `social profile` | `data.profile` |
| What is in a known post or reel? | `social get` | `data.content` |
| What is in this account’s feed? | `social list` | `data.items` |
| Which X posts match a query? | `social search` | `data.items` |

## Look up a post or reel

Paste a complete HTTPS permalink when prompted. Supported paths include Instagram `/p/` or `/reel/` and X or Twitter `/status/` links. A profile URL belongs in the account workflow below.

```bash
printf 'Post URL: ' && read -r POST_URL &&
  anycap social get --url "$POST_URL" > post.json
```

Inspect the saved result with [jq](https://jqlang.org/). The media array preserves carousel order. A text-only post can have no media.

```bash
jq '.data | {fetched_at, credit_cost, content: .content | {text, metrics, media}}' post.json
```

## Instagram profiles and reels

Use a username with or without `@`. A normal list returns one batch of posts, which can include reels. For a reels-only batch use `--type reel`. You can list directly if you only need posts.

```bash
anycap social profile --platform instagram --username nasa
anycap social list --platform instagram --username nasa --type reel
```

## X profiles and posts

An X list needs the platform ID returned by the profile lookup. Keep the ID as a string. These are two separate billed requests. If you already have the ID, skip the profile lookup.

```bash
anycap social profile --platform x --username NASA > profile.json
```

```bash
ACCOUNT_ID=$(jq -er '.data.profile.platform_id' profile.json) &&
  anycap social list --platform x --user-id "$ACCOUNT_ID"
```

The CLI accepts `x` and `twitter`. Responses use `twitter`.

## Search X

To find posts matching a keyword or expression, search directly. This returns one batch in Top mode.

```bash
anycap social search --platform x --query "from:NASA moon" \
  | jq '.data | {fetched_at, credit_cost, posts: [.items[] | {url, text, metrics}]}'
```

List and search return a sample. There is no cursor or guaranteed count. Keep `data.fetched_at` with the metrics and use `data.credit_cost` for the actual charge. A missing count means unavailable. Keep plays and views separate.

## Analyze a video from a post

Use the saved `post.json` to find the requested video in `data.content.media`. Check that its `type` is `video`. The following example proceeds only if the post contains exactly one video.

```bash
VIDEO_URL=$(jq -er '
  [.data.content.media[] | select(.type == "video") | .url]
  | select(length == 1) | .[0]' post.json) &&
  anycap actions video-read --url "$VIDEO_URL" \
    --instruction "Summarize the scenes and spoken audio"
```

For a carousel with several videos, choose the intended entry. Keep the full URL including its query string. Media URLs can expire. Lookup and analysis are billed separately. If no accessible video is available, use an authorized local copy.
