# UrmiNexus marketing website prototype

This folder is the standalone X1 marketing prototype. It uses the approved UX and visual tokens without changing the blueprint or the offline design board.

## Run locally

From this folder, serve these files over a loopback HTTP server (for example, `python -m http.server 4173 --bind 127.0.0.1`). Open `http://127.0.0.1:4173/`. There is no build step, package install, external asset or account requirement. Opening `index.html` directly also supports the prototype links.

| Route | Completion and prototype boundary |
|---|---|
| `index.html` | Public home: product, builder and CRM explanations, scope, FAQ, responsive navigation, illustrative product examples and prototype contact form. |
| `pricing.html` | Approved catalog-unavailable state and policy readiness notice. No plan price, purchase, checkout or cancellation control. |
| `sign-up.html` | Planned registration destination with a clear unavailable notice. No account creation or password collection. |
| `sign-in.html` | Planned sign-in destination with a clear unavailable notice. No authentication or workspace access. |
| `styles.css` | Reusable button, badge, header/footer, form, card and layout roles using the approved tokens and reference breakpoints. |
| `app.js` | Keyboard/Escape navigation menu and client-only contact validation. No network or storage writes. |

The product examples are labelled illustrations, not live workspace screenshots or customer data. The form validates locally and never claims a message was sent. Authentication, real contact delivery, the catalog and legal approval are not implemented here. The static `canonical` and social URL metadata use the blueprint's reserved `.example` hostname as a placeholder and are `noindex,nofollow` in this prototype. Update them only with an approved real origin when a server-rendered/static production site is configured; a static demo does not provide per-route server responses or HTTP metadata.

The existing product app and design package were not changed. The host, runtime, API and provider choices remain pending. No deployment or production connection is claimed.
