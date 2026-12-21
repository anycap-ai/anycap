import assert from 'node:assert/strict';
import test from 'node:test';
import { isRedirectingHubLink, matchesRedirectLocation } from './redirects.mjs';

const source = 'https://docs.anycap.ai/capabilities/music/';
const destination = 'https://docs.anycap.ai/capabilities/audio/';

test('resolves root-relative and path-relative locations against the request URL', () => {
  assert.ok(matchesRedirectLocation(source, '/capabilities/audio/', destination));
  assert.ok(matchesRedirectLocation(source, '../audio/', destination));
});

test('accepts exact absolute destinations including redirects to the main site', () => {
  assert.ok(matchesRedirectLocation(source, destination, destination));
  const models = 'https://anycap.ai/models';
  assert.ok(matchesRedirectLocation('https://docs.anycap.ai/capabilities/models/', models, models));
});

test('rejects missing, blank and malformed locations without interrupting the audit', () => {
  for (const location of [null, '', '  ', 'https://[']) {
    assert.equal(matchesRedirectLocation(source, location, destination), false);
  }
});

test('checks the full destination including origin, path, query and fragment', () => {
  for (const location of [
    '//other.example/capabilities/audio/',
    'http://docs.anycap.ai/capabilities/audio/',
    '/capabilities/video/',
    '/capabilities/audio',
    '/capabilities/audio/?extra=1',
    '/capabilities/audio/#unexpected',
  ]) {
    assert.equal(matchesRedirectLocation(source, location, destination), false, location);
  }
});

test('flags redirects to main-site hubs without changing the Docs slash convention', () => {
  for (const hub of ['capabilities', 'for']) {
    const canonical = `https://anycap.ai/${hub}`;
    assert.ok(isRedirectingHubLink(new URL(`${canonical}/`)));
    assert.ok(isRedirectingHubLink(new URL(`${canonical}/?ref=docs#examples`)));
    assert.ok(!isRedirectingHubLink(new URL(`${canonical}?ref=docs#examples`)));
    assert.ok(!isRedirectingHubLink(new URL(`https://docs.anycap.ai/${hub}/`)));
  }
  assert.ok(!isRedirectingHubLink(new URL('https://anycap.ai/')));
});
