const TITLES = {
  uk: 'Click to accept the invitation',
  gb: 'Click to accept the invitation',
  ie: 'Click to accept the invitation',
  au: 'Click to accept the invitation',
  nz: 'Click to accept the invitation',
  us: 'Click to accept the invitation',
  ca: 'Click to accept the invitation',
  sg: 'Click to accept the invitation',
  de: 'Klicke, um die Einladung anzunehmen',
  at: 'Klicke, um die Einladung anzunehmen',
  ch: 'Klicke, um die Einladung anzunehmen',
  nl: 'Klik om de uitnodiging te accepteren',
  be: 'Klik om de uitnodiging te accepteren',
  fr: 'Clique pour accepter l’invitation',
  it: 'Clicca per accettare l’invito',
  es: 'Haz clic para aceptar la invitación',
  pt: 'Clica para aceitar o convite',
  pl: 'Kliknij żeby odebrać zaproszenie',
  se: 'Klicka för att acceptera inbjudan',
  no: 'Klikk for å godta invitasjonen',
  dk: 'Klik for at acceptere invitationen',
  fi: 'Klikkaa hyväksyäksesi kutsun',
  gr: 'Κάνε κλικ για να αποδεχτείς την πρόσκληση',
  cy: 'Κάνε κλικ για να αποδεχτείς την πρόσκληση',
  hr: 'Klikni za prihvaćanje pozivnice',
  si: 'Klikni za sprejem povabila',
  sk: 'Klikni a prijmi pozvanie',
  cz: 'Klikni a přijmi pozvání',
  hu: 'Kattints a meghívás elfogadásához',
  bg: 'Кликни, за да приемеш поканата',
  ro: 'Apasă pentru a accepta invitația',
  ee: 'Klõpsa kutse vastuvõtmiseks',
  lt: 'Spustelėk, kad priimtum kvietimą',
  lv: 'Noklikšķini, lai pieņemtu uzaicinājumu',
  ua: 'Натисни, щоб прийняти запрошення',
  il: 'לחץ כדי לקבל את ההזמנה'
};

const LOCALES = {
  uk: 'en_GB', gb: 'en_GB', ie: 'en_IE', au: 'en_AU', nz: 'en_NZ',
  us: 'en_US', ca: 'en_CA', sg: 'en_SG',
  de: 'de_DE', at: 'de_AT', ch: 'de_CH',
  nl: 'nl_NL', be: 'nl_BE', fr: 'fr_FR', it: 'it_IT', es: 'es_ES',
  pt: 'pt_PT', pl: 'pl_PL', se: 'sv_SE', no: 'nb_NO', dk: 'da_DK',
  fi: 'fi_FI', gr: 'el_GR', cy: 'el_CY', hr: 'hr_HR', si: 'sl_SI',
  sk: 'sk_SK', cz: 'cs_CZ', hu: 'hu_HU', bg: 'bg_BG', ro: 'ro_RO',
  ee: 'et_EE', lt: 'lt_LT', lv: 'lv_LV', ua: 'uk_UA', il: 'he_IL'
};

const HTML_LANG = {
  uk: 'en-GB', gb: 'en-GB', ie: 'en-IE', au: 'en-AU', nz: 'en-NZ',
  us: 'en-US', ca: 'en-CA', sg: 'en-SG',
  de: 'de', at: 'de', ch: 'de', nl: 'nl', be: 'nl', fr: 'fr',
  it: 'it', es: 'es', pt: 'pt', pl: 'pl', se: 'sv', no: 'no',
  dk: 'da', fi: 'fi', gr: 'el', cy: 'el', hr: 'hr', si: 'sl',
  sk: 'sk', cz: 'cs', hu: 'hu', bg: 'bg', ro: 'ro', ee: 'et',
  lt: 'lt', lv: 'lv', ua: 'uk', il: 'he'
};

const IMAGE = 'https://realmeetclub.com/pobrane%20(1).jpg?v=20260921-maria4';

