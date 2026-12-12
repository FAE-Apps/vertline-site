# Vertline site

Public Home, Support, Privacy and Terms pages for Vertline: Ultra Trainer (FAE Apps), served by GitHub Pages at https://fae-apps.github.io/vertline-site/.

Privacy and Terms are generated from the app repo's `docs/legal/*.md` so the web copy matches the in-app copy: run `python3 -I build.py <path to the vertline app repo>` (default `../vertline`) after any legal change, then commit. The script needs only the Python standard library.

Pages: `index.html`, `support.html`, `privacy.html`, `terms.html`. `.nojekyll` makes Pages serve the files as they are.
