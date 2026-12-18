---
name: desearch
description: Choose which Desearch MCP tool to call. Use when the task needs a web search, a public page as text, markdown or HTML, a list of people or creators who match a description, or a list of companies with their public contacts and leaders (or the contacts of domains the user already has).
---

# Desearch

Pick one Desearch tool from this list. Do not call a tool that is not on it.

The plugin connects to the hosted Desearch MCP server at `https://mcp.desearch.ai/mcp/search` and sends the user's Desearch API key with each request. It offers four things: Web Search, Extract, People Search, and Company Search. Web Search and Extract send read requests; they do not post, follow, delete, or change an account. People Search and Company Search start billed background jobs, and their own tools follow, pause, resume, or cancel them. For People Search, follow the `desearch-people-search` skill. For Company Search and Company Enrich, follow the `desearch-company-search` skill.

## Which tool

### Web Search

- **Search API** (`search-api`): The main web search, on the Desearch index. Ranked web pages, each with the passage that best matches the query. Arguments: `query` (required), `mode` (optional, `fast` or `balanced`), `count` (optional, 10, 15, or 20), `start_date` and `end_date` (optional, YYYY-MM-DD), `include_domains` (optional, at most 100: only pages on these domains or their subdomains), `exclude_domains` (optional, at most 1,200; wins over `include_domains`), `summary` (optional, adds a short answer written from the results with numbered citations, at no extra charge; `[n]` in `summary.text` refers to `summary.citations[].index`, and `summary` is null when it could not be written), `highlights` (optional), `page_text` (optional, adds each page's full text). The cost is in the result body as `cost_usd` and `usage_count`.
- **Search** (`search`): Web search that returns `results` with `id`, `title`, and `url`. Argument: `query` (required). Use it when a client asks for a plain search tool, then read a result with `fetch`.

### Extract

- **Extract** (`extract`): Read one public URL as text, markdown or HTML. Arguments: `url` (required), `format` (optional, `text`, `markdown` or `html`), `js` (optional), `wait` (optional milliseconds), `full_page` (optional, `text` only: every visible section of the page instead of its main content). Errors carry an `error_code`: `js_required` (retry with `js: true`), `blocked` (the site refused or showed a bot check), `page_not_found`.
- **Fetch Page** (`fetch`): Read one public page as text. Argument: `id` (required, an `http` or `https` URL, usually a `search` result URL).

Web Search and Extract work on the open web. They do not read or return pages of social networks.

### People Search

Finds people and creators on X, YouTube, LinkedIn, or TikTok who match a plain language description, from their public posts, videos, and profiles: `people-search` (billed), `people-search-status`, `people-search-pause`, `people-search-resume`, `people-search-cancel`, `people-search-tasks`, `people-profiles`, and `people-search-export`. See the `desearch-people-search` skill before calling them.

### Company Search

Finds companies on the web that match a plain language description, or reads the domains the user sends, with each company's public emails, phones, social profiles, and leaders: `company-search` and `company-enrich` (billed), `company-search-status`, `company-search-pause`, `company-search-resume`, `company-search-cancel`, and `company-search-tasks`. See the `desearch-company-search` skill before calling them.

## Errors

`HTTP 401` means the API key is missing or wrong: ask the user to set `DESEARCH_API_KEY` (see the README for their app). A paid tool the account balance cannot cover fails with `HTTP 402: Insufficient balance`.

## When not to use these tools

Skip Desearch when the task is only about files in the current project, or when the text you need is already in the conversation. These tools do not browse a logged in site, post anywhere, contact the people or companies they find, or change Desearch account settings.