const IMAGE_ALTS = {
  en: 'Profile photo', de: 'Profilfoto', nl: 'Profielfoto',
  fr: 'Photo de profil', it: 'Foto del profilo', es: 'Foto de perfil',
  pt: 'Foto de perfil', pl: 'Zdjęcie profilowe', sv: 'Profilbild',
  no: 'Profilbilde', da: 'Profilbillede', fi: 'Profiilikuva',
  el: 'Φωτογραφία προφίλ', hr: 'Profilna fotografija', sl: 'Profilna fotografija',
  sk: 'Profilová fotografia', cs: 'Profilová fotografie', hu: 'Profilkép',
  bg: 'Профилна снимка', ro: 'Fotografie de profil', et: 'Profiilipilt',
  lt: 'Profilio nuotrauka', lv: 'Profila fotoattēls', uk: 'Фото профілю',
  he: 'תמונת פרופיל'
};

const esc = (value = '') => String(value)
  .replace(/&/g, '&amp;')
  .replace(/</g, '&lt;')
  .replace(/>/g, '&gt;')
  .replace(/"/g, '&quot;')
  .replace(/'/g, '&#39;');

export async function onRequest({ request, params, env }) {
  const market = String(params.market || '').toLowerCase();
  const title = Object.prototype.hasOwnProperty.call(TITLES, market) ? TITLES[market] : null;

  if (!title) {
    return Response.redirect(new URL('/uk/post', request.url), 302);
  }

  const requestUrl = new URL(request.url);
  const canonical = `${requestUrl.origin}${requestUrl.pathname}`;
  const lang = HTML_LANG[market] || 'en';
  const locale = LOCALES[market] || 'en_GB';
  const dir = market === 'il' ? 'rtl' : 'ltr';
  const imageAlt = IMAGE_ALTS[lang.split('-')[0]] || IMAGE_ALTS.en;

  // Serve the same landing for country base paths, arbitrary suffixes and legacy
  // profile links. Fetch the root asset directly: Pages redirects do not run here.
  const page = await env.ASSETS.fetch(new Request(new URL('/', request.url), request));
  if (page.status !== 200) return page;

  const headers = new Headers(page.headers);
  headers.set('Content-Type', 'text/html; charset=utf-8');
  headers.set('Cache-Control', 'private, no-store, no-cache, max-age=0, must-revalidate');
  headers.set('CDN-Cache-Control', 'no-store');
  headers.set('Cloudflare-CDN-Cache-Control', 'no-store');
  headers.set('X-Robots-Tag', 'noindex, follow, noarchive');
  headers.delete('Content-Length');
  headers.delete('ETag');

  const meta = (content) => ({
    element(element) { element.setAttribute('content', content); }
  });
  const remove = { element(element) { element.remove(); } };

  return new HTMLRewriter()
    .on('html', {
      element(element) {
        element.setAttribute('lang', lang);
        element.setAttribute('dir', dir);
      }
    })
    .on('title', { element(element) { element.setInnerContent(title); } })
    .on('meta[name="robots"]', meta('noindex,follow,noarchive'))
    .on('meta[name="description"]', meta(title))
    .on('meta[property="og:title"]', meta(title))
    .on('meta[property="og:description"]', meta(title))
    .on('meta[property="og:url"]', meta(canonical))
    .on('meta[property="og:image"]', meta(IMAGE))
    .on('meta[property="og:image:secure_url"]', meta(IMAGE))
    .on('meta[property="og:image:type"]', meta('image/jpeg'))
    .on('meta[name="twitter:title"]', meta(title))
    .on('meta[name="twitter:description"]', meta(title))
    .on('meta[name="twitter:image"]', meta(IMAGE))
    .on('link[rel="canonical"]', remove)
    .on('meta[property="og:locale"]', remove)
    .on('meta[property="og:image:alt"]', remove)
    .on('meta[property="og:image:width"]', remove)
    .on('meta[property="og:image:height"]', remove)
    .on('head', {
      element(element) {
        element.append(`<link rel="canonical" href="${esc(canonical)}"><meta property="og:locale" content="${esc(locale)}"><meta property="og:image:alt" content="${esc(imageAlt)}"><meta property="og:image:width" content="1152"><meta property="og:image:height" content="1728">`, { html: true });
      }
    })
    .transform(new Response(page.body, { status: 200, headers }));
}
