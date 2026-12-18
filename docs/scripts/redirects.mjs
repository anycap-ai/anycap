export function matchesRedirectLocation(source, location, destination) {
  if (!location?.trim()) return false;
  return URL.parse(location, source)?.href === destination;
}
