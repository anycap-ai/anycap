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

Use [`ANYCAP_CONFIG_DIR`](/reference/environment-variables/#isolated-config-example) when the home directory is read-only, ephemeral, or intentionally isolated:

```bash
export ANYCAP_CONFIG_DIR=./.anycap
anycap status
```

Relative paths are resolved to absolute paths. The directory contains CLI state, credentials or keyring fallback data, and update markers. Do not commit it.

## Endpoint override

The CLI checks `--endpoint` first, then [`ANYCAP_API_ENDPOINT`](/reference/environment-variables/), then the saved `endpoint`. It uses the production API when none is set.

For example, a CI runner can override a saved endpoint for one process. Replace the example hosts with trusted servers before running these commands.

```bash
anycap config set endpoint https://team.example
ANYCAP_API_ENDPOINT=https://ci.example anycap status
ANYCAP_API_ENDPOINT=https://ci.example anycap --endpoint https://test.example status
```

The first status check uses `ci.example`. The second uses `test.example`. Neither changes the saved value. Run `anycap config unset endpoint` to remove the saved override.

## Machine-readable output

[CLI results](/reference/output/) can be redirected to a file or piped into `jq`. Keep MCP stdout free of banners or other non-protocol output.
