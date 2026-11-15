# JupiterBroadcasting.com, et al. Websites

![E2E Status](https://github.com/JupiterBroadcasting/jupiterbroadcasting.com/actions/workflows/e2e.yml/badge.svg) ![Periodic Test Status](https://github.com/JupiterBroadcasting/jupiterbroadcasting.com/actions/workflows/periodic_test.yml/badge.svg) ![Deploy Status](https://github.com/JupiterBroadcasting/jupiterbroadcasting.com/actions/workflows/deploy-prod.yml/badge.svg) <!-- [Scraping Status](https://github.com/JupiterBroadcasting/jupiterbroadcasting.com/actions/workflows/scrape.yml/badge.svg) --> 

## Repo here includes issue tracking for:
  * [JupiterBroadcasting.com](https://jupiterbroadcasting.com)
  * [LINUX Unplugged](https://linuxunplugged.com/)
  * [Self-Hosted](https://selfhosted.show/)
  * [Coder Radio](https://coder.show/)
  * [Linux Action News](https://linuxactionnews.com/)
  * [Jupiter Extras](https://extras.show/)
  * [Office Hours](https://www.officehours.hair/)

## Contributing
Firstly - thank you for being here! We appreciate you.

Please read our [Contributor Guidelines](https://github.com/JupiterBroadcasting/jupiterbroadcasting.com/blob/main/CONTRIBUTING.md) on how to contribute wisely for all to benefit.

### Discussions via Matrix

Our base of operations for group discussions: [Jupiter Web Site on Matrix](https://matrix.to/#/#jupiterweb:jupiterbroadcasting.com)

---

Built with Hugo and deployed with Github Actions

Demo: https://jupiterbroadcasting.com - currently the production site!

### Development Environment Setup

The site is deployed to production as a container and therefore we recommend development is done using docker. A convenient command in the makefile is provided to help you get started. If you're new to docker [start here](https://docs.docker.com/get-docker/).

To build and run the site run

    make dev

This will build the site (all 28000+ pages) and takes anywhere from 30s - 5 minutes depending on your hardware. This is expected due to the size of the site.

#### Search

Search is [Pagefind](https://pagefind.app), run against the built site (`pagefind_extended --site`) in both the production `Dockerfile` and `make dev`. In `make dev` the first start also builds the index, so `/search/` works after about 2 to 5 minutes, and edits to `content`, `data` or `themes` re-index automatically (a few minutes after each change).

Picks (`data/picks/*.yaml`) and sponsors have no pages of their own to index, so `content/search-index/_content.gotmpl` (a content adapter) renders one index-only page per `data/picks/*.yaml`, and sponsors use their `/sponsors/<name>/` page. The pick pages are removed from the production image after indexing; a new pick is indexed with no extra file.

#### Transcripts

Episode pages render a collapsed transcript when the episode's front matter has a `transcripts` list, which comes from the RSS `podcast:transcript` tags. The files are fetched at build time with `resources.GetRemote`; VTT is preferred over SRT, and HTML or plain-text transcripts are not parsed. The block links every transcript file the episode lists (VTT, SRT, HTML, text). A failed or empty fetch is a build warning, and the page shows those links instead of the text. Transcript text is indexed by Pagefind at a low weight, so title matches still rank first.

Builds need network access, since every build fetches the transcript files (about 170). `make dev` runs with `docker run --rm`, so each start loses Hugo's remote cache and re-fetches them all; hot reloads reuse the in-memory copy. A host that accepts the connection but never answers delays the build by about 110 seconds per affected file (Hugo's `timeout` setting has no effect on this), but the build still finishes with a warning.

#### Deployment

Deployment is done with Github Actions, see workflow file in `.github/workflows/deploy-prod.yml`
At the moment it is only triggered when something in the `main` branch is changing, but it can also be set up to run at certain times.
This would also enable scheduled publishing, since Hugo per default only builds pages which have set `date` in frontmatter to <= `now`.

When upgrading the hugo version these are the locations whicht it needs to be updated at:

* `Dockerfile`
* `Dockerfile.dev`
* `build.sh` (`HUGO_VERSION`, and `DART_SASS_VERSION` to match the Sass bundled in the Hugo image); this is what the Render deploy previews run via `render.yaml`

Currently we're at hugo version `0.169.0`

### Credits

- Parts of the functionality are from the Castanet Theme: https://github.com/mattstratton/castanet
Mainly the RSS feed generation and managing of hosts / guests.

- [ironicbadger](https://github.com/ironicbadger) and [JB Show Notes](https://github.com/selfhostedshow/show-notes) project which was used as the base for the [show-scraper](https://github.com/JupiterBroadcasting/show-scraper)

## Content Migration and Scraper

We moved the scraper to it's own repository here: https://github.com/JupiterBroadcasting/show-scraper
Much love to https://github.com/kbondarev aka Kiro in Matrix <3!
