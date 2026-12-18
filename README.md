# AnyCap

[![npm](https://img.shields.io/npm/v/@anycap/cli?color=cb3837&logo=npm)](https://www.npmjs.com/package/@anycap/cli)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/anycap-ai/anycap?style=social)](https://github.com/anycap-ai/anycap)
[![Skills directory](https://img.shields.io/badge/skills.sh-anycap-6f42c1)](https://skills.sh/anycap-ai/anycap)

> **The capability runtime for AI agents.**
>
> Give coding agents a single CLI, Agent Skill, and local MCP server for creating media,
> understanding files, researching the live web, and delivering results people can use.

![AnyCap — the capability runtime for AI agents](assets/hero.png)

## Start here

Give this to [Claude Code](https://anycap.ai/for/claude-code), [Codex](https://anycap.ai/for/codex), [Cursor](https://anycap.ai/for/cursor), or another agent that can run shell commands:

```text
Read https://raw.githubusercontent.com/anycap-ai/anycap/main/llms.txt and follow its
instructions to install and configure AnyCap.
```

If your agent cannot read the instructions, run the commands below or
[choose an installer and check your PATH](https://docs.anycap.ai/getting-started/install/).
Follow the [Quickstart](https://docs.anycap.ai/getting-started/) to verify your first result.

```bash
# Install the CLI (macOS, Linux, or Windows through Git Bash)
curl -fsSL https://anycap.ai/install.sh | sh

# Install the AnyCap Agent Skill
npx -y skills add anycap-ai/anycap -s '*' -g -y

# Authenticate once, then confirm the runtime is ready
anycap login
anycap status
```

The binary installer is the recommended path. If your environment already uses Node.js,
you can instead run `npm install -g @anycap/cli`. Platform binaries are also available
from [GitHub Releases](https://github.com/anycap-ai/anycap/releases).

## Choose an integration

| Integration | Use it when | Entry point |
| --- | --- | --- |
| **Agent Skill** | You want an agent to choose the right workflow from a natural-language request. | [Install and verify the skill](https://docs.anycap.ai/getting-started/agent-skill/) · [Source](skills/anycap-cli/SKILL.md) |
| **Agent plugin** | You want to install the complete Skills collection through Claude Code or Codex. | [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) / [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) |
| **Local stdio MCP** | Your agent host needs typed tool discovery. | [Configure your host](https://docs.anycap.ai/getting-started/mcp/#configure-a-host) |
| **CLI** | You want shell automation or direct control. | [Find a command](https://docs.anycap.ai/reference/cli/#command-groups) |

All integrations use the same installed runtime and authentication state. The Skills and
MCP server can be used together.

### Install as an agent plugin

The repository declares the complete `skills/` tree as both a Claude Code plugin and a
Codex plugin. Both hosts use the marketplace in `.claude-plugin/marketplace.json`; the
Codex metadata in `.codex-plugin/plugin.json` points at the same shared Skills collection.

In Claude Code, add the marketplace and install the plugin:

```text
/plugin marketplace add anycap-ai/anycap
/plugin install anycap@anycap
```

From a shell with Codex installed, run:

```bash
codex plugin marketplace add anycap-ai/anycap
codex plugin add anycap@anycap
```

The plugin installs the Skills collection only. Install the AnyCap CLI, run `anycap login`,
and verify `anycap status` before using those Skills.

### Connect through MCP

First confirm that the installed CLI exposes the server:

```bash
anycap mcp --help
```

For Codex, add the local server definition:

```bash
codex mcp add anycap -- anycap mcp
```

For a generic stdio MCP client, configure `anycap mcp`. Add a narrowly scoped
`--allow-root` only when the server needs to access local media:

```json
{
  "mcpServers": {
    "anycap": {
      "type": "stdio",
      "command": "anycap",
      "args": ["mcp", "--allow-root", "/absolute/path/to/media"]
    }
  }
}
```

Do not commit personal absolute paths into shared project configuration. Read the
[MCP setup guide](https://docs.anycap.ai/getting-started/mcp/) and
[security guide](https://docs.anycap.ai/reference/security/) before granting local
file access.

## What agents can do

| Area | Examples |
| --- | --- |
| **Create** | Generate and edit [images](https://anycap.ai/capabilities/image-generation), generate [video](https://anycap.ai/capabilities/video-generation), compose [music](https://anycap.ai/capabilities/music-generation), and create audio scenes. |
| **Understand** | Read screenshots, compare [images](https://anycap.ai/capabilities/image-understanding), summarize [video](https://anycap.ai/capabilities/video-analysis), and transcribe or analyze [audio](https://anycap.ai/capabilities/audio-understanding). |
| **Research** | [Search web pages, news and images](https://anycap.ai/capabilities/web-search), [map a site or collect pages](https://anycap.ai/capabilities/web-crawl), and [compare keywords or audit a site](skills/anycap-seo-research/SKILL.md). [CLI examples](skills/anycap-cli/references/search.md) |
| **Collaborate** | Gather visual annotations and work with shared drawing surfaces. |
| **Deliver** | [Upload and share files](https://anycap.ai/capabilities/drive), publish static sites, and create project snapshots. |

For a first end-to-end workflow, see [generate and share an image](https://docs.anycap.ai/guides/generate-and-share-image/).
Other task-oriented guides cover [image-to-video](https://docs.anycap.ai/guides/image-to-video/),
[human feedback](https://docs.anycap.ai/guides/human-feedback/),
[web research](https://docs.anycap.ai/guides/web-research/), and
[static-site publishing](https://docs.anycap.ai/guides/publish-site/).

## Discover live capabilities

<!-- anycap-models:start -->
Browse [44 models](https://anycap.ai/models) in the public catalog. Check your account’s available models with the commands below.

<details>
<summary>Image (18)</summary>

Run `anycap image models` to check availability. Entries are ordered by date added, newest first.

| Model | CLI ID | Modes |
| --- | --- | --- |
| [Nano Banana 3](https://anycap.ai/capabilities/image-generation) | `nano-banana-3` | text-to-image, image-to-image, multi-reference |
| [GPT Image 2.6 Flare](https://anycap.ai/capabilities/image-generation) | `gpt-image-2.6-flare` | text-to-image, image-to-image |
| [GPT Image 2.6 Sunburst](https://anycap.ai/capabilities/image-generation) | `gpt-image-2.6-sunburst` | text-to-image, image-to-image |
| [Seedream 5.5](https://anycap.ai/capabilities/image-generation) | `seedream-5.5` | text-to-image, image-to-image |
| [Seedream 5.5 Multi-Reference](https://anycap.ai/capabilities/image-generation) | `seedream-5.5-multi-ref` | image-to-image |
| [GPT Image 2.5 Flare](https://anycap.ai/models/gpt-image-2-5) | `gpt-image-2.5-flare` | text-to-image, image-to-image |
| [GPT Image 2.5 Sunburst](https://anycap.ai/models/gpt-image-2-5) | `gpt-image-2.5-sunburst` | text-to-image, image-to-image |
| [Nano Banana 2.1](https://anycap.ai/capabilities/image-generation) | `nano-banana-2.1` | text-to-image, image-to-image |
| [Seedream 5 Pro](https://anycap.ai/capabilities/image-generation) | `seedream-5-pro` | text-to-image, image-to-image |
| [Seedream 5 Pro Multi-Reference](https://anycap.ai/capabilities/image-generation) | `seedream-5-pro-multi-ref` | image-to-image |
| [Nano Banana 2 Lite](https://anycap.ai/capabilities/image-generation) | `nano-banana-lite` | text-to-image, image-to-image |
| [FLUX.1 Kontext Max](https://anycap.ai/models/flux-kontext-max) | `flux-kontext-max` | text-to-image, image-to-image |
| [GPT Image 2](https://anycap.ai/models/gpt-image-2) | `gpt-image-2` | text-to-image, image-to-image |
| [Qwen Image](https://anycap.ai/models/qwen-image) | `qwen-image` | text-to-image, image-to-image |
| [Nano Banana 2](https://anycap.ai/models/nano-banana-2) | `nano-banana-2` | text-to-image, image-to-image |
| [Nano Banana Pro](https://anycap.ai/models/nano-banana-pro) | `nano-banana-pro` | text-to-image, image-to-image |
| [Seedream 4.5](https://anycap.ai/models/seedream-4-5) | `seedream-4.5` | text-to-image, image-to-image |
| [Seedream 5](https://anycap.ai/models/seedream-5) | `seedream-5` | text-to-image, image-to-image |

</details>

<details>
<summary>Video (19)</summary>

Run `anycap video models` to check availability. Entries are ordered by date added, newest first.

| Model | CLI ID | Modes |
| --- | --- | --- |
| [Kling 4.5 Preview](https://anycap.ai/capabilities/video-generation) | `kling-4.5-preview` | text-to-video, image-to-video, first-last-frame-to-video |
| [HappyWan](https://anycap.ai/capabilities/video-generation) | `happywan` | text-to-video, image-to-video, first-last-frame-to-video, multi-modal-reference, edit-video |
| [HappyWan Prime](https://anycap.ai/capabilities/video-generation) | `happywan-prime` | text-to-video, image-to-video, first-last-frame-to-video, multi-modal-reference, edit-video |
| [Seedance 2.5 Flash](https://anycap.ai/capabilities/video-generation) | `seedance-2.5-flash` | text-to-video, image-to-video, first-last-frame-to-video, multi-modal-reference, edit-video |
| [Kling 4.0](https://anycap.ai/capabilities/video-generation) | `kling-4.0` | text-to-video, image-to-video, first-last-frame-to-video, multi-modal-reference, edit-video |
| [MiniMax H3 Max](https://anycap.ai/capabilities/video-generation) | `minimax-h3-max` | text-to-video, image-to-video, first-last-frame-to-video |
| [Seedance 2.5](https://anycap.ai/models/seedance-2-5) | `seedance-2.5` | text-to-video, image-to-video, first-last-frame-to-video, multi-modal-reference, edit-video |
| [MiniMax H3](https://anycap.ai/models/minimax-h3) | `minimax-h3` | text-to-video, image-to-video, multi-modal-reference |
| [Kling 3.0 Motion Control](https://anycap.ai/models/kling-3-motion-control) | `kling-3-motion-control` | motion-control |
| [Seedance 2.0 Mini](https://anycap.ai/capabilities/video-generation) | `seedance-2-mini` | text-to-video, image-to-video, first-last-frame-to-video, multi-modal-reference, edit-video |
| [Gemini Omni Flash Preview](https://anycap.ai/models/gemini-omni-flash-preview) | `gemini-omni-flash-preview` | edit-video |
| [Kling 3.0 Omni](https://anycap.ai/capabilities/video-generation) | `kling-3.0-omni` | text-to-video, image-to-video, multi-shot-video |
| [Hailuo 2.3](https://anycap.ai/models/hailuo-2-3) | `hailuo-2.3` | text-to-video, image-to-video |
| [Kling O1](https://anycap.ai/models/kling-o1) | `kling-o1` | image-to-video |
| [Seedance 2.0](https://anycap.ai/models/seedance-2) | `seedance-2` | text-to-video, image-to-video, first-last-frame-to-video, multi-modal-reference, edit-video |
| [Seedance 2.0 Fast](https://anycap.ai/models/seedance-2-fast) | `seedance-2-fast` | text-to-video, image-to-video, multi-modal-reference |
| [Veo 3.1 Fast](https://anycap.ai/models/veo-3-1-fast) | `veo-3.1-fast` | text-to-video, image-to-video |
| [Kling 3.0](https://anycap.ai/models/kling-3-0) | `kling-3.0` | text-to-video, image-to-video, first-last-frame-to-video, multi-shot-video |
| [Veo 3.1](https://anycap.ai/models/veo-3-1) | `veo-3.1` | text-to-video, image-to-video |

</details>

<details>
<summary>Music (5)</summary>

Run `anycap music models` to check availability. Entries are ordered by date added, newest first.

| Model | CLI ID | Modes |
| --- | --- | --- |
| [Suno V6](https://anycap.ai/models/suno-v6) | `suno-v6` | text-to-music |
| [Mureka V8](https://anycap.ai/models/mureka-v8) | `mureka-v8` | text-to-music |
| [Suno V5.5](https://anycap.ai/models/suno-v5-5) | `suno-v5.5` | text-to-music |
| [ElevenLabs Music](https://anycap.ai/models/elevenlabs-music) | `elevanlabs-music` | text-to-music |
| [Suno V5](https://anycap.ai/models/suno-v5) | `suno-v5` | text-to-music |

</details>

<details>
<summary>Audio (2)</summary>

Run `anycap audio models` to check availability. Entries are ordered by date added, newest first.

| Model | CLI ID | Modes |
| --- | --- | --- |
| [Seed Audio 1.5](https://anycap.ai/capabilities/audio-generation) | `seed-audio-1.5` | text-to-audio, audio-to-audio, image-to-audio |
| [Doubao Seed Audio 1.0](https://anycap.ai/capabilities/audio-generation) | `doubao-seed-audio-1-0` | text-to-audio, audio-to-audio, image-to-audio |

</details>

<!-- anycap-models:end -->

Model availability and input schemas change. Query the installed CLI instead of copying
model IDs or parameters from an old example:

```bash
# List models available to your account
anycap image models
anycap video models
anycap music models

# Inspect the current modes and schema for a selected model
anycap image models <model-id>
anycap image models <model-id> schema --mode <mode>
```

Run `anycap --help` at any level to inspect commands and options:

```bash
anycap --help
anycap image --help
anycap image generate --help
```

## Documentation and support

- [Documentation](https://docs.anycap.ai/) — quickstart, capability guides, and reference material.
- [CLI reference](https://docs.anycap.ai/reference/cli/) — command groups, output conventions, and discovery.
- [MCP tool reference](https://docs.anycap.ai/reference/mcp-tools/) — current tools and read/write boundaries.
- [Authentication and configuration](https://docs.anycap.ai/getting-started/authentication/) — interactive, headless, and API-key workflows.
- [Troubleshooting](https://docs.anycap.ai/getting-started/troubleshooting/) — installation and runtime diagnostics.
- [`llms.txt`](llms.txt) — concise installation and usage instructions for agents.
- [Skills directory](https://skills.sh/anycap-ai/anycap) — install the Agent Skills collection.

## Updating

The CLI checks for updates during normal use. Update it explicitly when needed:

```bash
anycap update
npx -y skills update
anycap status
```

## License

[MIT](LICENSE)
