---
title: Configure the CLI
description: Manage the AnyCap endpoint, update behavior, feedback, config directory, and environment overrides.
---

## Configuration file

AnyCap stores configuration under `~/.anycap/config.toml` by default.

```bash
anycap config keys
anycap config show
anycap config get auto_update
```

To change a setting, use `anycap config set` with a key and value, for example `anycap config set auto_update false`. Run `anycap config unset auto_update` to restore the default.

## Common settings

| Key | Purpose | Default |
| --- | --- | --- |
| `endpoint` | AnyCap server URL | AnyCap production API |
| `auto_update` | Check CLI updates on launch | `true` |
| `feedback` | Enable direct feedback commands | `true` |

## Custom config directory

Use `ANYCAP_CONFIG_DIR` when the home directory is read-only, ephemeral, or intentionally isolated:

```bash
export ANYCAP_CONFIG_DIR=./.anycap
anycap status
```

Relative paths are resolved to absolute paths. The directory contains CLI state, credentials or keyring fallback data, and update markers. Do not commit it.

## Endpoint override

Set the endpoint for one command:

```bash
anycap --endpoint https://example.internal status
```

Or persist it:

```bash
anycap config set endpoint https://example.internal
```

## Machine-readable output

[CLI results](/reference/output/) can be redirected to a file or piped into `jq`. Keep MCP stdout free of banners or other non-protocol output.
