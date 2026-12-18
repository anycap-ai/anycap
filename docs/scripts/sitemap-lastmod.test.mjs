import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { pathToFileURL } from 'node:url';
import { contentDates } from './sitemap-lastmod.mjs';

test('dates follow page sources and their catalog, never the build or a shallow checkout', (t) => {
  const root = mkdtempSync(join(tmpdir(), 'docs-dates-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const repo = join(root, 'site');
  const content = join(repo, 'src/content/docs');
  mkdirSync(join(content, 'capabilities'), { recursive: true });
  mkdirSync(join(repo, 'src/components'), { recursive: true });
  const git = (...args) => execFileSync('git', args, { cwd: repo, stdio: 'pipe' });
  git('init', '-q');
  const commit = (date) => {
    git('add', '.');
    execFileSync('git', ['-c', 'user.name=Test', '-c', 'user.email=test@example.org',
      'commit', '-q', '--no-gpg-sign', '-m', 'test edit'], {
      cwd: repo, env: { ...process.env, GIT_COMMITTER_DATE: date },
    });
  };

  const original = '2025-01-01T00:00:00.000Z';
  const updated = '2025-01-02T00:00:00.000Z';
  writeFileSync(join(content, 'index.mdx'), 'Home');
  writeFileSync(join(content, 'capabilities/index.md'), 'Overview');
  writeFileSync(join(content, 'capabilities/image.mdx'), "import LiveModelCatalog from '../../../components/LiveModelCatalog.astro';");
  commit(original);
  writeFileSync(join(repo, 'src/components/LiveModelCatalog.astro'), 'Models');
  commit(updated);
  writeFileSync(join(repo, 'README.md'), 'Unrelated');
  commit('2025-01-03T00:00:00.000Z');
  writeFileSync(join(content, 'draft.md'), 'Uncommitted');
  assert.deepEqual(contentDates(repo), new Map([
    ['/', original],
    ['/capabilities/', original],
    ['/capabilities/image/', updated],
  ]));

  const shallow = join(root, 'shallow');
  git('clone', '--depth=1', pathToFileURL(repo).href, shallow);
  assert.equal(contentDates(shallow).size, 0);
});
