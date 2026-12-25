# benxy031.github.io

A Jekyll site in two parts:

1. **A mirror of the Gapcoin project site**, `gapcoin-project/gapcoin-project.github.io`
   - theme, layouts, collections, the historical posts (2014-2022), the gap
   graphs, the prime gap list pages and the 90 MB gap data export.
2. **New measurement notes** written here, all in `_posts/mining/`:

   | file | what it covers |
   |---|---|
   | `2026-12-06-merit-tail-measured.md` | the merit tail from 2.6 M blocks, against Poisson |
   | `2026-12-06-2026-chain-review.md` | 2026 on the chain: shifts, miners, records |
   | `2026-12-06-fleet-best-run.md` | our best miner run, and the HL 4-parameter comparison |

   The site also carries `downloads.md` and `links.md`, plus the Gapcoin
   project map (`project.md`) and proof-of-work guide (`pow.md`). The latter
   two cover source lineage, consensus, independent validation and mining.

Both are built by GitHub Pages; a local preview needs Jekyll installed once.

The site also links to our own live Gapcoin block explorer (the chainz-style
web explorer on the public `gapvps` node, `gapminer_v2/explorer/`): a
highlighted band on the home page, a globe item in the top menu/mobile
sidebar, the footer, a message on `/links/` and a note on `/chain/`. The URL
lives in one place — `explorer_url` in `_config.yml` — and every link uses it;
change it there to move the explorer.

## Licence and attribution

* The theme and the site scaffolding are MIT, © 2014 OpenStart.co - see
  `LICENSE`, which is kept as it was.
* The mirrored articles carry their original `author:` front matter. Nothing in
  them is claimed as our work; the mirror exists so that the historical
  material and data stay available alongside the new notes.
* `_config.yml` records the provenance in `mirror_of:` and `upstream_repo:`.
* `tools/` contains the MIT-licensed independent proof-of-work checker, its
  published test vectors and a retarget simulation; the checker files carry
  SPDX licence headers (MIT, © 2026 benxy031).

## Layout of the upstream theme

| path | what it is |
|---|---|
| `_posts/{blog,gapreport,mining,primegaplist,projectdocs}/` | articles, by category folder |
| `_gapgraphs/`, `_diffgraphs/`, `_hashgraphs/`, `_orderbook/`, `_paramtests/`, `_primegaplist/`, `_mining/` | Jekyll collections, `output: true` |
| `_diffgraphs/`, `_hashgraphs/` | one item per year, an inline `csvdata:` of `date,value`. 2014-2021 are upstream, scraped from a node at midnight; 2021 (full year) and 2022-2026 are rebuilt from the chain table — see **Charts** below |
| `_layouts/`, `_includes/` | Semantic UI based theme |
| `css/`, `script/`, `img/`, `_images/` | assets (Semantic UI itself comes from a CDN) |
| `static-data/` | 92 MB of data exports, including a 90 MB gaps CSV zip |
| `_data/embeds.yml` | embed catalogue used by the theme |

## Charts

`_diffgraphs/gapcoinYYYY.md` (difficulty) and `_hashgraphs/gapcoinYYYY.md`
(network speed in primes per second) are generated, not hand-written. They come
from [Gap_miner_v2](https://github.com/benxy031/Gap_miner_v2):

```sh
python3 scripts/chain_daily_series.py --from-year 2022 --to-year 2026 \
        --upto 2026-12-06 --out ~/Git/benxy031.github.io
python3 scripts/chain_daily_series.py --year 2021 --out ~/Git/benxy031.github.io \
        --filename-suffix=-full --title-suffix=" (full year, from the chain table)"
```

Conventions, so the new items stay comparable with the upstream ones:

* difficulty is the **first block at or after 00:00 UTC** of the day, which is
  the difficulty in force at midnight (matches upstream to 0.011 merit over the
  74 days it can be checked against);
* speed is the **median over the day's blocks**, drawn on a **log** axis because
  it spans four decades;
* a day with no block has no sample, so the chain's real stops stay visible as
  holes rather than being smoothed away.

`_layouts/hashgraph.html` uses `[min, max]` rather than `[1, max]` for the log
axis; the upstream `[1, max]` would spend most of the axis on values the data
does not contain.

## Add an article

One markdown file, no code change:

```
_posts/<collection>/YYYY-MM-DD-slug.md
```

```yaml
---
layout: post
author: Dejan Benko
title: <title>
description: <one sentence>
date: YYYY-MM-DD
category: mining      # this is what puts it on /mining/
tags: technical
---
```

`category` also becomes the first path segment of the URL, because
`permalink: pretty` is in `_config.yml`. The date in the filename must match
`date:`.

## Local preview (verified 2026-12-06)

Only one system package is needed beyond what is already installed here:
`ruby-dev` (the Ruby headers). `build-essential`, `gcc`, `make`, `libssl-dev`
and `ruby 3.3.8` were already present, but `ruby.h` was not.

```sh
sudo apt install -y ruby-dev
export PATH="$HOME/.local/share/gem/ruby/3.3.0/bin:$PATH"
gem install --user-install bundler
cd ~/Git/benxy031.github.io
bundle config set --local path vendor/bundle   # REQUIRED
bundle install
```

```sh
bundle exec jekyll serve --livereload     # http://127.0.0.1:4000/
bundle exec jekyll build                  # one-shot, output in _site/
```

`bundle config set --local path vendor/bundle` is the fix for
`Bundler::PermissionError: ... write to /var/lib/gems/3.3.0/cache`; without it
bundler targets a system path and every gem fails with a misleading message
about whichever gem happened to be last in the queue.

Verified: `jekyll build` produces 517 files / 172 pages in under two seconds, and
`jekyll serve` answered 200 for `/`, `/mining/`, `/posts/`, `/gapgraphs/`,
`/chain/`, `/primegaplist/`, `/about/`, an upstream post
(`/gapcoin/2021/03/08/building-bitcoin-on-windows/`), an upstream mining post
(`/mining/2021/04/19/primorial-offsets/`) and both new posts under
`/mining/2026/12/06/`.

Notes:

* `Gemfile` pins Jekyll 4.4 for the preview. GitHub Pages builds the live site
  with its own Jekyll; everything the upstream theme uses (posts, collections,
  `permalink: pretty`, jekyll-feed, Semantic UI from a CDN) exists in both.
  Building with Jekyll 4 here produced no errors and no missing assets.
* `vendor/`, `_site/` and `node_modules/` are ignored.
* The 90 MB `static-data/gapcoin-gaps-0-1394093-2021-03-16.csv.zip` is under
  GitHub's 100 MB per-file limit, but the repository clone is ~112 MB.

## Publish

```sh
git add -A
git commit -m "<message>"
git push
```

The repository must be named exactly `benxy031.github.io` and be **public** for
GitHub Pages to serve it at <https://benxy031.github.io/>.
