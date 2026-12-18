# Desearch for Google Antigravity

Search the web, read pages, and find people and companies with the hosted Desearch MCP server, and cite the sources in your answer.

The plugin adds one MCP server, `desearch` at `https://mcp.desearch.ai/mcp/search`, and three skills:

- `desearch`: picks the tool. `search-api` or `search` for the web, `extract` or `fetch` for one page.
- `desearch-people-search`: finds people and creators on X, YouTube, LinkedIn, and TikTok who match a description.
- `desearch-company-search`: finds companies that match a description, or reads domains you send, with their public contacts and leaders.

Requests need a Desearch account. Web Search and Extract are billed per request; People Search and Company Search reserve credit for the results they deliver. See [Desearch pricing](https://www.desearch.ai/pricing?utm_source=antigravity&utm_medium=referral&utm_campaign=desearch-plugin).

## Install from GitHub

You need the [Antigravity CLI](https://antigravity.google/docs/cli/) with plugin support.

```sh
agy plugin install https://github.com/Desearch-ai/desearch-plugin
agy plugin list --json
```

The plugin list shows `desearch` version 0.8.0, enabled, with the three skills above.

## Install from an archive

From a clone of this repository, build `desearch-antigravity.zip` with only the Antigravity files, then install the unpacked folder:

```sh
git clone https://github.com/Desearch-ai/desearch-plugin.git
cd desearch-plugin
mkdir -p ../desearch-antigravity/assets
cp .antigravity-plugin/plugin.json .antigravity-plugin/README.md mcp_config.json LICENSE ../desearch-antigravity/
cp assets/antigravity-logo.png ../desearch-antigravity/assets/
cp -R skills ../desearch-antigravity/
cd ..
(cd desearch-antigravity && zip -qr ../desearch-antigravity.zip .)
agy plugin validate --strict desearch-antigravity.zip
agy plugin install ./desearch-antigravity
agy plugin list --json
```

## Connect Desearch

The bundled server has no key in it. Google's [MCP guide](https://antigravity.google/docs/mcp/) describes **Authenticate** and **Restart** for a server under `/mcp` in the CLI. The Desearch server supports browser sign-in with dynamic client registration, so no client ID or secret is needed.

### Use an API key instead

You can connect with a [Desearch API key](https://console.desearch.ai/api-keys?utm_source=antigravity&utm_medium=referral&utm_campaign=desearch-plugin) through a separate MCP entry. Uninstall the plugin first, so that only one Desearch connection is active. This also removes the three skills until you install the plugin again.

1. Exit running Antigravity CLI sessions. From a shell, uninstall the plugin and check that Desearch is absent from both lists:

   ```sh
   agy plugin uninstall desearch
   agy plugin list --json
   agy mcp list
   ```

2. In `~/.gemini/config/mcp_config.json`, add this entry inside the `mcpServers` object. Start from `{"mcpServers": {}}` if the file does not exist. Replace the placeholder with your key and make the file readable only by your user.

   ```json
   "desearch-key": {
     "serverUrl": "https://mcp.desearch.ai/mcp/search",
     "headers": {
       "x-api-key": "YOUR_DESEARCH_API_KEY"
     }
   }
   ```

3. Open a new CLI session and check `/mcp` for the `desearch-key` connection.

To go back to the bundled connection and skills, exit the CLI, remove the key entry, then install the plugin again:

```sh
agy mcp remove desearch-key
agy mcp list
agy plugin install https://github.com/Desearch-ai/desearch-plugin
```

If calls fail, check which connection is enabled, sign in again or check the key in the [Desearch Console](https://console.desearch.ai/?utm_source=antigravity&utm_medium=referral&utm_campaign=desearch-plugin), and try again. Keep keys and sign-in codes out of prompts, tracked files, and support messages. See the [Desearch MCP guide](https://www.desearch.ai/docs/guide/sdk/mcp?utm_source=antigravity&utm_medium=referral&utm_campaign=desearch-plugin).

## Try a cited answer

- Find the official [MCP authorization specification](https://modelcontextprotocol.io/specification/latest/basic/authorization). Explain how clients discover authorization servers and link to the section.
- Extract the [MCP introduction](https://modelcontextprotocol.io/docs/getting-started/intro), summarize what MCP connects, and cite the page.
- Search the web for recent news about the Model Context Protocol, summarize three results, and link to each page.

## Validate a checkout

This repository also holds the Claude Code, Cursor, and Grok Build files, so `agy plugin validate --strict .` at the root reports three warnings for `.mcp.json`, `mcp.json`, and the shadowed root `plugin.json`. Google's [multi-tool check](https://antigravity.google/docs/build-plugins/#recommendations-for-ci) filters exactly those. With `jq` installed, run from the repository root:

```sh
agy plugin validate --json . | jq -e '
  .manifest as $manifest |
  [.findings[] | select(
    .severity == "error" or (
      .severity == "warning" and
      (.file != ".mcp.json" and .file != "mcp.json" and .file != "AGENTS.md") and
      (.file != "plugin.json" or $manifest == "plugin.json")
    )
  )] | length == 0
'
```

The archive above has only the Antigravity files and passes `--strict` with no findings.
