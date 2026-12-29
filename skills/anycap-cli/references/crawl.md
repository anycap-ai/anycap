# Read a page or explore a site

Use `anycap crawl` for a known page, `anycap map` to discover URLs, or `anycap site-crawl` to follow links and collect Markdown. For topic search and structured data, see [search.md](search.md).

## Read a single page

```bash
anycap crawl https://example.com | jq -r '.data.markdown'
anycap crawl https://example.com --formats markdown,links | jq '.data | {title, status_code, links}'
anycap scrape https://go.dev/doc/ --formats html --include-tag main --exclude-tag nav
```

`scrape` is an alias for `crawl`. Both read one page. The default keeps the main content. Set `--only-main-content=false` to include navigation and other page elements. For a dynamically rendered page, try `--wait-for 1500` to wait 1.5 seconds or `--mobile` to use a mobile viewport.

Use `--formats` to select fields. Include `markdown` explicitly if you need it alongside other formats. The `rawHtml` format returns `.data.raw_html`. Both screenshot formats use `.data.screenshot`. Check `anycap crawl --help` for the available options.

Inspect `.data.status_code` when present. A target page can return a 403 or 404 document even when the reading operation succeeds.

## Find links before reading pages

```bash
anycap map https://go.dev --query docs --max-results 5 | jq -r '.data.links[].url'
anycap map https://go.dev --sitemap only --max-results 20 --include-subdomains=false
```

`--query` ranks the links by relevance. Results can include a title and description. A successful lookup with no matches returns an empty array. Specify `--max-results` to keep the response small.

## Collect a bounded set of pages

```bash
anycap site-crawl https://go.dev/doc/ --max-pages 2 --max-discovery-depth 1 \
  --include-path '^/doc/' --exclude-path '^/doc/archive/' \
  | jq '.data | {completed, total, pages: [.pages[] | {url, title, markdown}]}'
```

Start with a small `--max-pages` budget. The default is one page and the maximum is 100. Path filters are repeatable. Both `map` and `site-crawl` accept `--sitemap include|skip|only`, `--include-subdomains` and `--ignore-query-parameters`.

The command waits while the server polls a single upstream job. Read `.data.pages` for the documents and `.data.completed` and `.data.total` for progress counts. The number of usable documents can differ from those counts. If the job times out, keep its request and task IDs. A second invocation starts another job and can incur another charge.

Single-page reads, maps and site crawls start at 1 credit. Check `.data.credit_cost` for the final charge and `.request_id` to identify the call.
