# Arcade analytics
Umami Cloud Hobby (EU, free, up to 100,000 events/month; 6 month data retention).
- Only arcade pages on takumi-pon.github.io/yorimichi-arcade/ load analytics.js.
- Pageviews / visitors: catalog and each game's tutorial; `games/NNN/play.html` means the game screen was opened.
- `game_interaction`: the first trusted pointer interaction with a game canvas per page load, with only game ID. This is an interaction proxy, not guaranteed completion. Count sessions, not event totals, when estimating people.
- No cookies, distinct IDs, replay, heatmaps or input content. Query and fragment excluded; referrer reduced to origin. Honor DNT/GPC. Analytics failure must not block play.
- Add `<script async src="../../analytics.js"></script>` to future tutorials and play pages, and a bilingual privacy notice. Keep game URLs consistent.
- QA: open each target with `?qa=1` and filter by tag `qa`; remove QA from normal reports by selecting tag `public`. Do not publish dashboard/share links.
- Privacy details: https://umami.is/privacy-faq
