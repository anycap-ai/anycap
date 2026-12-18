# AnyCap Documentation Site

The documentation site is an Astro Starlight static build deployed through Cloudflare Workers Static Assets.

## Local development

Run the root-level Make targets:

```bash
make docs-install
make docs-dev
```

Production checks and previews:

```bash
make docs-check
make docs-build
make docs-audit
make docs-production-seo
make docs-preview
make docs-worker-preview
```

Override local ports when needed:

```bash
DOCS_PORT=4400 make docs-preview
WORKER_PORT=8800 make docs-worker-preview
```

The canonical site URL is `https://docs.anycap.ai`.

`make docs-production-seo` builds and audits the site locally, then checks the
live sitemap URLs, robots.txt, canonical links, and legacy redirects.

## Deployment

`.github/workflows/docs.yml` validates pull requests and deploys `main` through the GitHub Environment named `docs`.

After Wrangler deploys, the **Verify production docs SEO** step runs
`make docs-production-seo` with `DOCS_USE_DEPLOYED_ARTIFACT=1` to compare
`docs.anycap.ai` against the same audited files that Wrangler published.
If a check fails, the step retries up to twice at 20-second intervals to allow
for Cloudflare propagation. A persistent failure marks the deployment job as
failed. The published site stays live.

Configure these environment-scoped GitHub secrets:

- `CLOUDFLARE_API_TOKEN`
- `CLOUDFLARE_ACCOUNT_ID`

The API token needs permission to edit Workers Scripts for the target account. `wrangler deploy` creates the `anycap-docs` Worker on the first deployment and updates it on later deployments.

## Bind the custom domain

After the first successful workflow run:

1. Open Cloudflare Dashboard.
2. Select **Workers & Pages**.
3. Open the `anycap-docs` Worker.
4. Open **Settings → Domains & Routes**.
5. Add the custom domain `docs.anycap.ai`.

No domain route is committed to `wrangler.jsonc`, so deployment does not require zone-level DNS permissions and cannot overwrite domain routing.

## Source layout

- `src/content/docs/` — documentation pages
- `src/styles/custom.css` — AnyCap visual system
- `src/components/Head.astro` — JSON-LD and shared metadata
- `public/` — robots, redirects, headers, manifest, and LLM discovery
- `wrangler.jsonc` — Worker Static Assets configuration
- `../Makefile` — local development, build, preview, and deployment shortcuts
- `../assets/hero.png` — repository-level artwork used to generate a 1200×630 social card during the build

## Content checks

Keep the sidebar in `astro.config.mjs` and the links in `public/llms.txt` aligned with the canonical pages. The build audit checks internal links and section IDs, verifies that each page appears in the sitemap and `llms.txt`, and flags pages that shadow permanent redirects. Test the live model lists with `make docs-worker-preview`, which serves the catalog endpoint locally.

## SEO baseline

The build includes canonical URLs, page descriptions, Open Graph and Twitter metadata, TechArticle/WebSite JSON-LD, sitemap generation, `robots.txt`, `llms.txt`, semantic Starlight layouts, Pagefind search, a custom 404 page, and permanent redirects for short legacy paths.
