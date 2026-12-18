# Desearch plugin

Plugin bundle for Claude Code, Cursor, and Grok Build. It loads the npm package `desearch-mcp-server`. The tools call Desearch for web search with the Search API, X search, page extraction, X trends, public YouTube (videos, transcripts, comments, channels), Reddit, Threads, TikTok, Facebook, and Instagram data, People Search (finding people and creators on X, YouTube, LinkedIn, and TikTok), Company Search (finding companies, or enriching domains you have, with their public contacts and leaders), and Monitors (a search that reruns on a schedule and keeps only the new items that match). A free `balance` tool reads what the account can still spend. This repository is the plugin root. It does not publish the server.

## Requirements

- Node.js 20.18.1 or newer (Node 22 is supported; Node 18 is not), so `npx` can start the server
- A Desearch API key from [console.desearch.ai/api-keys](https://console.desearch.ai/api-keys)

The MCP config launches `npx -y desearch-mcp-server@0.15.0` and passes `DESEARCH_API_KEY` into that process. The bundle does not contain a key.

Claude Code asks for the key through `userConfig`. Cursor asks for it through plugin variables. To run the server yourself:

```bash
export DESEARCH_API_KEY="your-api-key"
npx -y desearch-mcp-server@0.15.0
```

## Data flow and privacy

Search queries, URLs, X/Twitter identifiers, YouTube, Reddit, Threads, TikTok, Facebook, and Instagram identifiers (video IDs, channel handles, subreddit names, usernames, post URLs), People Search descriptions, Company Search descriptions and domains, and monitor queries, criteria, and watched accounts, hashtags, and pages the user asks about are sent to the Desearch API (https://api.desearch.ai) using the user's own API key. Results return to the assistant. People Search results are public profile data (name, handle, bio, audience, public links, and contacts such as an email listed in a bio). Company Search results are public company data: what a company publishes on its own site, what web search returns, and public LinkedIn profiles of its leaders, including emails inferred from the company's address pattern (marked `source: inferred`). Desearch keeps both in the user's account for 30 days after a task ends. A monitor and the items it keeps are stored in the user's Desearch account, and it keeps running on its schedule after the conversation ends, until the user pauses or deletes it; after a delete its runs and items are no longer readable. When the user sets a webhook URL, Desearch sends the kept items to that URL as signed requests. The plugin itself stores nothing.

Most tools are billed per request. The `youtube`, `reddit`, and `threads` tools cost $2.07 per 1,000 requests, an empty page included; a 404, a 422, and a 5xx are free. The `tiktok`, `facebook`, and `instagram` tools cost $2.07 per 1,000 items returned. `people-search` is different: it starts a background search that reserves `count` people at the platform's per-person price and settles to the people it delivers. A search that finds no one is free. `company-search` and `company-enrich` work the same way per company: they reserve `count` companies (Company Search) or one company per domain (Company Enrich) and settle to the companies they deliver; a task that delivers none is free. A Company Search with a search budget (`max_cost_usd`) reserves the whole budget and also pays for its search effort, up to the budget, even when it finds few companies or none; the skill tells the agent to set a budget only when the user agreed to the amount. Status, results, task control, task lists, the profiles library, and `people-search-export` are free. Monitors are billed per run, not per call: creating, reading, changing, and deleting a monitor is free, and each run is billed when it ends for its searches, for AI screening ($0.05 per 1,000 new items screened), and for the summary when it is on. A monitor's first run is queued when it is created unless `run_now` is false, and it keeps billing each run until it is paused or deleted; `monitor-estimate` (free) gives the most one run and one month can cost. `balance` is free. A billed call reports what it charged as `cost_usd` and `usage_count`, in the result's `_meta` (for example `x-search` and `web-search`) or in the result body (`search-api`).

- Desearch: https://desearch.ai
- Privacy policy: https://www.desearch.ai/privacy

## Claude Code

Manifest: `.claude-plugin/plugin.json` ([plugin manifest](https://code.claude.com/docs/en/plugins-reference)).
Marketplace: `.claude-plugin/marketplace.json` ([plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)).
MCP config: `.mcp.json` at the plugin root ([MCP servers in plugins](https://code.claude.com/docs/en/plugins-reference#mcp-servers)).

`userConfig.DESEARCH_API_KEY` has `type` `string`, `sensitive` `true`, and `required` `true`. The title and description are `Desearch API key from https://console.desearch.ai`. Claude Code substitutes `${user_config.DESEARCH_API_KEY}` into the server `env` block ([User configuration](https://code.claude.com/docs/en/plugins-reference#user-configuration)). The Claude manifest schema has no logo field, so the logo is not listed there. Unrecognized manifest fields are warnings, and `claude plugin validate --strict` treats warnings as errors.

`.mcp.json` can stay separate from `plugin.json`. Docs allow either `.mcp.json` at the plugin root or an inline `mcpServers` object. This plugin keeps the Claude server in `.mcp.json`. The `env` value is not a shell command, so `${user_config.DESEARCH_API_KEY}` is allowed there. Shell-form hook commands, monitor commands, and MCP `headersHelper` reject that placeholder.

Add the marketplace, then install the plugin. The in-app `/plugin install` prompts for the key:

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

`mcp.json` sets `DESEARCH_API_KEY` from the plugin variable `${DESEARCH_API_KEY}`. The name is declared under `variables` in `.cursor-plugin/plugin.json`. Users set the value in the dashboard under Plugins, then Configure. Plugin config does not use shell `${env:...}` placeholders ([Variables](https://cursor.com/docs/reference/plugins#variables)).

User and project `mcp.json` files use a different syntax. [Config interpolation](https://cursor.com/docs/mcp) (also published at https://cursor.com/docs/context/mcp) expands `${env:NAME}`, along with `${userHome}`, `${workspaceFolder}`, `${workspaceFolderBasename}`, `${pathSeparator}`, and `${/}`. cursor.directory reads `.mcp.json`. That file is the Claude Code config and uses `${user_config.DESEARCH_API_KEY}`, which Cursor does not expand. No single placeholder works for both hosts, so the configs are split. Cursor marketplace installs should follow `mcp.json`.

To try it locally, copy this repository to `~/.cursor/plugins/local/desearch`, then run Developer: Reload Window. Open Customize and confirm the Desearch skills and MCP server. Local plugin imports must be allowed.

## Skills

`skills/desearch/SKILL.md` tells the agent which Desearch tool to call. It lists only the tools the server registers (52 in 0.15.0). For web search the skill points to `search-api`, which also takes `include_domains`, `exclude_domains`, and `summary`. For X posts it points to `x-search`. The server still registers `ai-search`, an older route; the skill tells the agent not to call it. `web-links-search` is deprecated in favor of `search-api`.

`skills/desearch-people-search/SKILL.md` covers the seven People Search tools: `people-search` (billed), `people-search-status`, `people-search-pause`, `people-search-resume`, `people-search-cancel`, `people-search-tasks`, and `people-profiles`. It tells the agent to check the profiles library first, confirm the reservation with the user, send an `idempotency_key`, and poll status with the returned cursor. Prices and per-search minimums are listed in the skill.

`skills/desearch-company-search/SKILL.md` covers the seven Company Search tools: `company-search` and `company-enrich` (billed), `company-search-status`, `company-search-pause`, `company-search-resume`, `company-search-cancel`, and `company-search-tasks`. It tells the agent to check the user's earlier tasks first, confirm the reservation, send an `idempotency_key`, poll status with the returned cursor, and read every company once more after the task ends, because later stages fill companies in. It also covers the search budget (`max_cost_usd`, set only with the user's agreement to the amount), continuing a search that stopped early (`continue_from`), and checking only the companies a query names with their websites ("Restrict this search to Acme (acme.com.au)"). Prices and per-task minimums are listed in the skill.

`skills/desearch-social/SKILL.md` covers the six social tools: `youtube`, `reddit`, `threads`, `tiktok`, `facebook`, and `instagram`. It gives each action's arguments and enums, the paging rule (send `next_cursor` back unchanged as `cursor` with the same action and target; Threads never pages), what each call costs, and when to call `transcript` instead of `video`.

`skills/desearch-people-search/SKILL.md` also covers `people-search-export` (CSV or JSON Lines text, up to 1,000 rows).

`skills/desearch-monitors/SKILL.md` covers the twelve Monitors tools: `monitor-create` and `monitor-trigger` (each starts a billed run), `monitor-estimate`, `monitor-list`, `monitor-get`, `monitor-update`, `monitor-delete`, `monitor-runs`, `monitor-run`, `monitor-items`, `monitor-webhook-test`, and `monitor-webhook-rotate-secret`. It tells the agent to check the user's monitors first, estimate the cost, confirm it with the user, create the monitor once, and read what it kept. It lists what each source needs (`instagram` and `facebook` read only watched accounts, hashtags, or pages), says that an update replaces the per-source options as a whole, that delete cannot be undone, and that a webhook URL must come from the user. Prices per run are listed in the skill.

desearch-mcp-server 0.4.0 replaced `people-search-control` with `people-search-pause`, `people-search-resume`, and `people-search-cancel`, so the skills name those three tools.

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

## Grok Build

Manifest: `.grok-plugin/plugin.json`. Grok Build 1.0.77 reads the root `plugin.json` before it, so both set the MCP config.
MCP config: `mcp.json`, set with `"mcpServers": "./mcp.json"` in `plugin.json` and `.grok-plugin/plugin.json`. A string path replaces the default `.mcp.json` load, so Grok Build reads `${DESEARCH_API_KEY}` from `mcp.json` instead of `${user_config.DESEARCH_API_KEY}`. Without it in the root `plugin.json`, Grok Build 1.0.77 loads `.mcp.json` and the server gets the literal `${user_config.DESEARCH_API_KEY}`. `.claude-plugin/plugin.json` sets no `mcpServers`, so Claude Code keeps loading `.mcp.json`.
Skills: `"skills": "./skills/desearch"`. That path points at the skill directory, and the default `skills/` scan still applies, so `skills/desearch-people-search`, `skills/desearch-company-search`, `skills/desearch-social`, and `skills/desearch-monitors` load too.

### Set the API key in Grok Build

Grok Build has no key prompt for plugins. It reads `DESEARCH_API_KEY` from the shell that starts `grok` and passes it to the server through `mcp.json`.

1. Create a key at [console.desearch.ai/api-keys](https://console.desearch.ai/api-keys).
2. Export it in the shell, then install the plugin and check the server:

```bash
export DESEARCH_API_KEY="your-api-key"
grok plugin install Desearch-ai/desearch-plugin --trust
grok mcp doctor
```

`grok mcp doctor` lists `desearch (stdio: npx -y desearch-mcp-server@0.15.0)` with `52 tools discovered`.

3. To keep the key for new terminals, add the `export` line to your shell profile (for example `~/.zshrc`), then open a new terminal before you start `grok`.
4. Start `grok` from that shell and ask for a web search or an X search. The agent calls `search-api` or `x-search`.

`grok mcp doctor` reports the server healthy even without a key: when the variable is not set, Grok Build passes the text `${DESEARCH_API_KEY}` unchanged, and the API rejects it only when a tool runs. If a search answers `HTTP 403: Forbidden`, the shell that started `grok` had no `DESEARCH_API_KEY`; `HTTP 401: Invalid API key` means the key is wrong. Export the right key and start `grok` again. The key stays in your environment; the plugin files do not contain it.

Grok Build expands `${VAR}` and `${VAR:-default}` in the server command, args, env, url, and headers.

`marketplace/grok-marketplace-entry.json` is a draft catalog entry for [xai-org/plugin-marketplace](https://github.com/xai-org/plugin-marketplace). The entry points at `https://github.com/Desearch-ai/desearch-plugin.git`. Its `sha` stays at the current pin. After that pin matches the commit you want listed, the marketplace change is a pull request that adds this object to `.grok-plugin/marketplace.json`, then:

```bash
python3 scripts/generate-plugin-index.py
python3 scripts/validate-catalog.py
```
