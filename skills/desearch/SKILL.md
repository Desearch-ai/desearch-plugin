---
name: desearch
description: Choose which Desearch MCP tool to call. Use when the task needs web search, a public web page as text, markdown or HTML, finding people and creators who match a description, or finding companies and their public contacts and leaders (or enriching domains you already have).
---

# Desearch

Pick one Desearch tool from this list. Call only the tools named here.

The plugin connects to the hosted Desearch MCP server at `https://mcp.desearch.ai/mcp/search` over HTTPS. The person signs in with their Desearch account through the host (run `/mcp` and choose Continue with Desearch); the plugin stores no key or token. It covers four things: Web Search (`search-api`, `search`), Extract (`extract`, `fetch`), People Search and Company Search. Web Search and Extract send read requests and do not post, follow, delete, or change an account. `people-search` starts a billed background search, and `people-search-pause`, `people-search-resume`, and `people-search-cancel` pause, resume, or cancel one. `company-search` and `company-enrich` start billed background company tasks, and `company-search-pause`, `company-search-resume`, and `company-search-cancel` pause, resume, or cancel one. Each result shows what it cost: `search-api` as `cost_usd` and `usage_count` in the result body, other calls in a cost note next to the result. For People Search, follow the `desearch-people-search` skill. For Company Search and Company Enrich, follow the `desearch-company-search` skill.

## Which tool

- **Search** (`search`): Web search that returns `results` with `id`, `title`, and `url`. Argument: `query` (required). Use this when a client asks for a search tool.
- **Fetch Page** (`fetch`): Read one public page as text. Argument: `id` (required, an `http` or `https` URL, usually a `search` result URL).
- **Search API** (`search-api`): Web search on the Desearch index. Ranked web pages, each with the passage that best matches the query. Arguments: `query` (required), `mode` (optional, `fast` or `balanced`), `count` (optional, 10, 15, or 20), `start_date` and `end_date` (optional, YYYY-MM-DD), `include_domains` (optional, at most 100: only pages on these domains or their subdomains), `exclude_domains` (optional, at most 1,200; wins over `include_domains`), `summary` (optional, adds a short answer written from the results with numbered citations, at no extra charge; `[n]` in `summary.text` refers to `summary.citations[].index`, and `summary` is null when it could not be written), `highlights` (optional), `page_text` (optional, adds each page's full text).
- **Extract** (`extract`): Read one public URL as text, markdown or HTML. Arguments: `url` (required), `format` (optional, `text`, `markdown` or `html`), `js` (optional), `wait` (optional milliseconds), `full_page` (optional, `text` only: every visible section of the page instead of its main content). Errors carry an `error_code`: `js_required` (retry with `js: true`), `blocked` (the site refused or showed a bot check), `page_not_found`.
- **People Search** (`people-search`): Start a billed background search for people on `x`, `youtube`, `linkedin`, or `tiktok` who match a plain-language description. Arguments: `platform` and `query` (required), `count`, `min_score`, `exclude`, `idempotency_key`, and platform filters. See the `desearch-people-search` skill before calling it.
- **People Search Status** (`people-search-status`): Status, progress, cost, and a page of people for one task. Arguments: `task_id` (required), `cursor`, `limit`, `include_people`.
- **Pause People Search** (`people-search-pause`): Pause a task. Argument: `task_id` (required).
- **Resume People Search** (`people-search-resume`): Resume a paused task with no new charge. Argument: `task_id` (required).
- **Cancel People Search** (`people-search-cancel`): Stop a task for good; only people already delivered are billed. Argument: `task_id` (required). Cancel cannot be undone.
- **List People Search Tasks** (`people-search-tasks`): Your searches, newest first. Arguments: `platform`, `status`, `limit`, `cursor`, all optional.
- **List People Found** (`people-profiles`): Everyone your searches found on one platform, with filters. Free; it does not start a search. Arguments: `platform` (required) and optional filters.
- **Export People Found** (`people-search-export`): One search (`task_id`) or everyone found on a platform (`platform`) as CSV or JSON Lines text. Optional `format` (`csv` or `jsonl`), the `people-profiles` filters, and `max_rows` (1 to 1000, default 100). Free.
- **Company Search** (`company-search`): Start a billed background task that finds companies on the web matching a plain-language description, with each one's public emails, phones, social profiles, and leaders. Arguments: `query` (required), `count`, `min_score`, `exclude`, `countries`, `require`, `max_cost_usd` (a search budget; set it only when the user agreed to the amount, because the search effort is charged even when few companies are found), `continue_from` (an ended Company Search's `task_id`, to find only new companies), `roles`, `infer_emails`, `verify_emails`, `metadata`, `idempotency_key`. See the `desearch-company-search` skill before calling it.
- **Company Enrich** (`company-enrich`): Start a billed background task that collects the same data for domains you already have, one company per domain, with no fit score. Arguments: `domains` (required, 1 to 200), `roles`, `infer_emails`, `verify_emails`, `metadata`, `idempotency_key`. See the `desearch-company-search` skill before calling it.
- **Company Search Status** (`company-search-status`): Status, progress, cost, and a page of companies for one Company Search or Company Enrich task. Arguments: `task_id` (required), `cursor`, `limit`, `include_companies`.
- **Pause Company Search** (`company-search-pause`): Pause a company task. Argument: `task_id` (required).
- **Resume Company Search** (`company-search-resume`): Resume a paused company task with no new charge. Argument: `task_id` (required).
- **Cancel Company Search** (`company-search-cancel`): Stop a company task for good; only companies already delivered are billed (a search with `max_cost_usd`: its search effort so far when that is more). Argument: `task_id` (required). Cancel cannot be undone.
- **List Company Search Tasks** (`company-search-tasks`): Your Company Search and Company Enrich tasks, newest first. Arguments: `type` (`search` or `enrich`), `status`, `limit`, `cursor`, `metadata`, all optional.

## When not to use these tools

Skip Desearch when the task is only about files in the current project, or when the text you need is already in the conversation. These tools do not browse a logged-in site, post anywhere, contact the people or companies they find, or change Desearch account settings.
