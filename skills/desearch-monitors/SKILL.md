---
name: desearch-monitors
description: Watch a topic, brand, account, hashtag, or advertiser over time with the Desearch Monitors MCP tools. A monitor reruns a search on a schedule over web, X, Reddit, YouTube, Threads, TikTok, Instagram, Facebook, and Meta Ad Library ads and keeps only the new items that match. Use when the user asks to track mentions, follow accounts or hashtags, get alerts or a digest of what is new, or to read, change, pause, or delete a monitor they have. Every run is billed until the monitor is paused or deleted.
---

# Desearch Monitors

A monitor is a search that reruns on a schedule. Each run searches its sources inside a window that starts where the previous run ended, or reads the newest posts of each watched account and hashtag. It drops everything the monitor has already seen and screens the new items with an AI classifier: `relevant` (is it about what the query watches), `new_info` (is it news rather than an evergreen page), and one yes/no question per criterion. An item's `score` is the lowest of `relevant` and the criteria, times 100, and the item is kept at `min_score` (API default 60; 0 keeps every new post). Read kept items with `monitor-items` or `monitor-run`; with a webhook they are also sent to it. Public data only.

The hosted Desearch MCP server (`https://mcp.desearch.ai/mcp`, signed in with your Desearch account) lists the twelve tools below and `balance`. For a one-time question, use a search tool instead (`search-api`, `x-search`, or the `desearch-social` skill): a monitor keeps running, and billing each run, until it is paused or deleted.

## Billing

Creating, reading, changing, and deleting monitors is free. Each run is billed when it ends:

