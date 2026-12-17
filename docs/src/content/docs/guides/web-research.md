---
title: Research the Web with Search, Crawl, and Alexandria
description: Build a focused AnyCap research workflow with result discovery, site maps, bounded crawling, structured data queries, and source-aware synthesis.
---

## 1. Narrow the search space

Start with structured results and skip full-page crawling while you classify sources:

```bash
anycap search \
  --query "MCP protocol release notes" \
  --no-crawl \
  --max-results 10 \
  | jq -r '.data.results[] | "\(.title) — \(.url)"'
```

Add `--include <domain>` for authoritative sources or `--time-range month` when recency matters. Exact dates (`--after`/`--before`), partial crawling (`--crawl-results`), and simultaneous include and exclude filters use a separate search backend, so omit `--sources`, `--category`, and `--country` for those queries.

## 2. Discover and collect within a site

When the source is a whole site rather than a single page, discover candidate URLs first:

```bash
anycap map https://example.com --query docs --max-results 20 \
  | jq -r '.data.links[].url'
```

Then collect a bounded set of Markdown pages. Keep the page budget small and filter by path:

```bash
anycap site-crawl https://example.com/docs/ \
  --max-pages 5 \
  --max-discovery-depth 1 \
  --include-path '^/docs/' \
  | jq '.data | {completed, total, pages: [.pages[] | {url, title, markdown}]}'
```

The default is one page and the maximum is 100. Both commands accept `--sitemap include|skip|only`, `--include-subdomains`, and `--ignore-query-parameters`. If the job times out, keep its request and task IDs; a second invocation starts another job and can incur another charge.

## 3. Read only the useful pages

```bash
anycap crawl https://example.com/relevant-page \
  | jq -r '.data.markdown' > source.md
```

Crawl known HTML pages; use a download tool for PDFs, images, archives, or other binary resources. `anycap scrape` is an alias for `anycap crawl`.

## 4. Query structured data when the question needs it

For AI answers, keyword data, or SEO rows from one Cloro or DataForSEO tool, use Alexandria:

```bash
anycap alexandria --provider dataforseo --capability keywords/search-volume \
  --options '{"keywords":["team workspace"],"location_code":2840,"language_code":"en"}' \
  | jq '.data.result[] | {keyword, search_volume}'
```

Alexandria queries run as one asynchronous job and can take up to five minutes. Read `.data.result` and `.data.credit_cost`. For repeatable competitor comparisons and site audits, use the [AnyCap SEO Research skill](https://github.com/anycap-ai/anycap/blob/main/skills/anycap-seo-research/SKILL.md).

## 5. Use grounded search for synthesis

When the task needs an answer across multiple current sources:

```bash
anycap search \
  --prompt "What changed in the latest MCP specification, and what affects local stdio servers?" \
  > grounded-answer.json
```

Inspect both the answer and its source mapping:

```bash
jq -r '.data.content' grounded-answer.json
jq -r '.data.search_metadata.sources[] | "\(.index). \(.title): \(.uri)"' grounded-answer.json
```

## 6. Preserve evidence

Record the query, retrieval date, URLs, relevant excerpts, and diagnostic `request_id`. Treat synthesized output as an aid to analysis, not a substitute for checking high-impact claims against primary sources.
