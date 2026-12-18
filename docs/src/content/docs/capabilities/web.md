---
title: Web Search, Crawl, and Site Discovery
description: Search the web, get grounded answers with citations, read pages, discover and crawl site links, and query Alexandria data.
---

## Choose the right operation

| Task | Command | Credit cost |
| --- | --- | --- |
| Find pages and inspect results | `anycap search --query` | 1 |
| Get a synthesized cited answer | `anycap search --prompt` | 5 |
| Read one known URL as Markdown | `anycap crawl <url>` | 1 |
| Discover links on a site | `anycap map <url>` | Upstream quote, rounded up |
| Follow links and collect pages | `anycap site-crawl <url>` | Upstream quote, rounded up |
| Query a Cloro or DataForSEO tool | `anycap alexandria` | Upstream quote, rounded up |

Map, site crawl, and Alexandria charge from the final upstream quote rounded up to whole credits. A missing price blocks delivery. Read `.data.credit_cost` in the response for the amount charged.

## Structured search

```bash
anycap search --query "Go error handling" --no-crawl --max-results 10 \
  | jq -r '.data.results[] | "\(.title) — \(.url)"'
```

Remove `--no-crawl` when you need full Markdown content for every result, or use `--crawl-results <n>` to fetch only the first few. Request other sources with `--sources web,news,images`; the result limit applies per source. Filter by freshness, exact dates, or domains:

```bash
anycap search --query "agent releases" --time-range month
anycap search --query "language update" --after 2026-01-01 --before 2026-06-30
anycap search --query "context patterns" --include github.com --exclude pinterest.com
```

Do not combine `--time-range` with `--after` or `--before`; exact dates take precedence. `--time-range`, `--category`, and `--country` apply to the web source; for news, request `--sources news`. Exact dates, partial crawling with `--crawl-results`, and simultaneous `--include` and `--exclude` use a separate search backend, so omit `--sources`, `--category`, and `--country` for those queries.

Use exactly one of `--query` or `--prompt`.

For a worked example, [trace a claim from search results to a verified source](/guides/web-research/#6-preserve-evidence).

## Grounded search

```bash
anycap search --prompt "What changed in the latest Go release?" \
  | jq -r '.data.content'
```

Sources and per-segment citations are available under `data.search_metadata` when the grounding model decides to search. `--prompt` takes a question, not a system prompt.

## Crawl a page

```bash
anycap crawl https://go.dev/doc/ \
  | jq -r '.data.markdown'
```

`anycap scrape` is an alias for `anycap crawl`. Both read one page; the default keeps the main content. Set `--only-main-content=false` to include navigation and other page elements. Choose output fields with `--formats markdown,html,rawHtml,links,screenshot,screenshot@fullPage`; include `markdown` explicitly to keep it alongside other formats. HTML selectors can be narrowed with repeatable `--include-tag` and `--exclude-tag` flags. For pages that render on the client, try `--wait-for 1500` (milliseconds, up to 60000), `--mobile`, or `--block-ads`.

Crawl extracts primary HTML content as Markdown. It does not download binary files. Inspect `.data.status_code` when present: a target page can return a 403 or 404 document even when the reading operation succeeds.

To work through several pages, [set a crawl budget and filter by path](/guides/web-research/#2-discover-and-collect-within-a-site).

## Discover links with map

```bash
anycap map https://go.dev --query docs --max-results 5 | jq -r '.data.links[].url'
```

`anycap map` returns links discovered on a site. `--query` ranks them by relevance; results can include a title and description. A successful lookup with no matches returns an empty array. `--max-results` accepts 1–100000 and defaults to the provider setting.

## Crawl a bounded site

```bash
anycap site-crawl https://go.dev/doc/ --max-pages 2 --max-discovery-depth 1 \
  --include-path '^/doc/' --exclude-path '^/doc/archive/' \
  | jq '.data | {completed, total, pages: [.pages[] | {url, title, markdown}]}'
```

Start with a small `--max-pages` budget. The default is one page and the maximum is 100. Path filters are repeatable. `map` and `site-crawl` both accept `--sitemap include|skip|only`, `--include-subdomains`, and `--ignore-query-parameters`; `site-crawl` also accepts `--only-main-content`.

The command waits while the server polls a single upstream job, for up to five minutes. Read `.data.pages` for the documents and `.data.completed` and `.data.total` for progress counts; the number of usable documents can differ from those counts. If the job times out, keep its request and task IDs. A second invocation starts another job and can incur another charge.

## Query structured data with Alexandria

Use `anycap alexandria --help` for the call shape. Select one provider (`cloro` or `dataforseo`) and one enabled tool, and pass a JSON object with that tool's exact parameter names as `--options`. Access depends on the configured data source.

```bash
anycap alexandria --provider dataforseo --capability keywords/search-volume \
  --options '{"keywords":["team workspace"],"location_code":2840,"language_code":"en"}' \
  | jq '.data.result[] | {keyword, search_volume}'

anycap alexandria --provider cloro --capability answers/chatgpt \
  --options '{"prompt":"Which tools help remote teams?","country":"US","include":{"searchQueries":true}}' \
  | jq '.data.result | {text, sources, searchQueries}'
```

The CLI returns the projected answer, reference table, or SEO rows in `.data.result`. A null search volume means the value is unavailable. For AI answers, the sources describe that specific response; one response cannot establish a recommendation rate.

For all Cloro and DataForSEO tools, the server submits one asynchronous job and polls for the result. Allow up to five minutes. The CLI waits for the final result. If a call times out, keep its request and task IDs and avoid resubmitting automatically.

For competitor keyword research and site audits, use the [AnyCap SEO Research skill](https://github.com/anycap-ai/anycap/blob/main/skills/anycap-seo-research/SKILL.md). Its helper can plan queries, run explicitly requested lookups, or compare saved Alexandria responses offline.
