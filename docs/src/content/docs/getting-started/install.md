---
title: Install the AnyCap CLI
description: Install AnyCap on macOS, Linux, or Windows, verify the binary, and fix PATH issues.
---

## Recommended binary install

The install script selects the correct binary for macOS, Linux, or Windows through Git Bash:

```bash
curl -fsSL https://anycap.ai/install.sh | sh
```

The default non-root location is `~/.local/bin/anycap`. The installer updates your shell profile when needed.

## npm install

If your environment already standardizes on Node.js:

```bash
npm install -g @anycap/cli
```

Binary installation is usually faster to start and does not require a Node.js runtime.

## GitHub Releases

Download a platform binary from [AnyCap Releases](https://github.com/anycap-ai/anycap/releases), place it on `PATH`, and make it executable on Unix-like systems.

## Verify the installation

```bash
anycap --version
anycap --help
```

Use the [Quickstart](/getting-started/) to sign in and verify your account. Agents can also read the [plain-text install guide](https://anycap.ai/install.txt).

## Update

Use the same method you used to install the CLI. A directly installed binary can update itself.

```bash
anycap update
```

For an npm installation, update the package through npm.

```bash
npm install -g @anycap/cli@latest
```

Run `anycap --version` again. If an MCP host is already running, restart its server to load the new binary and refresh the tool list.

## Fix `anycap: command not found`

A newly installed binary may exist before the current shell reloads its profile.

```bash
ls -la ~/.local/bin/anycap
export PATH="$HOME/.local/bin:$PATH"
anycap --version
```

If that file does not exist, review the installer output for `/usr/local/bin` or a custom `ANYCAP_INSTALL_DIR`. If an older npm binary takes precedence, inspect the resolved path:

```bash
command -v anycap
```

Use the intended full path or put its directory earlier on `PATH`.

If a new terminal still cannot find the command, [check the installed binary and shell path](/getting-started/troubleshooting/#anycap-is-not-found).
