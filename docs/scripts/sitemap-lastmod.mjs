import { execFileSync } from 'node:child_process';
import { readFileSync, readdirSync } from 'node:fs';
import { join, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const docsRoot = fileURLToPath(new URL('../', import.meta.url));

// Only content edits should change a page's date. A shallow checkout would
// report the checkout commit for files whose last edit is outside its history.
export function contentDates(root = docsRoot) {
  const dates = new Map();
  const git = (...args) =>
    execFileSync('git', args, { cwd: root, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
  try {
    if (git('rev-parse', '--is-shallow-repository') !== 'false') return dates;
  } catch {
    // Source archives can still be built without inventing dates.
    return dates;
  }

  const content = 'src/content/docs';
  for (const file of readdirSync(join(root, content), { recursive: true })) {
    if (!/\.mdx?$/.test(file)) continue;
    const path = file.split(sep).join('/');
    const route = '/' + path.replace(/(^|\/)index\.mdx?$/, '$1').replace(/\.mdx?$/, '/');
    const source = content + '/' + path;
    const inputs = [source];
    if (readFileSync(join(root, source), 'utf8').includes('import LiveModelCatalog ')) {
      inputs.push('src/components/LiveModelCatalog.astro');
    }
    const date = git('log', '-1', '--format=%cI', '--', ...inputs);
    if (date) dates.set(route, new Date(date).toISOString());
  }
  return dates;
}
