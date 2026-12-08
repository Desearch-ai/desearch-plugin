# Desearch for Google Antigravity

Use Desearch from Antigravity to search the web and public social data, extract web pages, find people and companies, and monitor topics over time.

## Requirements

- Google Antigravity with plugin support. Use the [Antigravity CLI](https://antigravity.google/docs/cli/) to install and validate a checkout.
- A Desearch account and an [API key](https://console.desearch.ai/api-keys).
- Network access to `https://mcp.desearch.ai/mcp`.

The plugin connects over HTTPS. Desearch tool calls use your account balance. See [Desearch pricing](https://desearch.ai/pricing).

## Install and configure

From the root of a checkout of this repository, run:

```sh
agy plugin install .
agy plugin list --json
```

The list should show Desearch with one MCP server and five skills. In the Antigravity app, open **Customizations → Installed**, select Desearch and enable it. Enter your key in the **Desearch API key** setup field. In the interactive CLI, open `/plugin`, select Desearch in **Installed**, and press **Space** to enter the key and enable the plugin. Start a new conversation to use its tools.

If setup fails, check the key in the Desearch Console and re-enter it in the plugin's setup dialog. Keep your key out of prompts, source files, and support messages.

## Examples

- Use Desearch to find the official MCP authentication guide and cite the sources.
- Extract the main text from https://modelcontextprotocol.io and summarize it.
- Find recent public X posts about Model Context Protocol and link to the sources.

## Data flow

When Antigravity calls a Desearch tool, it sends that tool's arguments, such as a search query or page URL, to the hosted Desearch MCP server with your API key in the `x-api-key` header. The service returns tool results to Antigravity. Monitors run on their configured schedule and use your Desearch balance until you pause or delete them. See the [Desearch privacy policy](https://www.desearch.ai/privacy) and [MCP guide](https://www.desearch.ai/docs/guide/sdk/mcp).

## Validate a checkout

Run this from the repository root with `jq` installed:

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

The [multi-tool validation check](https://antigravity.google/docs/build-plugins/#recommendations-for-ci) skips the warnings for the other plugin hosts' MCP files and the root manifest shadowed by `.antigravity-plugin/plugin.json`.

## Support

Email [support@desearch.ai](mailto:support@desearch.ai) or visit the [Desearch docs](https://desearch.ai/docs).
