import { readFile, readdir, stat } from 'node:fs/promises';
import { extname, join, relative, resolve, sep } from 'node:path';
import { isRedirectingHubLink } from './redirects.mjs';
import { contentDates } from './sitemap-lastmod.mjs';

const dist = resolve('dist');
const canonicalOrigin = 'https://docs.anycap.ai';
const expectedIndexablePages = 30;
const errors = [];

async function walk(directory) {
  const entries = await readdir(directory, { withFileTypes: true });
  const files = [];
  for (const entry of entries) {
    const path = join(directory, entry.name);
    if (entry.isDirectory()) files.push(...(await walk(path)));
    if (entry.isFile()) files.push(path);
  }
  return files;
}

function hasTag(html, tag, attributes) {
  const openingTags = html.match(new RegExp(`<${tag}\\b[^>]*>`, 'gi')) ?? [];
  return openingTags.some((openingTag) =>
    Object.entries(attributes).every(([name, value]) => {
      const match = openingTag.match(new RegExp(`\\b${name}=["']([^"']*)["']`, 'i'));
      return match && (value instanceof RegExp ? value.test(match[1]) : match[1] === value);
    })
  );
}

async function pathExists(path) {
  try {
    await stat(path);
    return true;
  } catch {
    return false;
  }
}

const anchors = new Map();

