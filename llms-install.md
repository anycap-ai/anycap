# Install AnyCap for an MCP client

AnyCap exposes its MCP server through the published `@anycap/cli` package. MCP
clients can launch it with `npx`, without a separate server package, global CLI
installation, or background daemon.

## Recommended MCP configuration

```json
{
  "mcpServers": {
    "anycap": {
      "command": "npx",
      "args": ["-y", "@anycap/cli@latest", "mcp"]
    }
  }
}
```

The first launch downloads the latest published AnyCap CLI through npm.
Authentication is not required when the MCP process starts. MCP clients can use
`anycap_auth_status`, `anycap_login`, and `anycap_login_poll` to authenticate.

## Discover tools

Use `tools/list` to check the running server’s input schemas. If the client
still shows older tools after a CLI update, restart the MCP server.

- Use `anycap_web_search` to select web, news or image results. Use
  `anycap_web_crawl` for a single page, `anycap_web_map` to find links and
  `anycap_web_site_crawl` to collect a limited set of pages.
- Use `anycap_web_alexandria` for supported SEO and AI data queries.
- Check `anycap_list_models` and `anycap_model_schema` before calling
  `anycap_video_generate`. Poll the returned task with `anycap_video_task_get`.
  If the model supports drafts, rendering a reviewed draft with
  `source_task_id` incurs a separate charge.

## Local files

For local media, MCP clients may advertise workspace roots. Users can also
grant additional, narrow roots with `--allow-root` or
`ANYCAP_MCP_FILE_ROOTS`. Do not grant broad filesystem roots.

Documentation: <https://docs.anycap.ai/getting-started/mcp/>

Support: <https://github.com/anycap-ai/anycap/issues>
