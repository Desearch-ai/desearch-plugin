# Desearch for Claude Code

Desearch, made by Desearch (https://desearch.ai), is the Claude Code plugin for the hosted Desearch MCP server. It gives Claude four things: Web Search, Extract (a public web page as text, markdown or HTML), People Search and Company Search. This repository branch is the plugin itself: the manifest, the server entry and three skills.

## Requirements

Claude Code connects to `https://mcp.desearch.ai/mcp` over HTTPS and signs you in with your Desearch account. Nothing is installed or run on your machine: no Node.js, no Python, no local server, no API key setting and no environment variable.

## Data flow and privacy

Search queries, page URLs, People Search descriptions, and Company Search descriptions and domains the user asks about are sent over HTTPS to the hosted Desearch MCP server (https://mcp.desearch.ai/mcp) with the sign-in of the user's own Desearch account. Results return to the assistant. Web Search returns web pages with titles, links and passages; Extract returns the text of one public page. People Search reads public profiles on X, YouTube, LinkedIn and TikTok and returns public profile data (name, handle, bio, audience, public links, and contacts such as an email listed in a bio). Company Search reads what a company publishes on its own site, what web search returns, and public LinkedIn profiles of its leaders, and returns public company data, including emails inferred from the company's address pattern (marked `source: inferred`). Desearch keeps People Search and Company Search results in the user's account for 30 days after a task ends. The plugin itself stores nothing.

Calls are paid from the signed-in account's balance, and a billed call reports what it charged as `cost_usd` and `usage_count`. `people-search` starts a background search that reserves `count` people at the platform's per-person price and settles to the people it delivers; a search that finds no one is free. `company-search` and `company-enrich` work the same way per company: they reserve `count` companies (Company Search) or one company per domain (Company Enrich) and settle to the companies they deliver; a task that delivers none is free. A Company Search with a search budget (`max_cost_usd`) reserves the whole budget and also pays for its search effort, up to the budget, even when it finds few companies or none; the skill tells the agent to set a budget only when the user agreed to the amount. Status, results, task control, task lists, the profiles library, and `people-search-export` are free.

- Desearch: https://desearch.ai
- Privacy policy: https://www.desearch.ai/privacy

## Data Sources, Legal Basis & Opt-Out

People Search and Company Search return named people's business contact channels at scale. These include a public email or other contact listed on a profile, and emails inferred from a company's address pattern (marked `source: inferred`).

**Data sources.** This information comes from publicly available web and business sources: public profiles on platforms such as X, YouTube, LinkedIn and TikTok; information a company publishes on its own website; and what public web search returns.

**Legal basis.** The legal basis for collecting, holding and providing that business-contact information is legitimate interests.

**Opt-out and removal.** If you are a person listed in People Search or Company Search results and you want your data removed, send an opt-out or removal request to support@desearch.ai or follow the instructions at https://www.desearch.ai/privacy. We respond within 30 days.

## Claude Code

Manifest: `.claude-plugin/plugin.json` ([plugin manifest](https://code.claude.com/docs/en/plugins-reference)).
MCP config: `.mcp.json` ([MCP servers in plugins](https://code.claude.com/docs/en/plugins-reference#mcp-servers)).

`.mcp.json` declares one Streamable HTTP server, `type: "http"` with `url: "https://mcp.desearch.ai/mcp"`. It has no command, no arguments, no environment variables and no static header. Claude Code finds the server's OAuth metadata and signs in with the authorization code flow and PKCE. Claude Code keeps and refreshes the sign-in; the plugin stores no key or token. See [remote MCP authentication](https://code.claude.com/docs/en/mcp#authenticate-with-remote-mcp-servers).

Load the plugin from a copy of this branch:

```bash
git clone --branch claude-plugin https://github.com/Desearch-ai/desearch-plugin.git
claude --plugin-dir ./desearch-plugin
```

Check the manifest, from the folder of that copy:

```bash
claude plugin validate . --strict
```

Then run `/mcp`, choose the Desearch server and open the sign-in link. The Desearch page asks you to continue with your Desearch account; after you agree, Claude Code is connected. If the browser does not open, copy the link into your browser. When the sign-in expires or is refused, run `/mcp` again.

## Skills

- `skills/desearch/SKILL.md` tells the agent which of these tools to call: `search-api` and `search` (Web Search), `extract` and `fetch` (Extract), and the People Search and Company Search tools.
- `skills/desearch-people-search/SKILL.md` covers People Search: `people-search` (billed), `people-search-status`, `people-search-pause`, `people-search-resume`, `people-search-cancel`, `people-search-tasks`, `people-profiles` and `people-search-export`.
- `skills/desearch-company-search/SKILL.md` covers Company Search: `company-search` and `company-enrich` (billed), `company-search-status`, `company-search-pause`, `company-search-resume`, `company-search-cancel` and `company-search-tasks`.
