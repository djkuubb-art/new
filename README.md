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

## Main files
- `index.html` — page structure
- `styles.css` — all styling
- `app.js` — dictionaries and localization logic
- `api/geo.js` — country lookup
- `api/go.js` — affiliate redirect preserving tracking parameters
