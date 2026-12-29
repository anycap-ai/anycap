---
title: Instagram and X profile, post and feed lookup
description: Read a saved Instagram profile with jq, list posts and reels, search X by keyword and send a direct video URL to AnyCap for analysis.
---

Use `anycap social` to read public data. Both platforms support profile, post and feed lookups. Only X supports keyword search. Each live lookup can use credits. If you already have a video file or direct video URL, skip to [video analysis](/capabilities/media-understanding/#read-video).

| Input | Command | Where to read the result |
| --- | --- | --- |
| Instagram or X username | [`social profile`](#instagram-profiles-and-reels) | `data.profile` |
| Instagram post or reel URL, or X status URL | [`social get`](#look-up-a-post-or-reel) | `data.content` |
| Instagram username or [X account ID](#x-profiles-and-posts) | `social list` | `data.items` |
| [X search expression](#search-x) | `social search` | `data.items` |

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

### Read a saved profile without spending credits

On December 17, 2026, a lookup of `@nike` on Instagram returned **289,506,080 followers**. That count describes the account on that date. It cannot tell you how many people saw a campaign.

Compare the [saved Nike result in the lookup tool](https://anycap.ai/capabilities/social-media-lookup#example) with the reduced record below. Run this block locally with [jq](https://jqlang.org/). It reads the saved fields and makes no network request.

```bash
jq '.profile | {followers, following, posts}' <<'JSON'
{
  "credits": 1,
  "profile": {
    "followers": 289506080,
    "following": 270,
    "posts": 1683
  }
}
JSON
```

`followers` counts accounts following Nike. `following` counts the accounts Nike follows. `posts` is the profile's post count. Keep a missing metric as `null`. A reported `0` is a measured count.

### Run a fresh lookup

Use a username with or without `@`. The following command issues one billable request. Save the response so you can inspect it again locally.

```bash
anycap social profile --platform instagram --username nike > nike.json &&
  jq '.data | {fetched_at, credits: .credit_cost, profile: (.profile | {followers, following, posts})}' nike.json
```

The live response nests these fields under `data`. Keep `fetched_at` with the counts and use `credit_cost` for the actual charge. The saved run cost 1 credit. A new result can differ.

### List reels

Use `--type reel` for reels only. Omit it for the default post feed, which can include reels. An Instagram feed lookup needs only a username.

```bash
anycap social list --platform instagram --username nike --type reel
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
