# Desearch for Google Antigravity

Search the web and public X posts, extract pages, and cite the results using hosted Desearch MCP.

## Install the draft

You need the [Antigravity CLI](https://antigravity.google/docs/cli/) with plugin support and `unzip` for the review archive. Desearch requests require an account and access to `https://mcp.desearch.ai/mcp`. See [Desearch pricing](https://desearch.ai/pricing).

From a clean directory containing the supplied `desearch-antigravity.zip`:

```sh
mkdir desearch-antigravity
unzip desearch-antigravity.zip -d desearch-antigravity
agy plugin install ./desearch-antigravity
agy plugin list --json
```

The plugin list should show Desearch enabled with one bundled MCP server and five skills.

## Check out a draft commit from GitHub

The [Antigravity draft branch](https://github.com/Desearch-ai/desearch-plugin/tree/feat/antigravity-plugin) is separate from the [plugin on main](https://github.com/Desearch-ai/desearch-plugin/tree/main). When the draft commit you want to test is available on GitHub, set `DESEARCH_PLUGIN_REVISION` to its full SHA:

```sh
git clone --no-checkout https://github.com/Desearch-ai/desearch-plugin.git
cd desearch-plugin
git checkout --detach "$DESEARCH_PLUGIN_REVISION"
agy plugin install .
agy plugin list --json
```

## Connect Desearch

Browser sign-in, connection, and restart for Desearch are pending validation in Antigravity. The CLI's install message points to **Sign in** under `/plugin` when supported. Google's [MCP guide](https://antigravity.google/docs/mcp/) describes **Authenticate** and **Restart** under `/mcp`.

The following [Desearch API key](https://console.desearch.ai/api-keys) fallback has been checked for local configuration. A live connection is pending validation.

1. Run `agy mcp disable desearch_desearch` to disable the bundled connection while keeping the plugin's skills.
2. In `~/.gemini/config/mcp_config.json`, add the following entry inside the existing `mcpServers` object. Use `{"mcpServers": {}}` as the starting file if it does not exist. Replace the placeholder in that file and restrict its permissions to your OS user.
   ```json
   "desearch-key": {
     "serverUrl": "https://mcp.desearch.ai/mcp",
     "headers": {
       "x-api-key": "YOUR_DESEARCH_API_KEY"
     }
   }
   ```
3. Reopen `/mcp` and check that only the key-based Desearch connection is active. To switch back, run `agy mcp remove desearch-key`, then `agy mcp enable desearch_desearch`.

If calls fail, check which connection is enabled, reconnect or verify the key in the Desearch Console, and try again. Keep keys and sign-in codes out of prompts, tracked files, and support messages. See the [Antigravity MCP guide](https://antigravity.google/docs/mcp/) and the [Desearch MCP guide](https://www.desearch.ai/docs/guide/sdk/mcp).

## Try a cited answer

- Find the official [MCP authorization specification](https://modelcontextprotocol.io/specification/latest/basic/authorization). Explain how clients discover authorization servers and link to the supporting section.
- Extract the [MCP introduction](https://modelcontextprotocol.io/docs/getting-started/intro), summarize what MCP connects, and cite the page.
- Find three public X posts about Model Context Protocol and link each summary to its original post.

## Validate a checkout

With `jq` installed, run from the repository root:

```sh
agy plugin validate --json . | jq -e '
  .manifest as $manifest |
  [.findings[] | select(
    .severity == "error" or (
      .severity == "warning" and
      (.file != ".mcp.json" and .file != "mcp.json") and
      (.file != "plugin.json" or $manifest == "plugin.json")
    )
  )] | length == 0
'
```

The [multi-tool validation check](https://antigravity.google/docs/build-plugins/#recommendations-for-ci) permits the warnings for the other hosts' MCP files and the shadowed root manifest.
