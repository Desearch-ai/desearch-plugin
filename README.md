# Desearch plugin

Plugin bundle for Claude Code, Cursor, Grok Build, and Google Antigravity. It connects to the hosted Desearch MCP server at `https://mcp.desearch.ai/mcp/search` and offers four things:

- **Web Search**: `search-api`, the main web search on the Desearch index, and `search`.
- **Extract**: `extract` and `fetch` read one public page as text, markdown, or HTML.
- **People Search**: finds people and creators on X, YouTube, LinkedIn, and TikTok who match a plain language description, from their public posts, videos, and profiles, with tools to follow, pause, resume, cancel, list, and export a search.
- **Company Search**: finds companies on the web that match a description, or reads domains you send (Company Enrich), with each company's public emails, phones, social profiles, and leaders, and tools to follow, pause, resume, cancel, and list a task.

This repository is the plugin root. It does not contain the server.

## Requirements

- A Desearch API key from [console.desearch.ai/api-keys](https://console.desearch.ai/api-keys)

The MCP config sends the key to `https://mcp.desearch.ai/mcp/search` as `Authorization: Bearer <key>`. The bundle does not contain a key. A missing or wrong key gets `HTTP 401: Credential rejected` when a tool runs.

## Data flow and privacy

Search queries, URLs, People Search descriptions, and Company Search descriptions and domains that the user asks about are sent to Desearch (`https://mcp.desearch.ai` and `https://api.desearch.ai`) with the user's own API key. Results return to the assistant. Web Search and Extract work on the open web and do not read or return pages of social networks. People Search results are public profile data (name, handle, bio, audience, public links, and contacts such as an email listed in a bio). Company Search results are public company data: what a company publishes on its own site, what web search returns, and public LinkedIn profiles of its leaders, including emails inferred from the company's address pattern (marked `source: inferred`). Desearch keeps both in the user's account for 30 days after a task ends. The plugin itself stores nothing.

Web Search and Extract are billed per request. A billed call reports what it charged as `cost_usd` and `usage_count`. `people-search` starts a background search that reserves `count` people at the platform's per person price and settles to the people it delivers; a search that finds no one is free. `company-search` and `company-enrich` work the same way per company: they reserve `count` companies (Company Search) or one company per domain (Company Enrich) and settle to the companies they deliver; a task that delivers none is free. A Company Search with a search budget (`max_cost_usd`) reserves the whole budget and also pays for its search effort, up to the budget, even when it finds few companies or none; the skill tells the agent to set a budget only when the user agreed to the amount. Status, results, task control, task lists, the profiles library, and `people-search-export` are free.

- Desearch: https://desearch.ai
- Privacy policy: https://www.desearch.ai/privacy

## Claude Code

Manifest: `.claude-plugin/plugin.json` ([plugin manifest](https://code.claude.com/docs/en/plugins-reference)).
Marketplace: `.claude-plugin/marketplace.json` ([plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)).
MCP config: `.mcp.json` at the plugin root ([MCP servers in plugins](https://code.claude.com/docs/en/plugins-reference#mcp-servers)), `type` `http`.

`userConfig.DESEARCH_API_KEY` has `type` `string`, `sensitive` `true`, and `required` `true`. The title and description are `Desearch API key from https://console.desearch.ai`. Claude Code substitutes `${user_config.DESEARCH_API_KEY}` into the `Authorization` header in `.mcp.json` ([User configuration](https://code.claude.com/docs/en/plugins-reference#user-configuration)). The Claude manifest schema has no logo field, so the logo is not listed there.

Add the marketplace, then install the plugin. The in app `/plugin install` prompts for the key:

```text
/plugin marketplace add Desearch-ai/desearch-plugin
/plugin install desearch@desearch
```

From the command line, `claude plugin install desearch@desearch` does not prompt. Set the key afterwards with `/plugin configure desearch@desearch` inside Claude Code, or with `claude plugin configure desearch@desearch`.

Load this directory while you develop:

```bash
claude --plugin-dir .
```

Check the manifest:

```bash
claude plugin validate . --strict
```

## Cursor

Manifest: `.cursor-plugin/plugin.json` ([Cursor plugins reference](https://cursor.com/docs/reference/plugins)).
Logo: `assets/logo.png`, referenced by the `logo` field ([Logos](https://cursor.com/docs/reference/plugins#logos)).
MCP config: `mcp.json`, set with `"mcpServers": "./mcp.json"` so Cursor loads that file instead of `.mcp.json`.

`mcp.json` sets the `Authorization` header from the plugin variable `${DESEARCH_API_KEY}`. The name is declared under `variables` in `.cursor-plugin/plugin.json`. Users set the value in the dashboard under Plugins, then Configure ([Variables](https://cursor.com/docs/reference/plugins#variables)). `.mcp.json` is the Claude Code config and uses `${user_config.DESEARCH_API_KEY}`, which Cursor does not expand, so the configs are split.

To try it locally, copy this repository to `~/.cursor/plugins/local/desearch`, then run Developer: Reload Window. Open Customize and confirm the Desearch skills and MCP server. Local plugin imports must be allowed.

## Skills

`skills/desearch/SKILL.md` tells the agent which Desearch tool to call: `search-api` or `search` for the web, `extract` or `fetch` for one page, and the People Search and Company Search skills for those jobs.

`skills/desearch-people-search/SKILL.md` covers the eight People Search tools: `people-search` (billed), `people-search-status`, `people-search-pause`, `people-search-resume`, `people-search-cancel`, `people-search-tasks`, `people-profiles`, and `people-search-export` (CSV or JSON Lines text, up to 1,000 rows). It tells the agent to check the profiles library first, confirm the reservation with the user, send an `idempotency_key`, and poll status with the returned cursor. The skill links https://desearch.ai/pricing for the price per person instead of copying it.

`skills/desearch-company-search/SKILL.md` covers the seven Company Search tools: `company-search` and `company-enrich` (billed), `company-search-status`, `company-search-pause`, `company-search-resume`, `company-search-cancel`, and `company-search-tasks`. It tells the agent to check the user's earlier tasks first, confirm the reservation, send an `idempotency_key`, poll status with the returned cursor, and read every company once more after the task ends, because later stages fill companies in. It also covers the search budget (`max_cost_usd`, set only with the user's agreement to the amount), continuing a search that stopped early (`continue_from`), and checking only the companies a query names with their websites. Prices and per task minimums are listed in the skill.

## Desearch Agents (plugins/desearch-agents)

A second plugin in this marketplace, for Claude Code and Codex. Desearch Agents is in beta. It connects to the hosted Desearch MCP server at `https://mcp.desearch.ai/mcp` over HTTP. The person signs in with their Desearch account, so there is no API key and no `npx`. Its one skill, `skills/desearch-agents/SKILL.md`, makes the assistant use Desearch Agents for these asks instead of its own web search or a general prospecting or cold-email skill:
- finding customers, local businesses, decision makers, creators, partners, a competitor's customers, candidates, investors or sites to link to;
- writing to a list;
- checking replies.

The skill tells the assistant to call `agent-start` with the agent that fits, using a table of all twelve agents, and to follow the playbook it returns.

- Claude Code: `.claude-plugin/plugin.json` and `.mcp.json` (`type: http`). Install it from this marketplace with `/plugin install desearch-agents@desearch`. Claude Code opens the Desearch sign-in the first time a tool is used.
- Codex: `.codex-plugin/plugin.json`, with `skills` and `mcpServers` (`codex-mcp.json`, `url` only). Without the plugin, the same skill works on its own: copy `skills/desearch-agents` to `~/.agents/skills/`, and add the server with `codex mcp add desearch --url https://mcp.desearch.ai/mcp`.
- Any assistant that reads Agent Skills (`SKILL.md`) can use the skill folder as it is.

The agent tools are on the hosted server only. `desearch-mcp-server` on npm does not serve them.

## Google Antigravity

Manifest: `.antigravity-plugin/plugin.json` ([Build plugins](https://antigravity.google/docs/build-plugins)). Antigravity reads it before the root `plugin.json`.
Logo: `assets/antigravity-logo.png`.
MCP config: `mcp_config.json`, one server `desearch` at `https://mcp.desearch.ai/mcp/search` with no key in the file. Antigravity does not load `.mcp.json` or `mcp.json` from this plugin.

```bash
agy plugin install https://github.com/Desearch-ai/desearch-plugin
```

Setup, the API key option, and the validation check are in [.antigravity-plugin/README.md](.antigravity-plugin/README.md).

## Grok Build

Manifest: `.grok-plugin/plugin.json`. Grok Build reads the root `plugin.json` before it, so both set the MCP config.
MCP config: `mcp.json`, set with `"mcpServers": "./mcp.json"` in `plugin.json` and `.grok-plugin/plugin.json`. A string path replaces the default `.mcp.json` load, so Grok Build reads `${DESEARCH_API_KEY}` from `mcp.json` instead of `${user_config.DESEARCH_API_KEY}`. `.claude-plugin/plugin.json` sets no `mcpServers`, so Claude Code keeps loading `.mcp.json`.
Skills: `"skills": "./skills/desearch"`. That path points at the skill directory, and the default `skills/` scan still applies, so `skills/desearch-people-search` and `skills/desearch-company-search` load too.

### Set the API key in Grok Build

Grok Build has no key prompt for plugins. It reads `DESEARCH_API_KEY` from the shell that starts `grok` and puts it in the `Authorization` header of `mcp.json`. Grok Build expands `${VAR}` and `${VAR:-default}` in the server url and headers.

1. Create a key at [console.desearch.ai/api-keys](https://console.desearch.ai/api-keys).
2. Export it in the shell, then install the plugin and check the server:

```bash
export DESEARCH_API_KEY="your-api-key"
grok plugin install Desearch-ai/desearch-plugin --trust
grok mcp doctor
```

`grok mcp doctor` lists `desearch (http: https://mcp.desearch.ai/mcp/search)` with `handshake OK` and `19 tools discovered`.

3. To keep the key for new terminals, add the `export` line to your shell profile (for example `~/.zshrc`), then open a new terminal before you start `grok`.
4. Start `grok` from that shell and ask for a web search. The agent calls `search-api`.

`grok mcp doctor` reports the server healthy even without a key: when the variable is not set, Grok Build sends the text `${DESEARCH_API_KEY}` unchanged, and the server rejects it only when a tool runs. If a search answers `HTTP 401: Credential rejected`, the shell that started `grok` had no valid `DESEARCH_API_KEY`. Export the right key and start `grok` again. The key stays in your environment; the plugin files do not contain it.

`marketplace/grok-marketplace-entry.json` is a draft catalog entry for [xai-org/plugin-marketplace](https://github.com/xai-org/plugin-marketplace). The entry points at `https://github.com/Desearch-ai/desearch-plugin.git`. Its `sha` stays at the current pin. After that pin matches the commit you want listed, the marketplace change is a pull request that adds this object to `.grok-plugin/marketplace.json`, then:

```bash
python3 scripts/generate-plugin-index.py
python3 scripts/validate-catalog.py
```
