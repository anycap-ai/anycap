# CLI Reference

Complete reference for AnyCap CLI commands, authentication methods, configuration, and global flags.

## Table of Contents

- [Global Flags](#global-flags)
- [Authentication](#authentication)
- [Configuration](#configuration)
- [Local stdio MCP](#local-stdio-mcp)
- [Connecting Feishu](#preferred-local-feishu-connection-flow)
- [Utility Commands](#utility-commands)
- [Advanced](#advanced)

## Global Flags

These flags apply to all commands:

| Flag | Description |
|------|-------------|
| `--endpoint <url>` | Override the server endpoint (default: `https://api.anycap.ai`) |
| `--verbose` | Enable verbose output (debug logs to stderr) |
| `-v, --version` | Print CLI version |

The endpoint is resolved with this precedence: `--endpoint` flag > `ANYCAP_API_ENDPOINT` env > config file > built-in default.

## Authentication

AnyCap supports three authentication methods. Choose based on your environment.

### Browser OAuth (default)

Interactive login via browser. Best for local development and first-time setup.

```bash
anycap login
```

Opens a browser window. After approval, credentials are stored in the system keychain (fallback: `~/.anycap/credentials`).

### Device Code (headless)

For SSH sessions, containers, or environments without a browser.

```bash
anycap login --headless
```

Prints a URL and code. Open the URL on any device, enter the code, and approve. The CLI polls until authentication completes.

For agent / toolcall environments where blocking stdout is hard to consume, use the nonblocking variant:

```bash
anycap login --headless --no-wait --json
```

This returns structured JSON including:

- `login_session_id`
- `verification_uri`
- `user_code`
- `expires_in`
- `interval`
- `poll_command`
- `next_action_hint`

After the human finishes browser login and confirms completion, resume with:

```bash
anycap login poll --session <login_session_id> --json --wait
```

In agent flows, prefer the returned `poll_command` directly. It already includes the real session ID.

### API Key (CI/CD)

For automated pipelines and non-interactive environments. Two options:

**Option A: Pipe key via stdin**

```bash
echo "$ANYCAP_API_KEY" | anycap login --with-token
```

**Option B: Set key directly**

```bash
anycap credentials set-key <api-key>
```

**Option C: Environment variable**

Set `ANYCAP_API_KEY` in your environment. The CLI reads it automatically without requiring `login`.

```bash
export ANYCAP_API_KEY=ak_live_...
anycap status  # authenticated
```

### Check Auth Status

```bash
anycap status
```

Returns server info and current authentication state as JSON.

### Logout

```bash
anycap logout
```

Removes stored credentials from keychain and file.

### Credential Management

```bash
# Show current credential status (type, expiry, source)
anycap credentials show

# Set an API key without going through OAuth
anycap credentials set-key <api-key>
```

## Configuration

Config file: `~/.anycap/config.toml`

### Available Keys

| Key | Type | Default | Env Override | Description |
|-----|------|---------|-------------|-------------|
| `endpoint` | string | `https://api.anycap.ai` | `ANYCAP_API_ENDPOINT` | Server endpoint URL |
| `auto_update` | bool | `true` | `ANYCAP_NO_UPDATE` (any value to disable) | Auto-update CLI from GitHub Releases |
| `feedback` | bool | `true` | -- | Enable the `feedback` command |

### Config Commands

```bash
# Show all config values and file path
anycap config show

# List all available keys as JSON (with types, defaults, descriptions)
anycap config keys

# Get a single value
anycap config get endpoint

# Set a value
anycap config set endpoint https://api.anycap.ai
anycap config set auto_update false
anycap config set feedback false

# Reset a value to default
anycap config unset endpoint
```

### Example Config File

```toml
# ~/.anycap/config.toml
endpoint = "https://api.anycap.ai"
auto_update = true
feedback = true
```

## Local stdio MCP

`anycap mcp` runs the MCP server inside the existing AnyCap CLI binary. It uses
the official Go SDK for protocol framing and tool lifecycle, then reuses the
CLI's authentication, HTTP client, recursive model-schema resolver, and bounded
uploader.

Verify that the installed version contains the command:

```bash
anycap mcp --help
```

### MCP host configuration

Use the installed binary directly:

```json
{
  "mcpServers": {
    "anycap": {
      "type": "stdio",
      "command": "anycap",
      "args": [
        "mcp",
        "--allow-root",
        "/absolute/path/to/media"
      ]
    }
  }
}
```

`--allow-root` is optional and repeatable. Each MCP host uses different config
file locations and wrapper fields, but the process command must resolve to
`anycap mcp`. The repository also prepares MCP Registry metadata in the existing
`@anycap/cli` package. Do not recommend an npm or Registry install until the
specific released version is verified to contain this command.

On Windows, Codex and other MCP hosts may advertise roots as file URIs such as
`file:///C:/Users/Alice/project`. AnyCap normalizes these to Windows drive paths
automatically. If the host advertises the directory containing the media, no
extra per-file approval or `--allow-root` argument is required. Otherwise,
configure an explicit root such as `--allow-root C:\Users\Alice\Pictures`.
This permission only authorizes local file reads below that directory; video
result polling happens inside the same tool call and requires no additional
Codex approval.

stdout belongs exclusively to MCP protocol traffic. Send process diagnostics
to stderr and do not insert shell wrappers that print banners to stdout.

### Authentication

CLI and MCP share one credential runtime. Precedence is `ANYCAP_API_KEY`, then
the environment-compatible OS keyring entry, then the owner-only credential
file. Credentials are reloaded on every tool call, so login completed while the
MCP process is running takes effect without restart.

For MCP-native device login:

1. Call `anycap_auth_status`.
2. If unauthenticated, call `anycap_login` and show its verification URL and
   user code to the human.
3. After the human confirms, call `anycap_login_poll` with the returned
   `login_session_id`. If the provider reports pending, retry according to the
   returned interval.
4. Call `anycap_status` to verify the account and server.

No authentication tool returns the raw credential. `anycap_logout` deletes
only persistent local credentials; it does not revoke a remote credential and
cannot remove an active `ANYCAP_API_KEY` environment value.

### Local media and one-call i2v

The seven media tools that accept files can receive HTTP(S) URLs, existing
AnyCap upload references, or local paths:

- `anycap_image_generate`, `anycap_image_edit`, `anycap_image_upscale`,
  `anycap_image_read`
- `anycap_video_generate`, `anycap_video_read`
- `anycap_audio_read`

Local access is limited to the union of repeatable `--allow-root` arguments,
the platform path-list in `ANYCAP_MCP_FILE_ROOTS`, and file roots advertised by
the MCP client. With no configured/client roots, the process working directory
is the fallback. If a client advertises roots but root discovery fails, access
fails closed. Canonical checks reject traversal, sibling-prefix confusion, and
symlink escape.

For one-call image-to-video, authorize the image directory in the host config,
then call:

```json
{
  "name": "anycap_video_generate",
  "arguments": {
    "model": "<model-id>",
    "mode": "image-to-video",
    "prompt": "Animate the subject with a slow camera push-in",
    "images": ["/absolute/path/to/media/reference.jpg"]
  }
}
```

The MCP server reads the exact selected model schema, finds local references
recursively, uploads authorized files, and sends only AnyCap upload references
to the generation API. It does not encode the image into a protocol frame or
expose local paths, storage keys, or presigned upload URLs in the result.

### Tool inventory

Check `tools/list` for the installed version and exact parameters.

| Group | Tools | What they do |
|---|---|---|
| Local auth (4) | `anycap_auth_status`, `anycap_login`, `anycap_login_poll`, `anycap_logout` | Inspect shared auth, complete device login, and clear persistent local credentials |
| Status/discovery (3) | `anycap_status`, `anycap_list_models`, `anycap_model_schema` | Check account/server state and discover current model contracts |
| Image (4) | `anycap_image_generate`, `anycap_image_edit`, `anycap_image_upscale`, `anycap_image_read` | Generate, edit, upscale, and understand images |
| Video (3) | `anycap_video_generate`, `anycap_video_task_get`, `anycap_video_read` | Submit and poll video generation or analyze a video |
| Music/audio (2) | `anycap_music_generate`, `anycap_audio_read` | Generate music and analyze/transcribe audio |
| Web (5) | `anycap_web_search`, `anycap_web_crawl`, `anycap_web_map`, `anycap_web_site_crawl`, `anycap_web_alexandria` | Search, read a single page, discover links, crawl multiple pages and query structured data |
| Drive read-only (3) | `anycap_drive_list`, `anycap_drive_get`, `anycap_drive_resolve_path` | List and resolve Drive nodes without mutation |
| Page read-only (3) | `anycap_page_list`, `anycap_page_get`, `anycap_page_versions` | Inspect Page sites and versions without mutation |

For `anycap_web_alexandria`, see [ScrapeCreators inputs, results and paging](scrapecreators.md) and [other Alexandria queries](search.md#alexandria-queries).

## Agent Commands

### Preferred local Feishu connection flow

When the human asks to chat with a local agent in Feishu (飞书), use `anycap connect feishu` after they confirm the personal bot setup. Use the current directory for `--workspace` unless they specify another repository. Infer `--agent codex`, `--agent claude-code` or `--agent cursor` from the runtime. Ask which agent to start if the choice is unclear.

Always remind the human to verify their personal Feishu bot setup before starting the local connection, even when local Feishu credentials already exist. Stored credentials only prove App ID/App Secret are available locally; they do not prove the bot capability, event subscription, message event, permissions, or app release are configured correctly.

Ask the human to confirm these Feishu Open Platform steps and come back when done:

1. Create an internal/self-built app in Feishu Open Platform.
2. Enable the app's bot/robot capability.
3. In event subscriptions, choose long connection event delivery. Do not ask the human to configure a public webhook for the normal local setup.
4. Subscribe to the message receive event, shown in Feishu as "receive message" / `im.message.receive_v1`.
5. In permissions, use batch import for the tenant scopes below, then publish or release the app version so the permissions take effect.
6. Copy the App ID and App Secret locally. The human must never paste the App Secret into chat.

Recommended tenant scopes for chat plus Feishu resource read/write:

```json
{
  "scopes": {
    "tenant": [
      "bitable:app",
      "bitable:app:readonly",
      "docx:document",
      "docx:document.block:convert",
      "docx:document:create",
      "docx:document:readonly",
      "docx:document:write_only",
      "im:chat:readonly",
      "im:message",
      "im:message.group_at_msg:readonly",
      "im:message.p2p_msg:readonly",
      "sheets:spreadsheet",
      "sheets:spreadsheet.meta:read",
      "sheets:spreadsheet.meta:write_only",
      "sheets:spreadsheet:create",
      "sheets:spreadsheet:read",
      "sheets:spreadsheet:readonly",
      "sheets:spreadsheet:write_only",
      "wiki:node:copy",
      "wiki:node:create",
      "wiki:node:move",
      "wiki:node:read",
      "wiki:node:retrieve",
      "wiki:node:update",
      "wiki:wiki",
      "wiki:wiki:readonly"
    ]
  }
}
```

If Feishu still refuses bot replies, ask the human to search permissions for "send as bot" / "以机器人身份发送消息" and add the matching permission, commonly `im:message:send_as_bot`. If image or file downloads fail, ask them to add the message resource download permission shown by their console, commonly `im:resource`.

Read Feishu credentials from the local connection credential store first. The store is written by `anycap connect credentials set feishu` and lives in the AnyCap config dir with mode 0600.

Reason: if the human exports `FEISHU_APP_ID` and `FEISHU_APP_SECRET` after the coding agent process has already started, this agent will not inherit those variables. The shared local credential file is the stable bridge between the human's terminal and the agent-started daemon.

Check credential status without printing secrets:

```bash
anycap connect credentials show feishu
```

If credentials are missing, ask the human to run this in their own terminal and confirm. If credentials already exist, still ask the human to confirm the Feishu Open Platform checklist above before starting the local connection. Never ask the human to paste App Secret values into chat. Never write App Secret values into docs, code, logs, memory files, command history, or final summaries. Do not echo secrets back to the human.

Human terminal setup:

```bash
anycap connect credentials set feishu --app-id <FEISHU_APP_ID> --app-secret <FEISHU_APP_SECRET>
```

After the human says this is done, the agent continues. Do not ask the human to run `anycap connect feishu` in the normal flow.

```bash
anycap status
```

If the CLI is not authenticated:

```bash
anycap login
```

Choose one agent and explain its permissions before connecting. Run one command in the target repository, substituting its workspace path.

| Agent | Default connection | Access |
|---|---|---|
| Codex | `anycap connect feishu --agent codex --workspace "/path/to/repo"` | Safe mode uses `--full-auto`. |
| Claude Code | `anycap connect feishu --agent claude-code --workspace "/path/to/repo"` | The default is `acceptEdits`. There is no interactive terminal for permission prompts. |
| Cursor | `anycap connect feishu --agent cursor --workspace "/path/to/repo"` | Warn the human that the connection enables `--trust --force` and can run local commands and network requests unless Cursor denies them. Set `--cursor-model` to select a model. |

If Codex needs MCP or plugin access, ask whether to use `--codex-exec-mode danger-full-access`. Use it only when the human explicitly chooses broader access. For Claude Code, review the required tools and permissions before enabling shell or network calls. Inspect `anycap connect feishu --help` for `--claude-permission-mode` and `--claude-allowed-tools`.

The connection registers a local runner as the primary Feishu runner for this account. The daemon listens for messages, polls for tasks and sends replies through the personal bot. The server stores session state. Feishu credentials stay on the local machine.

Verify the connection with `anycap connect status feishu`, then ask the human to send their bot a message. If the bot reports that the agent is offline, restart the connection on the intended machine. Use `anycap agent runners list` to inspect runners and `anycap connect stop feishu` to disconnect.

The `anycap-local-session` context tracks follow-up turns. Claude Code and Cursor persist their session IDs as `executor_ref`. When asked to resume a local Codex session from Feishu, AnyCap selects the most recent non-`exec` session in that workspace. To reopen the conversation locally, provide the exact command using `executor_ref` or `local_resume_ref`, such as `cd "/path/to/repo" && codex resume "<id>"`. Use `anycap agent conversations list` only if both references are absent.

### Legacy / Debug Compatibility

Only use the commands below when the human is explicitly debugging the daemon implementation, an older shared-bot deployment, or direct runner wiring.

```bash
anycap agent daemon start --platform feishu --executor codex --workspace /path/to/repo
anycap agent daemon status --platform feishu
anycap agent daemon credentials show-feishu
```

```bash
anycap agent runners serve --name local-mac --platform feishu --executor codex --workspace /path/to/repo
anycap agent runners serve --name local-mac --platform feishu --executor claude-code --workspace /path/to/repo
anycap agent runners serve --name local-mac --platform feishu --executor cursor --workspace /path/to/repo
```

- `connect` is the main user-facing path.
- `agent daemon start` is still available as the lower-level implementation path.
- `agent runners serve` is still useful for debugging and operator workflows.
- `agent runners serve` defaults to safe Codex execution and also accepts `--codex-exec-mode danger-full-access` when the human explicitly wants broader MCP/plugin access during debugging.
- `agent runners serve` accepts `--session-watch-interval` to tune how often the runner checks whether an active local session was interrupted; the default is `500ms`.
- `agent runners serve` also accepts `--claude-permission-mode`, `--claude-allowed-tools`, and `--claude-bin` when debugging Claude Code execution.
- `agent runners serve` also accepts `--cursor-bin`, `--cursor-model`, and `--cursor-force` when debugging Cursor Agent execution.
- `anycap agent im-bindings ...`, `/bind`, and the server-owned shared Feishu bot are all legacy/debug compatibility paths.
- Do not use these legacy flows as the primary setup path for a personal Feishu bot daemon.

## Utility Commands

### download

Save a remote file locally. Commonly used after `image generate` when `-o` was not specified.

```bash
anycap download <url>
anycap download <url> -o output.png
```

### update

Update the CLI binary to the latest release. Auto-update runs automatically on each command (unless disabled).

```bash
anycap update           # download and install latest
anycap update --check   # check only, do not install
```

### skill

Manage skill files that teach AI agents how to use AnyCap.

```bash
anycap skill install --target ./skills  # install into a skills root (--target is required)
anycap skill update --target ./skills   # alias for install
anycap skill check --target ./skills/anycap-cli  # check version match
```

### feedback

Submit bug reports and feature requests. Enabled by default; disable with `anycap config set feedback false`.

```bash
anycap feedback --type bug -m "image generate returned 500" --request-id req_abc123
anycap feedback --type bug -m "silent generation" --diagnostics '{"trace_id":"trc_abc","task_id":"task_abc","stage":"validate_result","error_code":"UPSTREAM_EMPTY_RESULT"}'
anycap feedback --type feature -m "support batch generation"
anycap feedback --type other -m "schema missing aspect_ratio for model X"
```

| Flag | Required | Description |
|------|----------|-------------|
| `--type` | yes | `bug`, `feature`, or `other` |
| `-m, --message` | yes | Description |
| `--request-id` | no | Request ID from a previous command |
| `--trace-id` | no | Trace ID from the original invocation |
| `--diagnostics` | no | Original invocation diagnostics as a JSON object |
| `--context` | no | Additional context as JSON |

## Advanced

### Environment Variables

| Variable | Description |
|----------|-------------|
| `ANYCAP_API_KEY` | API key for authentication (skips keychain entirely) |
| `ANYCAP_API_ENDPOINT` | Override server endpoint |
| `ANYCAP_CONFIG_DIR` | Custom config/credential directory (default: `~/.anycap/`) |
| `ANYCAP_NO_UPDATE` | Disable auto-update (any value) |
| `ANYCAP_NO_KEYRING` | Disable OS keychain, force file-based credential storage (see below) |

### Disabling the OS Keychain

The CLI stores credentials in the OS keychain by default (macOS Keychain, Windows Credential Manager, Linux Secret Service). On headless Linux (no DISPLAY/WAYLAND_DISPLAY), the CLI auto-detects and falls back to file storage automatically.

Set `ANYCAP_NO_KEYRING=1` only when all of these are true:

- The environment has an OS keychain available (not auto-disabled)
- The keychain is ephemeral (lost on restart, e.g. some Docker setups with forwarded DISPLAY)
- You need credentials to persist across restarts

In all other cases, leave this unset. The keychain is the more secure storage option.
