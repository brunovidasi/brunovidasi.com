# brunovidasi.com

Personal portfolio site for Bruno Vieira — Full Stack / Front-End Developer based in Sydney, Australia.

Live at [brunovidasi.com](https://brunovidasi.com).

## What it is

A single-page portfolio styled as a code editor. The whole site is built to look and feel like VS Code: a title bar, a collapsible file explorer, tabs, and an editor pane. Each "file" in the explorer (`intro.js`, `readme.md`, `experience.js`, `skills.json`, `landing-pages.html`, etc.) opens a panel with real content — bio, work experience, education, skills, and project showcases (landing pages, mini tools, eDM/email templates and modules, freelance work, contact details, resume/documents).

Sections are deep-linkable via clean URL paths (e.g. `brunovida.si/experience`, via the History API plus an `.htaccess` rewrite so direct visits/refreshes resolve to the app), and the layout adapts to a mobile menu on small screens.

## How it was built

- **Vanilla HTML/CSS/JS** — no framework, and no build step to develop it. The whole app is `index.html`, `css/style.css`, and a set of native ES modules under `js/`, loaded straight from `js/main.js`.
- **Deploy-time bundle** — the one build step lives in the deploy workflow: `scripts/build-assets.mjs` bundles and minifies the JS into one file, minifies the CSS, and names both by content hash so `.htaccess` can cache them for a year. It rewrites `index.html` to match, so it only runs in CI; locally the site is served as-is.
- **Data-driven content** — project listings (landing pages, mini tools, eDM work/tools, site history, taglines) live in JSON files under `json/`, which `js/projects.js` fetches and renders into the matching panel. Adding a project is a JSON edit, not a markup edit.
- **GitHub panel** — `.gitconfig` shows my profile, repos, languages and contribution calendar. `scripts/fetch-github.mjs` snapshots them into `json/github.json` via the GraphQL API during the deploy workflow (on push and daily), using the `GH_STATS_TOKEN` repo secret so no token ever reaches the browser. Without that file the panel falls back to the public REST API. Locally: `GH_TOKEN=$(gh auth token) node scripts/fetch-github.mjs`.
- **Custom "editor" UI** — the file tree, tab bar, active-file state, and folder expand/collapse are hand-rolled in JS, mimicking VS Code's explorer/tabs behavior rather than using a UI library.
- **Static hosting** — plain static assets (HTML/CSS/JS/JSON/images), no server-side runtime required. It's on Namecheap shared hosting (cPanel), in `public_html`; `brunovidasi.com` is an alias of `brunovida.si` there, and `app/` and `social/` are also the roots of `app.` and `follow.` on both domains.
- **Deploy** — every push to `main`, and a daily run, builds the assets and rsyncs the site over SSH (`.github/workflows/deploy.yml`), sending only what changed and deleting what the repo no longer has, except the server's own files, which it protects. Run by hand from the Actions tab, it's a dry run by default. The game and record collections are separate sites with their own repos, at `games.brunovidasi.com` and `music.brunovidasi.com`; `/games` and `/music` here redirect there.
- **`projects/`** — hosts the actual project work referenced by the portfolio: landing pages, mini web tools, eDM (email) kinetic modules and automation tools, prototypes, and archived past versions of this site itself (2012–2025) for a visual history of the site's evolution.

## Structure

```
index.html          Markup for the editor shell and all content panels
css/style.css        All styling (VS Code–inspired theme, responsive layout)
js/                   ES modules — main.js is the entry point and wires the rest:
                        config.js / state.js    workspace data, mutable app state
                        router.js               path + hash routing, deep links
                        explorer.js / tabs.js   file tree, tab bar, context menus
                        tool-tabs.js            mini-tools and games as editor tabs
                        panels.js / cards.js    panel switching, project card markup
                        projects.js             JSON fetch + grid rendering
                        websites.js             websites/web-systems list & detail
                        terminal.js             the built-in shell
                        search.js / palette.js  workspace search, Quick Open, palette
                        actions.js              delegated data-act handlers
                        boot.js                 boot sequence, taglines, DEV toggle
                        theme.js                colour themes (Preferences: Color Theme)
                        glyphs.js / markers.js  living background, sliding tab/file markers
json/                 Content data (projects, tools, site history, taglines)
assets/               Favicons, logo
img/                  Site images
projects/              Actual project code referenced/showcased by the portfolio
```
