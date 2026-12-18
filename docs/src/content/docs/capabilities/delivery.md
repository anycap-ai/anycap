---
title: Drive Storage and Page Hosting
description: Share generated files with humans through AnyCap Drive or publish static sites through AnyCap Page.
---

## Choose a delivery method

| Need | Use |
| --- | --- |
| A human needs a file link | Drive |
| A human needs to browse a report or static app | Page |
| Another command needs a local file | Pass the local path directly |
| Another agent needs a recoverable project | [Snapshot](/capabilities/snapshots/) |

## Drive

```bash
anycap drive upload result.png &&
  anycap drive share --src-path /result.png --expires 7d
```

Read `data.url` from the share response. You can set a password with `--password` and revoke the link with `anycap drive unshare --src-path /result.png`. To share by file ID, follow the [image sharing guide](/guides/generate-and-share-image/).

For image, video, or audio commands, pass the local path directly. The CLI handles the upload.

## Page

Deploy a static directory and publish the first version:

```bash
anycap page deploy ./dist --name "Launch Report" --publish
```

Read `page_url` from the deploy response and confirm `published` is `true` before sending the URL. A published site can serve new versions at that address. A Drive share URL grants access to the shared file until expiry or revocation.

For restricted content, [set a site password before publishing](/guides/publish-site/#access-and-spa-settings) or [limit access to the file link](/reference/security/#share-links).

The CLI saves the site binding in `anycap.toml`:

```toml
[page]
site_id = "pg_aBcDeFg"
name = "Launch Report"
```

Subsequent releases need no site identifier:

```bash
anycap page deploy ./dist --publish
```

See [Publish a static site](/guides/publish-site/) for version history, rollback, password access, and SPA fallback. Use named targets only when one working directory intentionally manages multiple sites.
