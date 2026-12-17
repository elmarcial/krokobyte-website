# Krokobyte

A free, static directory of practical software for small contractors and local businesses. The site is hand-written HTML, one CSS file, and a little vanilla JavaScript. There is no framework and no build step.

## Deploy

Cloudflare Pages, connected to `main`:

- Build command: none
- Output directory: `/` (the repository root)

`_redirects` sends `/go/<tool>` to each vendor's homepage with a 302 until an affiliate URL is ready. Do not add tracking parameters. Each rule has a `# TODO: replace with affiliate URL` comment.

## Edit the pages

Page copy lives in `scripts/build_pages.py`. Regenerate the HTML, sitemap, robots file, and redirects with:

```bash
python3 scripts/build_pages.py
python3 scripts/check_links.py
```

You do not need to run that to deploy. The generated pages are already in the repo. Re-running the script overwrites the HTML.

## Local preview

```bash
python3 -m http.server 8765
```

Open `http://127.0.0.1:8765/`. Root-relative links need a local server; opening the files directly will not resolve them.
