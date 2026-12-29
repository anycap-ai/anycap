---
title: Verify a web search answer against its source
description: Use AnyCap search and crawl to verify an MCP logging rule, check the source revision and limit a site crawl to two pages.
---

Where can a stdio MCP server write logs? The [June 2025 transport specification](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports#stdio) allows logs on `stderr` and reserves `stdout` for valid MCP messages. A client can ignore the logs.

To check the answer, [find the revision](#1-narrow-the-search-space), [inspect the source](#3-read-only-the-useful-pages) and [record what it proves](#6-preserve-evidence). If you have the URL, skip the search. Live requests can use credits. You can inspect saved responses locally with [jq](https://jqlang.org/).

## 1. Narrow the search space

Ask for the exact revision. Inspect the links before paying to retrieve any pages.

```bash
QUESTION="Where can a stdio MCP server write logs under the 2025-06-18 specification?"
anycap search --query "$QUESTION" --include modelcontextprotocol.io \
  --no-crawl --max-results 10 > results.json &&
  jq -r '.data.results[] | "\(.title) — \(.url)"' results.json
```

Look for `/specification/2025-06-18/basic/transports`. A newer revision can use similar wording. For a single source, [skip the site crawl](#3-read-only-the-useful-pages).

## 2. Discover and collect within a site

The MCP rule fits on one page. When an answer spans several pages, use `anycap map` to find links, then choose the pages to read. For a small sample, limit `site-crawl` to one path, one hop and two pages. [Try the two-page exercise](#practice-crawling-two-documentation-pages) after checking the MCP answer.

## 3. Read only the useful pages

Return to the MCP question. Fetch the exact revision. Check the target's HTTP status when present, then look for both stream names in the saved Markdown.

```bash
SOURCE="https://modelcontextprotocol.io/specification/2025-06-18/basic/transports"
anycap crawl "$SOURCE" > transport.json &&
  jq -er '.data | select(.status_code == null or .status_code == 200)
    | .markdown | select(type == "string" and length > 0)' transport.json |
  grep -Ei 'stderr|stdout'
```

If no text matches, inspect the saved status and URL. Open the [stdio section](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports#stdio) to check the exact language. A successful command can still return an error page. For a PDF, use a [download command](/capabilities/web/) instead.

## 4. Query structured data when the question needs it

The transport specification answers the logging question. If you also need to know how often people search for MCP, [check demand separately](#practice-checking-search-demand). Keep that estimate out of the protocol citation.

## 5. Use grounded search for synthesis

For an independent answer, reuse the question from step 1 in the same shell. This optional [grounded search](/capabilities/web/#grounded-search) can use different sources.

```bash
anycap search --prompt "$QUESTION" > grounded-answer.json &&
  jq -r '.data | .content, (.search_metadata.sources[]? | "\(.index). \(.title) — \(.uri)")' grounded-answer.json
```

If the answer has no source list or cites another revision, use the original specification for the claim.

## 6. Preserve evidence

Record the question, retrieval date, URL, section and the excerpt that supports the answer. Keep request IDs privately for diagnostics. A short review can capture each decision.

| Claim to check | Finding in the [stdio section](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports#stdio) |
| --- | --- |
| May the server log to `stderr`? | Yes. It can write UTF-8 log messages there. |
| Will the client display those logs? | The client may capture, forward or ignore them. |
| Can the server print a debug banner to `stdout`? | Only valid MCP messages belong on that stream. |

## Practice crawling two documentation pages

Which AnyCap setup pages explain installation and authentication? Start at the [Quickstart](/getting-started/) and inspect candidate links.

```bash
START="https://docs.anycap.ai/getting-started/"
anycap map "$START" --query installation --max-results 10 > links.json &&
  jq -r '.data.links[].url | select(startswith("https://docs.anycap.ai/getting-started/"))' links.json
```

If one URL answers the question, use `anycap crawl` on that URL. To sample linked pages, limit discovery to one hop and two pages under the same path.

```bash
anycap site-crawl https://docs.anycap.ai/getting-started/ \
  --max-pages 2 --max-discovery-depth 1 --sitemap skip \
  --include-path '^/getting-started/' > pages.json &&
  jq '.data | {completed, total, credit_cost, pages: [.pages[] | {url, title, status_code, characters: (.markdown | length)}]}' pages.json
```

Compare the results with two links you can check on the Quickstart page.

| Link in the Quickstart | Destination |
| --- | --- |
| installation and PATH | [Install the AnyCap CLI](/getting-started/install/) |
| headless login or an API key | [Authentication](/getting-started/authentication/) |

The start page can take one of the two slots. The crawler may follow a different link, so check the actual URLs and `credit_cost`. Discard known HTTP errors and empty results, then read the saved text before citing it.

```bash
jq -er '.data.pages[] | select(.url | startswith("https://docs.anycap.ai/getting-started/"))
  | select(.status_code == null or .status_code == 200)
  | .markdown | select(type == "string" and length > 0)' pages.json
```

If the command times out, keep the request and task IDs. Running it again can start another billed job. See [map and site crawl options](/capabilities/web/#discover-links-with-map).

## Practice checking search demand

Use Alexandria to request a US English search-volume estimate for the exact term `model context protocol`.

```bash
anycap alexandria --provider dataforseo --capability keywords/search-volume \
  --options '{"keywords":["model context protocol"],"location_code":2840,"language_code":"en"}' \
  > volume.json &&
  jq '.data | {credit_cost, rows: [.result[] | {keyword, search_volume}]}' volume.json
```

An empty result leaves demand unknown. This asynchronous job can take up to five minutes. See the [AnyCap SEO Research skill](https://github.com/anycap-ai/anycap/blob/main/skills/anycap-seo-research/SKILL.md) for comparisons across terms.
