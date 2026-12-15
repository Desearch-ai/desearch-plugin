# Desearch for Google Antigravity

Search the web and public X posts, extract pages, and cite the results using hosted Desearch MCP.

## Install the draft

You need the [Antigravity CLI](https://antigravity.google/docs/cli/) with plugin support, a Desearch account, and access to `https://mcp.desearch.ai/mcp`. Use Git for a GitHub checkout or `tar` for the review archive. Desearch calls use your account balance. See [pricing](https://desearch.ai/pricing).

The [draft branch on GitHub](https://github.com/Desearch-ai/desearch-plugin/tree/feat/antigravity-plugin) is the source for draft revisions. If the commit you want to test is available there, set `DESEARCH_PLUGIN_REVISION` to its full SHA, then run:

```sh
git clone --no-checkout https://github.com/Desearch-ai/desearch-plugin.git
cd desearch-plugin
git checkout --detach "$DESEARCH_PLUGIN_REVISION"
agy plugin install .
agy plugin list --json
```

For the supplied `desearch-antigravity.tar.gz` archive, run from the directory containing it:

```sh
mkdir desearch-antigravity
tar -xzf desearch-antigravity.tar.gz -C desearch-antigravity
agy plugin install ./desearch-antigravity
agy plugin list --json
```

Desearch should appear with one MCP server and five skills.

## Connect Desearch

Open `/plugin` in the Antigravity CLI and expand Desearch under **Installed**. If it offers **Sign in**, select it. If `/mcp` shows **Auth Needed** for Desearch, you can choose **Authenticate** there. Follow the browser and CLI prompts. Use `/mcp` to check the connection and select **Restart** if you need to reload it.

If browser sign-in is unavailable, use a [Desearch API key](https://console.desearch.ai/api-keys) in your private Antigravity configuration:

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
