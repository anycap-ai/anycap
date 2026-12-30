# ScrapeCreators through AnyCap

Use `anycap alexandria` for public posts, comments, replies, videos and shop data. This guide covers 47 capabilities on 11 platforms. For Instagram or X profile lookups, see [Social media lookup](social.md). Check `anycap alexandria --help` for installed provider support. The [upstream catalog](https://alexandria.firecrawl.dev/providers/scrapecreators) may include tools that AnyCap has yet to enable.

[Reddit](#reddit) · [Threads](#threads) · [Facebook](#facebook) · [Instagram](#instagram) · [TikTok](#tiktok) · [X](#x) · [YouTube](#youtube) · [LinkedIn](#linkedin) · [Pinterest](#pinterest) · [Bluesky](#bluesky) · [Truth Social](#truth-social)

## Make a request

Run one capability per call. Replace the capability and the JSON object below with the pair from a section on this page. Substitute real public URLs, handles, IDs and tokens for angle-bracket placeholders.

```bash
anycap alexandria --provider scrapecreators --capability reddit/search-posts \
  --options '{"query":"remote work"}' \
  | jq '.data | {credit_cost, posts: [.result.posts[] | {title, subreddit, permalink}], after: .result.after}'
```

For MCP, call `anycap_web_alexandria` with an object for `options`. If the provider is missing from the tool schema, update AnyCap and reconnect the client.

```json
{"provider":"scrapecreators","capability":"reddit/search-posts","options":{"query":"remote work"}}
```

Read the same response fields at different paths in each client.

| Value | CLI JSON | MCP tool response |
|---|---|---|
| Reddit posts | `.data.result.posts` | `structuredContent.result.posts` |
| Partial Facebook Reels | `.data.result.partial` | `structuredContent.result.partial` |
| Final charge | `.data.credit_cost` | `structuredContent.credit_cost` |

If the MCP host displays JSON text, it starts at `result` and `credit_cost`. MCP can omit sensitive fields and mask paths or signed URLs. Never pass a redaction marker to another request. For a workflow requiring a Reddit permalink or Facebook comment expansion token, use the CLI from the first lookup to avoid paying for the same page twice.

## Read the entries

- **Options** shows the required inputs. For an alternative identifier, use one of the shown objects. Add only the listed optional keys, preserving case. Values are nonempty strings unless marked otherwise. Use full public HTTP(S) URLs, bare handles and string IDs. Keep large IDs as strings throughout.
- **Result** names fields relative to the CLI’s `.data.result` or MCP’s `structuredContent.result`. Brackets indicate array items. The optional fields listed alongside it are siblings in the same result object. Nested fields can vary by post type, region and visibility. Treat missing metrics as unknown. An empty page alone cannot establish that an account has no content.
- **Paging** starts without a token unless one is required. Reuse the same query, filters and identifiers. Pass the returned token as indicated. Stop on an absent or repeated token, a false continuation flag, an empty page without an explicit continuation signal or the user's page budget. A tool without a paging input returns a single batch.
- Check the **cost** in `.data.credit_cost` for each successful CLI call, including each page. Allow up to five minutes for a job. On failure, preserve the error, request ID and any task ID. Check the URL, visibility and option types before retrying. Avoid automatic resubmission after a timeout.
- Set `trim` to the boolean `true` to reduce the payload at the cost of some fields. `cache_max_age` allows a cached response up to `1d`, `3d`, `7d`, `14d` or `30d` old. `region` is a two-letter country code for the lookup location unless a market list is given. It does not guarantee posts from a specific country. Only use these options where listed.

## Reddit

MCP may replace relative permalinks with `[REDACTED_LOCAL_PATH]`. When a CLI `permalink` starts with `/`, prepend `https://www.reddit.com` before calling `reddit/post-comments`. Leave `trim` off to retain permalinks.

### `reddit/search-posts`

- **Options** `{"query":"remote work"}`
- **Optional** `sort` (`relevance` / `new` / `top` / `comment_count`), `filter` (`posts` / `comments`), `timeframe` (`all` / `day` / `week` / `month` / `year`), `after`, `trim`
- **Result** `posts[]` with optional `after`
- Search by keyword. Inspect `title`, `subreddit`, `score` and `permalink` for posts. With `filter=comments`, omit `timeframe`, use `relevance`, `new` or `top` for `sort` and inspect the returned rows for comment text. Continue with `after`.

### `reddit/subreddit-posts`

- **Options** `{"subreddit":"space"}`
- **Optional** `sort` (`best` / `hot` / `new` / `top` / `rising`), `timeframe` (`all` / `day` / `week` / `month` / `year`), `trim`, `after`
- **Result** `posts[]` with optional `after`
- List posts in a subreddit. Omit the `r/` prefix. Supplying `timeframe` requires `sort=top`. Use `title`, `num_comments` and `permalink` to select a discussion. Continue with `after`.

### `reddit/post-comments`

- **Options** `{"url":"https://www.reddit.com/r/space/comments/<post-id>/<slug>/"}`
- **Optional** `cursor`, `trim`
- **Result** `comments[]` with optional `post`, `more`
- Read `post` for context and `comments[].body`, `id` and `replies` for the discussion. Pass `more.cursor` or a branch’s `replies.more.cursor` as `cursor` to expand that thread. Process one token at a time.

## Threads

These tools return one batch. Read `caption.text` for text and `canonical_url` for attribution when available. Leave `trim` off for media and engagement details.

### `threads/post`

- **Options** `{"url":"https://www.threads.com/@<handle>/post/<code>"}`
- **Optional** `trim`, `cache_max_age`
- **Result** `post` (object) with optional `comments`, `threadItems`, `relatedPosts`
- Read the post and any available conversation. Inspect `post.id`, `post.caption.text` and `post.like_count`. The included comments can be incomplete.

### `threads/user-posts`

- **Options** `{"handle":"nasa"}`
- **Optional** `trim`
- **Result** `posts[]`
- List recent posts from one public account. Use `id`, `caption.text` and `like_count`. The response covers a recent sample.

### `threads/search-posts`

- **Options** `{"query":"space exploration"}`
- **Optional** `trim`
- **Result** `posts[]`
- Search public posts by keyword. Inspect `id`, `caption.text` and `canonical_url`. Expect up to ten matches per search.

## Facebook

Use a public page, profile, group or post URL matching the operation. Private groups and login-only content may be inaccessible. A page ID, post ID, post feedback ID and comment feedback ID identify different things.

### `facebook/group-posts`

- **Options** `{"url":"https://www.facebook.com/groups/<group-id>/"}` or `{"group_id":"<group-id>"}`
- **Optional** `sort_by` (`TOP_POSTS` / `RECENT_ACTIVITY` / `CHRONOLOGICAL` / `CHRONOLOGICAL_LISTINGS`), `cursor`
- **Result** `posts[]` with optional `cursor`
- List group posts. Expect small pages, often three posts. Read `id`, `text`, `author` and `permalink`. Keep `sort_by` fixed when passing `cursor`.

### `facebook/post`

- **Options** `{"url":"https://www.facebook.com/<page>/posts/<post-id>"}`
- **Optional** `cache_max_age`
- **Result** `post_id` (string) with optional `shared_post_id`, `shared_post_url`, `like_count`, `comment_count`, `share_count`, `view_count`, `description`, `creation_time`, `feedback_id`, `url`, `text`, `author`, `attachments`, `video_url`, `images`
- Inspect a public post or Reel. Read `text` or `description` and use the post’s `feedback_id` for comments. Media links and view counts depend on the post type.

### `facebook/post-comments`

- **Options** `{"url":"https://www.facebook.com/<page>/posts/<post-id>"}` or `{"feedback_id":"<post-feedback-id>"}`
- **Optional** `cursor`, `sort` (`most_relevant` / `all`)
- **Result** `comments[]` with optional `cursor`, `has_next_page`
- Read top-level `text`, `author` and `reply_count`, often ten comments per page. Default `most_relevant` can filter comments. For replies, start in the CLI with `"sort":"all"`. MCP removes `expansion_token`. Some counted comments can remain inaccessible. While `has_next_page` is true, continue with `cursor`. Keep each comment’s `feedback_id` and `expansion_token` together.

### `facebook/comment-replies`

- **Options** `{"feedback_id":"<comment-feedback-id>","expansion_cursor":"<expansion-token>"}`
- **Optional** `cursor`
- **Result** `replies[]` with optional `cursor`, `has_next_page`
- Copy the parent **comment’s** `feedback_id` and map its `expansion_token` to `expansion_cursor`. Read `replies[].text`, `id` and `author`. For more replies, keep both inputs and add the separate `cursor` while `has_next_page` is true. If tokens are missing or expired, refresh the parent comments through the CLI with `"sort":"all"`.

### `facebook/profile-posts`

- **Options** `{"url":"https://www.facebook.com/NASA/"}` or `{"pageId":"<page-id>"}`
- **Optional** `cursor`
- **Result** `posts[]` with optional `cursor`
- Read recent profile posts, often three per page. Inspect `id`, `url`, `text`, `author` and `videoDetails`. Pass `cursor` to continue.

### `facebook/profile-reels`

- **Options** `{"url":"https://www.facebook.com/NASA/"}`
- **Optional** `next_page_id`, `cursor`
- **Result** `reels[]` with optional `cursor`, `next_page_id`, `partial`, `source`
- Start with the profile URL alone. A native page can contain up to ten Reels. Read `video_id` and `url`, plus `post_id`, `video_url` or `view_count` when present. Pass the returned `cursor` and `next_page_id` as supplied for the next native page. Check `partial` before continuing.

#### Detect a partial Reels result

If `.data.result.partial == true` and `.data.result.source == "facebook/profile-posts"`, label the result **partial**. Report only the deduplicated `video_id` and `url` pairs found in recent posts. There is no `cursor` or `next_page_id`. Stop paging and report that more Reels may exist. This subset cannot establish a profile total, complete history or missing view counts. A native page also represents only the page retrieved.

```bash
anycap alexandria --provider scrapecreators --capability facebook/profile-reels \
  --options '{"url":"https://www.facebook.com/NASA/"}' \
  | jq 'if .data.result.reels == null then .
        else .data | {credit_cost} + (.result |
          if .partial == true then {partial, source, reels: [.reels[] | {video_id, url}]}
          else {reels, cursor, next_page_id} end)
        end'
```

Only the initial URL-only request can fall back. When the native lookup reports a matching 404 with verified zero cost, the service can check profile posts once within the same time limit. A paged request or an unknown or nonzero charge skips this check. If no Reel can be verified, the original lookup error can surface as `INVALID_PARAM` even for a valid public URL. Use the final charge on the response and avoid issuing a duplicate lookup.

## Instagram

Use a public post or Reel permalink for individual items. Private, renamed or unavailable accounts may return a lookup error. Search and hashtag results depend on pages indexed by Google and may miss recent content.

### `instagram/post`

- **Options** `{"url":"https://www.instagram.com/p/<shortcode>/"}`
- **Optional** `region`, `trim`, `cache_max_age`, `include_play_count` (boolean)
- **Result** `data` (object) with optional `items`, `media`
- Read a post or a `/reel/<shortcode>/` link. Look for `.data.result.data.xdt_shortcode_media` and inspect `items` or `media` if supplied. Leave `trim` off to preserve nesting. Set `include_play_count` to false to skip the extra play-count lookup. A hidden count can still be absent.

### `instagram/user-posts`

- **Options** `{"handle":"nasa"}`
- **Optional** `next_max_id`, `region`, `trim`
- **Result** `items[]` with optional `user`, `num_results`, `more_available`, `next_max_id`
- List public posts. Inspect `items[].code`, `caption.text` and `like_count`. Follow `next_max_id` while `more_available` is true. The row count describes the batch.

### `instagram/post-comments`

- **Options** `{"url":"https://www.instagram.com/p/<shortcode>/"}`
- **Optional** `cursor`
- **Result** `comments[]` with optional `cursor`
- Read top-level `id`, `text`, `user` and `child_comment_count` on a post or Reel. Pass `cursor` for the next page. A child count can appear without the replies themselves.

### `instagram/user-reels`

- **Options** `{"handle":"nasa"}` or `{"user_id":"<user-id>"}`
- **Optional** `max_id`, `region`, `trim`
- **Result** `items[]` with optional `max_id`, `paging_info`
- List account Reels. Read `items[].media`, including its `code` and `caption`. Pinned items may be excluded. Leave `trim` off for video URLs. Pass `paging_info.max_id` or `max_id` as `max_id` until paging ends. Respect `paging_info.more_available` if present.

### `instagram/search-reels`

- **Options** `{"query":"space exploration"}`
- **Optional** `date_posted` (`last-week` / `last-month` / `last-year`), `page` (integer 1–11)
- **Result** `reels[]` with optional `next_page`
- Find indexed Reels by keyword. Read `url`, `shortcode`, `caption` and `owner`. Use `next_page` as the next integer `page`, up to page 11.

### `instagram/hashtag-posts`

- **Options** `{"hashtag":"space"}`
- **Optional** `date_posted` (`last-hour` / `last-day` / `last-week` / `last-month` / `last-year`), `media_type` (`all` / `reels`), `cursor` (string `"1"`–`"11"`)
- **Result** `posts[]` with optional `hashtag`, `media_type`, `cursor`
- Search an exact hashtag without the `#` prefix. Read `posts[].shortcode`, `url` and `caption`. Select `media_type=reels` for videos. Pass the next `cursor` as a string through page 11.

## TikTok

Use a public video permalink for videos and comments. Shop search, store listings and reviews accept `region` values of `US`, `GB`, `DE`, `FR`, `IT`, `ID`, `MY`, `MX`, `PH`, `SG`, `ES`, `TH`, `VN`, `BR`, `JP` or `IE`. Product details support only `US`. Keep the same market when following shop links. US has the most reliable coverage. Other markets may return fewer records or an error.

### `tiktok/video`

- **Options** `{"url":"https://www.tiktok.com/@<handle>/video/<video-id>"}`
- **Optional** `region`, `trim`
- **Result** `aweme_detail` (object)
- Read `aweme_detail.aweme_id`, `desc`, `author` and `statistics`. The description is the creator’s caption. For spoken content, see [video analysis](actions.md).

### `tiktok/user-videos`

- **Options** `{"handle":"nasa"}`
- **Optional** `user_id`, `sort_by` (`latest` / `popular`), `max_cursor`, `region`, `include_pinned` (boolean), `trim`
- **Result** `aweme_list[]` with optional `has_more`, `max_cursor`
- List videos by `handle`, which remains required with a `user_id`. Use `include_pinned` to control pinned entries. Inspect `aweme_list[].aweme_id`, `desc` and `statistics`. Excluding pinned videos can leave a page empty. While `has_more` is 1, send `max_cursor` as a string even when returned as a number.

### `tiktok/video-comments`

- **Options** `{"url":"https://www.tiktok.com/@<handle>/video/<video-id>"}`
- **Optional** `cursor` (integer ≥ 0), `trim`
- **Result** `comments[]` with optional `cursor`, `total`
- Read `comments[].cid`, `text` and `reply_comment_total`. Leave `trim` off to retain the parent `cid` needed for replies. Use the returned integer `cursor` to continue. The reported `total` can exceed the accessible comments.

### `tiktok/comment-replies`

- **Options** `{"comment_id":"<parent-cid>","url":"https://www.tiktok.com/@<handle>/video/<video-id>"}`
- **Optional** `cursor` (integer ≥ 0)
- **Result** `comments[]` with optional `cursor`, `has_more`, `status_code`, `total`
- Use a parent `cid` as `comment_id` with the original video URL. Read `comments[].cid`, `text` and `reply_to_reply_id`. Keep both identifiers and pass the new integer `cursor` while `has_more` indicates another page.

### `tiktok/search-videos`

- **Options** `{"query":"space exploration"}`
- **Optional** `date_posted` (`yesterday` / `this-week` / `this-month` / `last-3-months` / `last-6-months` / `all-time`), `sort_by` (`relevance` / `most-liked` / `date-posted`), `region`, `cursor` (integer ≥ 0 or string), `trim`
- **Result** `search_item_list[]` with optional `cursor`
- Search videos by keyword. Read `search_item_list[].aweme_info` for `aweme_id`, `desc` and `statistics`. Verify `create_time` and sort locally when order matters. Date and sort filters are best effort. Preserve the returned type of `cursor`.

### `tiktok/shop-search`

- **Options** `{"query":"travel mug"}`
- **Optional** `region` (shop market), `page` (integer ≥ 1)
- **Result** `products[]` with optional `total_products`
- Find products by market and keyword. Inspect `product_id`, `title`, `seo_url`, `product_price_info`, `rate_info` and `sold_info`. Start with page 1 and increment `page` while results remain. `total_products` can vary by market.

### `tiktok/shop-products`

- **Options** `{"url":"https://www.tiktok.com/shop/store/<slug>/<store-id>"}`
- **Optional** `sort_by` (`top` / `new_releases`), `region` (shop market), `cursor`
- **Result** `products[]` with optional `shopInfo`, `has_more`, `cursor`
- List a shop’s products with a store URL. Read `shopInfo` and `products[].product_id`, `title`, `seller_info` and `seo_url`. Keep the same ordering and continue with `cursor` while `has_more` indicates more products.

### `tiktok/product`

- **Options** `{"url":"https://www.tiktok.com/shop/pdp/1729420722483729307"}`
- **Optional** `region` (`US`)
- **Result** `product_id` (string) with optional `product_base`, `skus`, `sale_props`, `seller`, `product_detail_review`, `logistic`
- Replace the sample ID with one from `products[].product_id` in a US shop result, or use the full US product URL from `seo_url`. Read the top-level `product_id` as a string, `product_base.title` for the title and `skus` for variant pricing and stock when present. Never round the long ID through a floating-point type. A store link or a product ID alone cannot replace `url`.

### `tiktok/product-reviews`

- **Options** `{"product_id":"1729420722483729307"}` or `{"url":"https://www.tiktok.com/shop/pdp/1729420722483729307"}`
- **Optional** `region` (shop market), `page` (integer ≥ 1)
- **Result** `product_reviews[]` with optional `total_reviews`, `review_ratings`, `has_more`
- Use a digits-only string from the product result or a product URL. Read `review_text`, `review_rating` and `is_verified_purchase`. Increment `page` from 1 while `has_more` indicates more reviews. Ratings and totals apply to the selected market.

## X

Use a bare handle for a feed and the full status or community URL for a lookup. None of these tools accepts a paging token. Trimming can remove the author and truncate long posts.

### `x/user-posts`

- **Options** `{"handle":"NASA"}`
- **Optional** `trim`
- **Result** `tweets[]`
- Sample up to about 100 popular posts. Read `rest_id`, `legacy.full_text` and `url`. Results can be empty or out of chronological order.

### `x/post`

- **Options** `{"url":"https://x.com/<handle>/status/<post-id>"}`
- **Optional** `trim`, `cache_max_age`
- **Result** `rest_id` (string) with optional `views`, `source`, `legacy`, `core`, `tweet_results`, `text`, `user`
- Read a public status by permalink. Check `legacy.full_text` or `text` and `core` or `user`. Protected or removed posts may be unavailable.

### `x/community-posts`

- **Options** `{"url":"https://x.com/i/communities/<community-id>"}`
- **Result** `tweets[]`
- Read a public community feed. Inspect `tweets[].id_str`, `full_text` and `user` directly. Use `id_str` to preserve the exact ID.

## YouTube

For paged operations, send `continuationToken` back as `cursor` on the same capability. For the first page of replies, take the token from the parent comment. Where supported, `includeExtras` is a string such as `"true"` and requests extra counts and descriptions. This can increase latency and failures.

### `youtube/video`

- **Options** `{"url":"https://www.youtube.com/watch?v=<video-id>"}`
- **Optional** `language`
- **Result** `id` (string) with optional `thumbnail`, `url`, `publishDate`, `type`, `title`, `descriptionLinks`, `commentCountText`, `commentCountInt`, `likeCountText`, `likeCountInt`, `description`, `channel`, `author`, `viewCountText`, `viewCountInt`, `duration`, `durationSeconds`, `captionTracks`, `tags`, `transcript`, `publishDateText`
- Read a video or Short. Set `language` to a two-letter language code such as `en`. Localization may vary. Inspect `captionTracks` and `transcript` if provided. A video may lack captions in the requested language. Prefer numeric count fields for calculations.

### `youtube/channel-videos`

- **Options** `{"handle":"NASA"}` or `{"channelId":"<channel-id>"}`
- **Optional** `sort` (`latest` / `popular`), `cursor`, `includeExtras` (string)
- **Result** `videos[]` with optional `continuationToken`
- List channel uploads by handle or channel ID. Read `videos[].id`, `title`, `url` and `viewCountInt`. Preserve `sort` across pages. An upload list can omit Shorts.

### `youtube/video-comments`

- **Options** `{"url":"https://www.youtube.com/watch?v=<video-id>"}`
- **Optional** `order` (`top` / `newest`), `cursor`
- **Result** `comments[]` with optional `continuationToken`
- Read top-level `comments[].id`, `author` and `content`. Save each `repliesContinuationToken` for that comment’s replies. The page token continues top-level comments. Some videos disable comments.

### `youtube/comment-replies`

- **Options** `{"cursor":"<repliesContinuationToken>"}`
- **Result** `comments[]` with optional `continuationToken`
- Start from one comment’s `repliesContinuationToken`. Read `comments[].content`, `author` and `replyLevel`. Use the returned `continuationToken` for later pages in this thread. A comment ID alone cannot start the lookup.

### `youtube/community-posts`

- **Options** `{"handle":"NASA"}` or `{"channelId":"<channel-id>"}`
- **Optional** `cursor`
- **Result** `posts[]` with optional `continuationToken`
- List community updates by handle or channel ID. Inspect `posts[].id`, `url`, `content`, `images` and `publishedTime`. A channel without public updates can yield an empty page.

### `youtube/community-post`

- **Options** `{"url":"https://www.youtube.com/post/<post-id>"}`
- **Result** `id` (string) with optional `channel`, `content`, `images`, `likeCount`, `publishedTimeText`, `publishedTime`
- Read one community permalink. Check `content` and `images` independently for media-only posts. Engagement and publication times can be missing.

### `youtube/search`

- **Options** `{"query":"space exploration"}`
- **Optional** `uploadDate` (`today` / `this_week` / `this_month` / `this_year`), `sortBy` (`relevance` / `popular`), `type` (`videos` / `shorts` / `channels` / `playlists`), `duration` (`under_3_min` / `between_3_and_20_min` / `over_20_min`), `region`, `cursor`, `includeExtras` (string)
- **Result** `videos[]` with optional `channels`, `shorts`, `playlists`, `lives`, `records`, `shelves`, `continuationToken`
- Search by keyword. `duration` applies only to videos. For Shorts, `sortBy=popular` can yield few or no results. Read `videos[].id`, `title` and `url` for video matches. Also inspect the collection matching `type` and any `records` or `shelves`. An empty `videos` array can coexist with channels, playlists or Shorts.

## LinkedIn

Public coverage varies. Search results depend on pages indexed by Google and may lag publication.

### `linkedin/company-posts`

- **Options** `{"url":"https://www.linkedin.com/company/nasa/"}`
- **Optional** `page` (integer ≥ 1)
- **Result** `posts[]`
- List public updates from a company or school page. Inspect `id`, `text`, `url` and `datePublished`. Start at page 1 and increment `page` until results run out or repeat. Personal profile URLs require a different lookup.

### `linkedin/post`

- **Options** `{"url":"https://www.linkedin.com/feed/update/urn:li:activity:<activity-id>/"}`
- **Result** `url` (string) with optional `name`, `headline`, `commentCount`, `likeCount`, `datePublished`, `description`, `author`, `comments`, `moreArticles`, `text`, `images`, `video`
- Read a single public post or article. Check `text` or `description`, `headline` and `author`. Embedded comments may cover only part of `commentCount`.

### `linkedin/search-posts`

- **Options** `{"query":"remote work"}`
- **Optional** `date_posted` (`last-hour` / `last-day` / `last-week` / `last-month` / `last-year`), `cursor` (string `"1"`–`"11"`)
- **Result** `posts[]` with optional `cursor`
- Find indexed posts. Inspect `description`, `author`, `url` and `datePublished`. Check the actual publication date when using `date_posted`. Send the next `cursor` as a string up to page 11.

## Pinterest

Use `cursor` unchanged to continue pin searches and board listings. Results may omit details for inaccessible pins.

### `pinterest/pin`

- **Options** `{"url":"https://www.pinterest.com/pin/<pin-id>/"}`
- **Optional** `trim`, `cache_max_age`
- **Result** `entityId` (string) with optional `seoAltText`, `originPinner`, `pinner`, `imageSpec_orig`, `description`, `shareCount`, `createdAt`, `repinCount`, `totalReactionCount`, `title`, `link`, `board`, `images`
- Read a public pin. Use the full response for `title`, `link`, `board` and images. Trimming can remove these fields.

### `pinterest/search-pins`

- **Options** `{"query":"home office"}`
- **Optional** `cursor`, `trim`
- **Result** `pins[]` with optional `cursor`
- Find pins by keyword. Inspect `id`, `description`, `images` and `url`. Leave `trim` off when collecting titles and source domains. Search results can include promoted pins.

### `pinterest/board`

- **Options** `{"url":"https://www.pinterest.com/<handle>/<board-slug>/"}`
- **Optional** `cursor`, `trim`
- **Result** `pins[]` with optional `cursor`
- List pins on a public board. Use `id`, `title`, `description` and `link` when present. Leave `trim` off to keep images and engagement counts.

## Bluesky

Use a full domain handle, including its suffix. A DID can identify the account even after a handle change.

### `bluesky/post`

- **Options** `{"url":"https://bsky.app/profile/<handle>/post/<record-key>"}`
- **Result** `post` (object) with optional `replies`
- Read `post.record.text`, `post.author`, `post.uri` and `post.likeCount`. Included `replies` are a snapshot with no additional paging input.

### `bluesky/user-posts`

- **Options** `{"handle":"bsky.app"}` or `{"user_id":"did:plc:<identifier>"}`
- **Result** `feed[]` with optional `cursor`
- Read `feed[].record.text`, `author` and `uri`. The response may contain a `cursor`, but this operation accepts no cursor input. Report one batch only.

## Truth Social

The `content` field can contain HTML. Prefer `text` when available or extract the plain text before displaying it.

### `truthsocial/post`

- **Options** `{"url":"https://truthsocial.com/@<handle>/posts/<post-id>"}`
- **Result** `id` (string) with optional `text`, `created_at`, `in_reply_to_id`, `quote_id`, `in_reply_to_account_id`, `sensitive`, `spoiler_text`, `visibility`, `language`, `uri`, `account`, `content`, `media_attachments`, `replies_count`, `favourites_count`, `reblogs_count`, `url`
- Read a public post. Inspect `sensitive` and `spoiler_text` before showing attachments. Reply and repost counts are summary metrics. There is no reply list in this result.

### `truthsocial/user-posts`

- **Options** `{"handle":"<handle>"}` or `{"user_id":"<user-id>"}`
- **Optional** `next_max_id`, `trim`
- **Result** `posts[]` with optional `next_max_id`
- Read `posts[].id`, `text`, `created_at` and `account`. Use `next_max_id` for the next batch. Leave `trim` off for author details, HTML and repost context. A trimmed repost can have empty text.
