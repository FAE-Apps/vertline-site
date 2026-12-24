# Vertline site

Public pages for Vertline: Ultra Trainer (FAE Apps), served by GitHub Pages at https://fae-apps.github.io/vertline-site/.

`python3 -I build.py` builds home, support and the race guides. It needs only the Python standard library.

`python3 -I build.py --legal ../vertline` also rebuilds `privacy.html` and `terms.html` from the app repo's `docs/legal/*.md`. **Only run it when that text matches the app version people can download**: the app repo can be ahead of the App Store.

## What to publish when

| Moment | Change |
|---|---|
| 1.0.0 is approved and live | `site.json`: `store_live` to `true`. Turns on the store link and Safari's app banner. Add Apple's official badge as `app-store-badge.svg` and the build uses it. |
| Before 1.0.1 is submitted | Privacy policy, worded "from version 1.0.1": run with `--legal`, and commit only `privacy.html` if the new prices aren't live yet. |
| The day new prices go live in App Store Connect | `site.json` prices, and `terms.html` with `--legal`. |

## Race guides

`races.json` holds the facts, each taken from the race's own website. After re-checking a race, update `RACES_CHECKED` in `build.py`. Never use race logos, and keep the "not affiliated" line. Screenshots (`shot-*.jpg`) are the app's sample race in miles and feet; Premium screens carry a Premium tag.
