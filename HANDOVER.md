# STRATTIQ website: handover for Claude (claude.ai)

Read this file fully before editing anything in this repo.

## What this is

The live marketing website for STRATTIQ (strattiq.com), a Dubai AI consultancy.
It is a static site. No build step, no npm, no framework install. Push to GitHub and any static host (GitHub Pages, Netlify, Vercel, Cloudflare Pages, cPanel) serves it as is.

## Business rules (apply to ALL copy)

- Never use em dashes or en dashes in any copy. Use periods, commas or colons.
- STRATTIQ offers ONE service, custom built for each business. No service pillars, tiers or packaged menus.
- Core USP: we understand the problem and complexity in your business, then implement automation and AI to make it simple and scalable.
- Tagline: "Complex business, made simple."

## File map

```
index.html                 Main page (all sections, nav, footer, SEO meta)
StrattiqBot.dc.html        "Tiq", the robot chat assistant (bottom right)
StrattiqBooking.dc.html    "Book a call" scheduler popup (EmailJS)
support.js                 Runtime that renders the .dc.html files. DO NOT EDIT.
_ds/.../styles.css         Design system base styles. Rarely edited.
_ds/.../_ds_bundle.js      Design system components. DO NOT EDIT.
assets/                    Logos and explainer videos used by the page
favicon*, apple-touch-icon.png, site.webmanifest, og-image-website.png
.nojekyll                  Required for GitHub Pages (keeps the _ds folder served). Keep it.
EmailJS Templates/         Setup notes for the booking emails
```

## How the files work (important)

Each `.dc.html` file is a normal HTML page that loads `support.js`. The runtime loads React 18 from unpkg and renders the markup inside `<x-dc>...</x-dc>`.

Each file has two parts:

1. **Template**: the HTML between `<x-dc>` and `</x-dc>`.
2. **Logic**: a `<script type="text/x-dc" data-dc-script>` block containing `class Component extends DCLogic { ... }` (works like a React class component without `render()`).

Template rules:

- `{{ name }}` inserts a value returned by `renderVals()` in the logic class. Dotted lookups only (`{{ user.name }}`). No expressions like `{{ a + b }}` or `{{ !x }}`. Compute those in `renderVals()`.
- Events: `onClick="{{ handler }}"` (camelCase, whole value).
- Loops: `<sc-for list="{{ items }}" as="item">...</sc-for>` (`{{ $index }}` available).
- Conditionals: `<sc-if value="{{ flag }}">...</sc-if>`.
- Child components: `<dc-import name="StrattiqBot" hint-size="0px,0px"></dc-import>` loads the sibling file `StrattiqBot.dc.html`. Keep file names without spaces.
- Styling is **inline styles only** (`style="..."`). Hover/focus states use `style-hover="..."`, `style-focus="..."`. Do not add CSS classes or stylesheets.
- `<helmet>` at the top of the template holds fonts, `@keyframes`, body resets and the media-query zoom rules.
- Always close tags explicitly and double quote attributes.

Logic rules: plain JavaScript, no imports or TypeScript. The class must be named `Component`. Use `this.state`, `this.setState`, `this.props`, `componentDidMount`.

## Page sections (index.html, in order)

Nav (`#top`), Video (`#video`), Suite (`#suite`), Problems (`#problems`), How it works (`#how`), Pricing (`#pricing`), About (`#about`), Contact (`#contact`), Footer.
The nav switches to a compact menu button below 1100px wide.

## Brand

- Ink (background): `#0F1416`
- Teal (accent): `#2EC4B6`, dark teal for text on light: `#137A70`
- Light text: `#F2F5F5`, muted: `#A3ADB0`, `#C6CED0`, lines `#2E3638`
- Fonts: Archivo (400 to 800), Orbitron (500, 600) from Google Fonts
- Square corners, 2px borders, grid motif. No emoji.

## Tiq (StrattiqBot.dc.html)

- Answers come from the `kb(q)` method (keyword matching). Edit replies there.
- It also tries `window.claude.complete` first. That only exists inside Claude's preview, so on the live site it always uses `kb(q)`. To use a real AI model on the live site you need a small server endpoint (never put an API key in this repo), then call it from the `ask` flow in place of `window.claude`.
- Position logic reads the page `zoom` (see `Z()`), so keep the zoom rules in index.html in sync if you change them.

## Booking (StrattiqBooking.dc.html)

- Opens when anything dispatches `window.dispatchEvent(new Event('stq-open-booking'))`. "Book a call" buttons in index.html do this.
- Settings live in `CFG` at the top of the logic class: EmailJS service, public key, templates, notify email, working days (Mon to Fri), hours (`startMin` 600 = 10:00, `endMin` 1080 = 18:00, Dubai time), slot length, days ahead, minimum notice, meeting types.
- Sends two emails through EmailJS (lead to STRATTIQ, confirmation to the visitor) and offers an "Add to Google Calendar" link. The EmailJS public key is designed to be public. Restrict allowed domains to strattiq.com in the EmailJS dashboard.

## Zoom and responsiveness

- Normal size on phones, tablets, laptops and standard desktops.
- Screens 2400px and wider: `zoom: 1.2`. 3200px and wider: `zoom: 1.5`.
- Layout widths are computed in logic from `window.innerWidth`. Test at 375, 768, 1024, 1440 and 1920px after layout changes.

## SEO and social

Title, description, Open Graph and Twitter tags are in the real `<head>` of index.html so crawlers see them without JavaScript. The share image URL is absolute (`https://strattiq.com/og-image-website.png`). Update it if the domain changes.

## Deploy (GitHub Pages)

1. Push this folder as the repo root.
2. Settings, Pages, deploy from branch `main`, folder `/ (root)`.
3. For the custom domain add a `CNAME` file containing `strattiq.com` and set DNS at your registrar.
4. Keep `.nojekyll`.

Local preview: run `python3 -m http.server` in the folder and open http://localhost:8000. Opening index.html straight from disk will not work, because the components load over HTTP.

## Working with Claude on this repo

- Ask for targeted edits: "change the pricing paragraph to ...", "add a FAQ section after Pricing".
- Keep everything inline styled and in the existing visual style.
- Do not rewrite `support.js` or `_ds_bundle.js`.
- After edits, check no em or en dashes were introduced in copy.
