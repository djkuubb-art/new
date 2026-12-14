# RealMeetClub multilingual affiliate landing

Static Vercel landing page with native dictionary-based translations, country/language detection and a central affiliate redirect.

## Affiliate URL
Set `AFFILIATE_URL` in Vercel Environment Variables. The fallback is `https://www.realmeetclub.com/`.

## Language selection priority
1. Supported country in the first URL path segment, e.g. `/pl` or `/de/any/text`
2. `?lang=de` URL parameter
3. Visitor's saved manual choice
4. Country lookup (`/api/geo`)
5. Browser language
6. `en-GB`

## Cloudflare country URLs
The `cloudflare-production` branch deploys to the Cloudflare Pages project `realmeetclub-cf-test`.
Each supported country has a base route and a wildcard route in `_redirects`.
For example, `/pl`, `/pl/hello` and `/pl/any/nested/path` all load the Polish landing page
without changing the requested path or query parameters. No separate pages are needed for suffixes.
The language picker can still change the language during a visit; reopening a country URL selects its country's language again.
Keep these country routes in sync with `MARKET_LOCALE` in `market-links.js`.

Pages Functions render localized social-preview metadata on the server for every
supported country base URL and suffix, including existing `/pl/profile/mariapl`
links. The shared renderer is `lib/social-preview.js`; it preserves the invitation
titles, uses the shared social-preview JPEG, adds its dimensions and a neutral localized image description,
and sets canonical/`og:url` to the current domain and path (without query parameters).
Keep the country base and wildcard entries in `_routes.json` in sync too: those
entries determine whether Functions run. `_redirects` remains a static fallback;
the Functions fetch the root asset directly.

To check the real Pages routing and HTMLRewriter output locally, run
`npx --yes wrangler@4.169.1 pages dev . --ip 127.0.0.1 --port 8793 --inspector-port 9238 --compatibility-date 2026-11-27`
and then `python3 tests/test_social_preview.py --base-url http://127.0.0.1:8793 -v`.
The checks cover all 36 countries, base/nested/legacy URLs, current-domain canonical
URLs, metadata uniqueness, unchanged page body/photo, and static/API routing.
They do not follow redirects or fetch external URLs.

## Main files
- `index.html` — page structure
- `styles.css` — all styling
- `app.js` — dictionaries and localization logic
- `api/geo.js` — country lookup
- `api/go.js` — affiliate redirect preserving tracking parameters
