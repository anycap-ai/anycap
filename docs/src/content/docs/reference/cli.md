---
title: CLI Reference
description: Find AnyCap command groups, global flags, help, model schemas, output conventions, and links to working examples.
---

[Install the CLI](/getting-started/install/) if the shell cannot find `anycap`. Use [Quickstart](/getting-started/) to check your account and run a first generation.

## Syntax

```text
anycap [global-flags] <command> [subcommand] [flags]
```

Run help at any level to see what your installed version supports.

```bash
anycap --version
anycap --help
anycap image generate --help
anycap video tasks wait --help
```

## Global flags

| Flag | Description |
| --- | --- |
| `--endpoint <url>` | Override the AnyCap server endpoint |
| `--verbose` | Write debug diagnostics to stderr |
| `-v`, `--version` | Print the CLI version |
| `-h`, `--help` | Show command help |

Endpoint precedence is `--endpoint`, `ANYCAP_API_ENDPOINT`, configuration file, then the built-in production default.

## Command groups

| Task | Commands |
| --- | --- |
| [Images](/capabilities/image/) | `image models`, `image generate`, `image edit`, `image upscale` |
| [Video](/capabilities/video/) | `video models`, `video generate`, `video tasks get`, `video tasks wait` |
| [Music and audio](/capabilities/audio/) | `music models`, `music generate`, `audio models`, `audio generate` |
| [Media analysis](/capabilities/media-understanding/) | `actions image-read`, `actions video-read`, `actions audio-read` |
| [Web research](/capabilities/web/) | `search`, `crawl` (alias `scrape`), `map`, `site-crawl`, `alexandria`, `download` |
| [Social media](/capabilities/social/) | `social profile`, `social get`, `social list`, `social search` |
| [Collaboration](/capabilities/collaboration/) | `annotate`, `draw` |
| [Sharing and hosting](/capabilities/delivery/) | `drive`, `page`, [`snapshot`](/capabilities/snapshots/) |
| [Agent integrations](/getting-started/mcp/) | `mcp`, `connect`, `agent`, [`skill`](/getting-started/agent-skill/) |
| [Account](/getting-started/authentication/) | `login`, `logout`, `credentials`, `status` |
| [Configuration](/getting-started/configuration/) and maintenance | `config`, `update`, [`feedback`](/reference/feedback/), `completion`, `help` |

## Model discovery

```bash
anycap image models
anycap image models nano-banana-3
anycap image models nano-banana-3 schema --operation generate --mode text-to-image
```

See [Models and schemas](/reference/models/) to filter the catalog by mode and inspect the accepted parameters for a specific operation.

## Output streams

Capability commands write [JSON results](/reference/output/) to stdout. Progress and diagnostic events go to stderr. The `mcp` command reserves stdout for MCP protocol messages.

For a login check, save the two streams separately. Keep both files private.

```bash
anycap status > status.json 2> status.log
jq -r '.status' status.json
```

Read `status.json` for the result. Check `status.log` for diagnostics if the command fails. See [success and error examples](/reference/output/#interpret-a-result).

## Shell completion

```bash
anycap completion --help
```

Choose your shell and follow its installation instructions.