async function internalTargetExists(url) {
  if (url.origin !== canonicalOrigin) return true;
  const pathname = decodeURIComponent(url.pathname);
  if (anchors.has(pathname)) {
    return !url.hash || anchors.get(pathname).has(decodeURIComponent(url.hash.slice(1)));
  }
  const target = join(dist, pathname.replace(/^\//, ''));
  return (
    (await pathExists(target)) ||
    (await pathExists(join(target, 'index.html'))) ||
    (extname(target) === '' && (await pathExists(`${target}.html`)))
  );
}

const allFiles = await walk(dist);
const htmlFiles = allFiles.filter((file) => file.endsWith('.html'));
const indexablePages = htmlFiles.filter((file) => relative(dist, file) !== '404.html');
const canonicals = new Set();
const links = [];

for (const file of htmlFiles) {
  const name = relative(dist, file).split(sep).join('/');
  const html = await readFile(file, 'utf8');
  const route = '/' + name.replace(/index\.html$/, '');
  anchors.set(route, new Set([...html.matchAll(/\sid=["']([^"']+)["']/gi)].map((match) => match[1])));

  if (!/<title>[^<]+<\/title>/i.test(html)) errors.push(`${name}: missing title`);

  if (name !== '404.html') {
    if (!hasTag(html, 'meta', { name: 'description', content: /\S/ })) {
      errors.push(`${name}: missing meta description`);
    }
    if (!hasTag(html, 'meta', { property: 'og:image', content: /^https:\/\/docs\.anycap\.ai\// })) {
      errors.push(`${name}: missing absolute Open Graph image`);
    }
    const canonical = html.match(/<link\b[^>]*rel=["']canonical["'][^>]*href=["']([^"']+)["'][^>]*>/i)?.[1];
    if (canonical !== canonicalOrigin + route) {
      errors.push(`${name}: expected a self-canonical for ${route}, got ${canonical ?? 'none'}`);
    } else if (canonicals.has(canonical)) {
      errors.push(`${name}: duplicate canonical URL ${canonical}`);
    } else {
      canonicals.add(canonical);
    }

    const h1Count = (html.match(/<h1\b/gi) ?? []).length;
    if (h1Count !== 1) errors.push(`${name}: expected one h1, found ${h1Count}`);

    const schemaBlocks = [
      ...html.matchAll(/<script\b[^>]*type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi),
    ];
    if (schemaBlocks.length === 0) errors.push(`${name}: missing JSON-LD`);
    for (const [, schema] of schemaBlocks) {
      try {
        JSON.parse(schema);
      } catch (error) {
        errors.push(`${name}: invalid JSON-LD (${error.message})`);
      }
    }
  }

  for (const image of html.match(/<img\b[^>]*>/gi) ?? []) {
    if (!/\balt=["'][^"']*["']/i.test(image)) errors.push(`${name}: image is missing alt text`);
  }

  for (const match of html.matchAll(/<a\b[^>]*href=["']([^"']+)["'][^>]*>/gi)) {
    const href = match[1];
    if (/^(mailto:|tel:|javascript:)/i.test(href)) continue;
    links.push({ source: route, href });
  }
}

const requiredArtifacts = [
  '404.html',
  '_headers',
  '_redirects',
  'assets/social-card.png',
  'llms.txt',
  'robots.txt',
  'sitemap-index.xml',
  'site.webmanifest',
];
for (const artifact of requiredArtifacts) {
  if (!(await pathExists(join(dist, artifact)))) errors.push(`missing release artifact: ${artifact}`);
}

const llms = await readFile(join(dist, 'llms.txt'), 'utf8');
const llmsUrls = new Set([...llms.matchAll(/\]\((https?:\/\/[^)]+)\)/g)].map((match) => match[1]));
for (const href of llmsUrls) links.push({ source: '/llms.txt', href });
for (const canonical of canonicals) {
  if (!llmsUrls.has(canonical)) errors.push(`llms.txt is missing ${canonical}`);
}
for (const { source, href } of links) {
  const url = new URL(href, new URL(source, canonicalOrigin));
  if (isRedirectingHubLink(url)) errors.push(`${source}: remove the trailing slash from main-site hub link ${href}`);
  if (!(await internalTargetExists(url))) errors.push(`${source}: broken internal link ${href}`);
}

const redirects = await readFile(join(dist, '_redirects'), 'utf8');
const requiredRedirects = [
  '/capabilities/music /capabilities/audio/ 301',
  '/capabilities/music/ /capabilities/audio/ 301',
  '/capabilities/models https://anycap.ai/models 301',
  '/capabilities/models/ https://anycap.ai/models 301',
];
for (const redirect of requiredRedirects) {
  if (!redirects.includes(redirect)) {
    errors.push(`_redirects is missing required legacy Docs redirect: ${redirect}`);
  }
}

const robots = await readFile(join(dist, 'robots.txt'), 'utf8');
if (!robots.includes(`${canonicalOrigin}/sitemap-index.xml`)) {
  errors.push('robots.txt does not reference the canonical sitemap');
}

const sitemapFiles = allFiles.filter((file) => /^sitemap-\d+\.xml$/.test(relative(dist, file)));
const sitemap = (await Promise.all(sitemapFiles.map((file) => readFile(file, 'utf8')))).join('\n');
const dates = contentDates();
const locations = new Set();
for (const [, entry] of sitemap.matchAll(/<url>([\s\S]*?)<\/url>/g)) {
  const loc = entry.match(/<loc>([^<]+)<\/loc>/)?.[1];
  if (!canonicals.has(loc) || locations.has(loc)) {
    errors.push(`Unexpected or duplicate sitemap URL: ${loc}`);
    continue;
  }
  locations.add(loc);
  const expected = dates.get(new URL(loc).pathname);
  const lastmod = entry.match(/<lastmod>([^<]+)<\/lastmod>/)?.[1];
  if ((process.env.CI && !expected) || lastmod !== expected) {
    errors.push(`Invalid sitemap lastmod for ${loc}: expected ${expected}, got ${lastmod}`);
  }
}
for (const canonical of canonicals) {
  if (!locations.has(canonical)) errors.push(`sitemap is missing ${canonical}`);
}

for (const [, path] of redirects.matchAll(/^(\S+)\s+\S+\s+30[18]$/gm)) {
  if (anchors.has(path) || sitemap.includes(`<loc>${canonicalOrigin}${path}</loc>`)) {
    errors.push(`${path}: redirect source must not be an indexable page`);
  }
}

if (indexablePages.length !== expectedIndexablePages) {
  errors.push(
    `expected ${expectedIndexablePages} indexable pages, found ${indexablePages.length}; update the invariant intentionally when adding or removing content`
  );
}
if (canonicals.size !== indexablePages.length) {
  errors.push(`canonical count ${canonicals.size} does not match indexable page count ${indexablePages.length}`);
}

if (errors.length > 0) {
  console.error(errors.join('\n'));
  process.exitCode = 1;
} else {
  console.log(
    `SEO audit passed: ${indexablePages.length} indexable pages, ${htmlFiles.length} HTML files, and ${requiredArtifacts.length} release artifacts.`
  );
}
