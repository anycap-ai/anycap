export function matchesRedirectLocation(source, location, destination) {
  if (!location?.trim()) return false;
  return URL.parse(location, source)?.href === destination;
}

// Docs uses trailing slashes. The main site's two navigation hubs omit them.
export function isRedirectingHubLink(url) {
  return url.origin === 'https://anycap.ai' && ['/capabilities/', '/for/'].includes(url.pathname);
}
