# Check an existing site through AnyCap

Pick the relevant checks below. A single known URL usually needs just one page read. Reuse saved responses, source files and first-party data when they answer the question. The examples illustrate independent requests against public pages. Substitute the intended host, language, paths and query. Each live command can incur charges.

## Choose a source

**Read a known page.** AnyCap `crawl` (alias `scrape`) is a single [Firecrawl Scrape](https://docs.firecrawl.dev/features/scrape) request. For a technical check include the HTML and navigation on the first read. A content-only check can use `--formats markdown,links`.

```bash
anycap crawl https://go.dev/doc/ --formats markdown,rawHtml,links --only-main-content=false
```

Check the envelope's `status` and the page's `data.status_code` separately. Record the requested URL, returned `data.url`, title, visible text and links. A successful fetch can contain an error page, login wall or challenge. Flag incomplete renders. Inspect `data.raw_html` for canonical, robots directives, title, description, headings, language alternates, structured data and internal anchors as relevant. Markdown may omit all head tags. Verify response headers, the redirect chain, robots.txt and rendered behavior separately if the evidence requires it. Mark unavailable evidence as unknown.

**Find an existing page for a query.** [Map](https://docs.firecrawl.dev/features/map) returns candidate links. With `--query`, relevance influences order.

```bash
anycap map https://go.dev --query documentation --max-results 3 --include-subdomains=false
```

Inspect `data.links[].url` and any titles or descriptions. Compare against actual sitemaps, known routes, analytics or Search Console when available. Discovery can miss URLs. An omitted page alone cannot establish a content gap, an orphan page or exclusion from Google's index. Use `--sitemap only` for sitemap-based discovery and `--sitemap skip` to exclude sitemap discovery. Retain query parameters that select distinct content.

**Compare templates or follow a path.** For a multi-page question, scope [Crawl](https://docs.firecrawl.dev/features/crawl) to a path and explicitly bound page count and depth. Adjust the sample to the budget. Use `--sitemap skip` here to study links from the starting page.

```bash
anycap site-crawl https://go.dev/doc/ --max-pages 2 --max-discovery-depth 1 --sitemap skip --include-path '^/doc/'
```

AnyCap waits for the result. Inspect `data.completed`, `data.total` and the URL, title, status code and Markdown of each returned page in `data.pages`. Report counts as job progress and a bounded sample. For head tags, inspect a representative page using the single-page command if needed.

**Check search intent.** Use [Search](https://docs.firecrawl.dev/features/search) for discovery where competitors or intent are unclear.

```bash
anycap search --query "Go programming language documentation" --sources web --country US --max-results 1 --no-crawl
```

Inspect the titles, snippets and URLs in `data.results`. Verify the tasks users can perform on the pages. Order in this sample cannot establish a Google organic rank, keyword volume or traffic estimate. Use the comparison workflow in the parent skill when those metrics matter.

## Decide and report

1. For a visibility drop, compare equal, complete date windows in authorized first-party data if available. Separate brand terms, markets, devices and changed or retired URLs. Keep observed clicks and impressions separate from provider estimates. For Search Console URL Inspection, note the last crawl date and distinguish stored index data from a live eligibility check.
2. Prioritize a verified blocker shared by several pages. Check intended indexing behavior before proposing a change. If a page already serves the query, improve that page. If several pages serve it, check actual overlap before suggesting consolidation. Only suggest a new page for a distinct task the site can fulfill. Recheck recently changed pages after recrawl.
3. Return one row per important finding with URL, query or template, dated evidence, effect, confidence, recommended change and a way to verify it. State what was sampled, what could not be checked, and what could change the conclusion. Avoid numerical site scores without a defined method. Do not publish, redirect or remove pages as part of an audit.

Count reported `data.credit_cost` once per request. Missing cost is unknown. If a call times out or fails, preserve the response and available request, trace or task identifiers privately. Distinguish incomplete collection from a successful empty sample. Check prior task and billing state before any new submission. Never silently retry a billable job or substitute an unrelated metric.