- its searches, at their list price (current prices are at https://desearch.ai/pricing);
- TikTok, Instagram, Facebook, and Meta ads per read: $3.00 per 1,000 reads ($0.003 a read), whatever the number of posts. A read is one watched account, hashtag, or Facebook page, one TikTok keyword search, or one Ad Library search. An empty or private TikTok account takes two reads, so the hold counts two per TikTok account;
- a watched X account about $0.003 (its 20-post timeline), and a watched subreddit, YouTube channel, or Threads account $0.00207 each, so ten watched accounts cost about ten searches;
- AI screening, $0.05 per 1,000 new items screened;
- the summary's LLM usage plus 50%, when `summary` is on.

A run with no new items still pays for its searches. While a run is queued or running, the most it can cost (`max_run_cost_usd`) is held on the balance; the run is billed what it used and the rest is released. A run that cannot be held fails with `insufficient_credits` and pauses the monitor.

Two tools start a billed run: `monitor-create` (its first run is queued at once unless `run_now` is false) and `monitor-trigger`. `monitor-estimate`, `monitor-list`, `monitor-get`, `monitor-update`, `monitor-delete`, `monitor-runs`, `monitor-run`, `monitor-items`, `monitor-webhook-test`, and `monitor-webhook-rotate-secret` are free. A run's `reserved_usd` is its hold, and its `cost_usd` is null until the run is billed; both are in `monitor-runs` and `monitor-run`.

## Workflow

1. **Check what the user already has.** Call `monitor-list` (free). An account holds at most 25 monitors, and the user may already watch this topic.
2. **Choose the sources.** See "Sources" below. `web`, `x`, `reddit`, `youtube`, and `meta_ads` search by keyword. To follow particular people, pages, or tags, watch their accounts or hashtags instead.
3. **Estimate.** Call `monitor-estimate` with the same `sources`, counts, watched accounts and hashtags, `summary`, and `interval` you plan to create. It returns the most one run can cost (`max_run_cost_usd`), how many runs a month the interval makes, the most a month can cost, and a breakdown per source. It is free and creates nothing. A run is billed only what it used, which is usually less. Unlike `monitor-create`, it does not refuse `instagram` or `facebook` without accounts or hashtags.
4. **Confirm before creating.** Tell the user the sources, the interval, the most one run and one month can cost, and that the monitor bills every run until it is paused or deleted. Call `monitor-create` only when the user asks for the monitor.
5. **Create once.** Call `monitor-create` one time and keep the returned `monitor_id`. It takes no idempotency key, so if the call fails or times out, call `monitor-list` before you try again, or the user may end up with two monitors that both bill. With `webhook_url` set, the response has `webhook_secret`, which is shown only there: give it to the user to store.
6. **Read what it found.** `monitor-runs` lists the runs with their status (`queued`, `running`, `completed`, `failed`, `cancelled`). `monitor-run` with a `run_id` returns one run with the items it kept, most relevant first, its stats, summary, and cost. `monitor-items` returns everything the monitor kept across its runs, newest first; filter with `source` and page with `next_cursor` (null on the last page). To get only what is new since your last read, keep the first `item_id` you saw and stop paging when you reach it.
7. **Run it now only on request.** `monitor-trigger` queues one run outside the schedule and returns its `run_id`. It costs one run (at most the monitor's `max_run_cost_usd`) and works on a paused monitor too. Poll `monitor-run` with the `run_id`.

## Sources

`sources` takes any of `web`, `x`, `reddit`, `youtube`, `threads`, `tiktok`, `instagram`, `facebook`, and `meta_ads` (API default `web` and `x`). Each run searches each source once with the `query`, or reads its watched accounts and hashtags. With watched accounts or hashtags, the query and criteria still decide what is kept.

- `web`: `web_count` pages per run: 10 (API default), 15, or 20.
- `x`: `x_count` newest posts per run (1 to 100, API default 20), with optional `x_lang` and `x_min_likes`. Or `x_accounts` (up to 10 usernames): the source then reads their newest posts instead of searching, and `x_count` is not used.
- `reddit`: keyword search, or `reddit_subreddits` (up to 10).
- `youtube`: keyword search, or `youtube_channels` (up to 10: an `@handle`, a `UC...` channel ID, or a channel URL).
- `threads`: keyword search returns loosely matched posts, so `threads_accounts` (up to 10) works better.
- `tiktok`: `tiktok_count` posts per run: 10 (API default), 20, or 30. TikTok search has no working date filter and ranks by relevance, so a keyword monitor finds a new video only when it reaches TikTok's top results. To follow creators or a tag, use `tiktok_accounts` or `tiktok_hashtags` (up to 10 each).
- `instagram`: no keyword search. It needs `instagram_accounts` or `instagram_hashtags` (up to 10 each), or the API answers 422. Each run reads up to 12 newest posts per account and up to 12 posts per hashtag.
- `facebook`: no keyword search and no hashtag feed. It needs `facebook_pages` (1 to 10: a page name, a numeric page ID, or a page URL), or the API answers 422. Each run reads up to 10 newest posts per page. For ads by keyword, use `meta_ads`.
- `meta_ads`: searches the Meta Ad Library with the query, `meta_ads_count` ads per run: 10 (API default), 20, or 30. Write the query as keywords (a brand, a product, or a short phrase such as "ChatGPT"); a sentence finds nothing. An ad counts as new the first time a run sees it if it started within the last 30 days. Ads are screened with their own relevance question and have no `new_info`.

A hashtag feed lists popular posts before recent ones, from any account, so it finds posts outside the watched accounts. A new post can reach the feed days late, so a run keeps the hashtag posts from the last 7 days that the monitor has not seen. Names and hashtags are sent as given and the API returns them cleaned; one it cannot read is a 422. Put the 422's message in front of the user rather than guessing another name.

Other `monitor-create` arguments: `query` (required, 3 to 500 characters, in plain words), `name` (a label), `criteria` (up to 5 conditions of up to 300 characters, each one yes/no question), `interval` (`1h`, `3h`, `6h`, `12h`, `1d`, the API default, or `7d`), `min_score` (0 to 100), `summary` (a short digest of what each run keeps), `metadata` (the user's own labels, up to 20 keys), and `run_now`.

## What an item holds

Each item has `item_id`, `run_id`, `source`, `url`, `title`, `text` (cut to 1,000 characters), `author`, `published_at`, `score`, `signals`, `found_at`, and `data` by source (for example X likes, reposts, replies, and views; Reddit subreddit, score, and comments; Meta ads page, call to action, and landing page link). The metrics are the post's when the run found it. An item read from a watched account has `data.account`, and one from a watched hashtag has `data.hashtag`. Media and thumbnail links on TikTok, Instagram, and Facebook items expire after a few days.

A run's `stats.sources.<source>.accounts_failed` and `hashtags_failed` list watched accounts and hashtags it could not read. The source fails only when all of them do.

## Changing, pausing, and deleting

- `monitor-update` changes a monitor and returns it. Send only what changes, with one exception: the per-source options (`web_count`, `x_count`, `x_lang`, `x_min_likes`, `x_accounts`, `reddit_subreddits`, `youtube_channels`, `tiktok_count`, `tiktok_accounts`, `tiktok_hashtags`, `threads_accounts`, `instagram_accounts`, `instagram_hashtags`, `facebook_pages`, `meta_ads_count`) replace the monitor's options as a whole. Call `monitor-get` first and send every option you want to keep, including its watched accounts and hashtags; an empty list watches none. The old values are not kept.
- To stop a monitor for a while, call `monitor-update` with `status` `paused`. `status` `active` resumes it, also after a pause for credits or a failing webhook.
- `monitor-delete` removes a monitor for good. A queued run is cancelled and its hold released, and its runs and items are no longer readable. It cannot be undone, so call it only when the user asks to delete, and offer a pause when they only want it to stop.

A monitor's `paused_reason` is `user`, `insufficient_credits`, or `webhook_failing`. `balance` (free) shows what the account can still spend.

## Webhooks

- Set `webhook_url` only to an HTTPS URL the user gave you. Kept items are sent to it as signed POSTs; it must be on a public address, and redirects are not followed.
- `webhook_events` picks what is sent: `monitor.items.found` (a run kept at least one item), `monitor.run.completed` (every completed run), and `monitor.run.failed`. The API default is `monitor.items.found` and `monitor.run.failed`.
- `webhook_secret` signs the deliveries. It is returned only when a webhook is created, when `monitor-update` sets a new `webhook_url`, and by `monitor-webhook-rotate-secret`. No tool reads it back later.
- `monitor-webhook-test` sends one signed `monitor.test` event with a sample item and reports `delivered`, `status_code`, `error`, and `duration_ms`. It is free, is not retried, and does not count as a failed delivery.
- `monitor-webhook-rotate-secret` replaces the secret. The old one stops verifying deliveries at once, so call it only when the user asks, and tell them to update their endpoint before the next run.
- A failed delivery is retried after 1, 5, 30, 120, and 360 minutes. Five failed deliveries in a row pause the monitor (`paused_reason` `webhook_failing`). `monitor-get` shows the newest delivery in `webhook.last_delivery`; a `pending` delivery with an error is being retried.
- `monitor-update` with `remove_webhook` true removes the webhook. Do not combine it with `webhook_url`.

## Errors

- 402: the balance cannot hold one run. `monitor-create` answers it even with `run_now` false, and `monitor-trigger` answers it too.
- 409 `too_many_monitors`: the account already has 25 monitors.
- 409 `run_in_progress`: `monitor-trigger` while a run is queued or running.
- 422: a source without what it needs (`instagram` without accounts or hashtags, `facebook` without pages), or a name the API cannot read. `monitor-update` is checked the same way against the monitor as changed.
- 400: `monitor-webhook-test` or `monitor-webhook-rotate-secret` on a monitor with no webhook.
