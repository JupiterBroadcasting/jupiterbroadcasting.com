**Firstly, thank you for being here! We appreciate you ❤️**

---
## Table of Contents

- [Let's Be Efficient!](#lets-be-efficient)
- [Discussions via Matrix](#discussions-via-matrix)
- [Getting started](#getting-started)
- [Pull requests](#pull-requests)
- [Running the tests](#running-the-tests)
- [Frontend JavaScript](#frontend-javascript)
- [FAQ](#faq)
  - [I want to help, what should I work on?](#i-want-to-help-what-should-i-work-on)
  - [How do I assign an issue to myself?](#how-do-i-assign-an-issue-to-myself)
  - [What is the stack used for the site?](#what-is-the-stack-used-for-the-site)
  - [I don't see a package.json file, why don't you use npm/yarn?](#i-dont-see-a-packagejson-file-why-dont-you-use-npmyarn)
  - [How do I style my UI components?](#how-do-i-style-my-ui-components)

---

## Let's Be Efficient!

Our top priority is to hopefully avoid wasting anyone's time/effort (including yours!) on items that may eventually not be used. We want to spend time/effort on things that get implemented! 

Here are three steps to being efficient:

* 1️⃣ Obtain context on the **greater vision 🔭** before beginning work to make sure you contribution will be accepted;
* 2️⃣ Get a consultation on that **grand new idea you may have 🤔** before implementing anything to see if it is something that is wanted;
* 3️⃣ Use the advice we give you to ensure that anything you contribute **works well with all the moving pieces🏗**. 

Often these discussions end up very, very fascinating and land us in elegant solutions we could not have predicted.

## Discussions via Matrix

Our base of operations for group discussions on this project is our Matrix chat room: [Jupiter Web Site on Matrix](https://matrix.to/#/#jupiterweb:jupiterbroadcasting.com)


## Getting started

1. Fork the repo and clone your fork. `develop` is the integration branch (and the GitHub default), so start from it and branch off there, e.g. `git switch -c fix/123-short-description develop`. `main` is what gets deployed to production; don't base work on it.
2. Install [Docker](https://docs.docker.com/get-docker/) and run `make dev`. It builds the dev image (Hugo `0.169.0` plus Pagefind) and serves the site at <http://localhost:1313> (set `HOST_IP=0.0.0.0` to reach it from another machine). The site has 28000+ pages and the build fetches episode transcripts, so the first build takes anywhere from 30s to a few minutes and needs network access; `/search/` works once the search index has been built after that, see [Search in the README](./README.md#search). `make help` lists all targets.
3. Without Docker you need Hugo **extended** `0.169.0` and a matching Dart Sass; `build.sh` shows exactly what the Render deploy previews install. Then run `hugo serve -D`. This serves everything except `/search/`, which needs the Pagefind index that `make dev` builds.
4. Changing the Hugo version? See [Development Environment Setup in the README](./README.md#development-environment-setup) for the places it is pinned.

## Pull requests

* Open an issue (or comment on an existing one) before starting anything non-trivial, see [Let's Be Efficient!](#lets-be-efficient).
* Target `develop`, not `main`.
* Keep PRs focused: one issue or concern per PR. Commit messages should say what changed and why; [gitmoji](https://gitmoji.dev/) is welcome but optional.
* The PR description is pre-filled from [`.github/PULL_REQUEST_TEMPLATE.md`](./.github/PULL_REQUEST_TEMPLATE.md). Fill it in, and use [GitHub's closing keywords](https://docs.github.com/en/issues/tracking-your-work-with-issues/linking-a-pull-request-to-an-issue#linking-a-pull-request-to-an-issue-using-a-keyword) (`Fixes #123`) so the issue closes when the PR merges.
* Add or update an [e2e test](#running-the-tests) for new behavior and bug fixes, and run the suite before opening the PR. The `E2E Tests` GitHub Action runs it on every PR.
* Include a screenshot or recording for visual changes.
* A work-in-progress PR is a great way to get early feedback; mark it as a draft.
* Delete your feature branch after it is merged (there's a button for it on the PR).
* PRs get a deploy preview (see `render.yaml`), posted as a comment on the PR.

## Running the tests

The end-to-end suite lives in [`test/e2e`](./test/e2e) and uses [pytest](https://docs.pytest.org/) with [Playwright](https://playwright.dev/python/). See [`test/Readme.md`](./test/Readme.md) for the background on how the tests work. Settings are in [`pytest.ini`](./pytest.ini): by default every test runs in parallel (`-n auto`) on chromium, firefox and webkit, and failure screenshots are written to `screenshots/`.

**With Docker** (recommended, the browsers come with the image):

1. In one terminal, run `make dev` and wait until the site is being served.
2. In another terminal, run `make tests`. This builds `Dockerfile.tests` and runs `pytest --base-url http://localhost:1313 -m "not periodic"` against the dev server (`--net=host`).

Against `make dev`, `test_terminal_clients_get_ansi_home` fails: it checks an nginx rule from the production `Dockerfile` (terminal clients get a text home page) that `hugo server` doesn't have. Use the CI-style setup below to run it.

**CI-style** (the same thing the GitHub Action does): builds the site into an nginx container and runs the tests in a second container.

```
cd test
docker compose up -d --build
docker compose exec testing pytest --base-url http://jb-com -m "not periodic"
```

**Without Docker**: use Python 3.12, install the pinned dependencies from [`test/Pipfile`](./test/Pipfile) (`cd test && pipenv sync`, then work inside `pipenv shell`), install the browsers with `playwright install` (`playwright install --with-deps` also installs the system libraries the browsers need on Linux), and run `pytest --base-url http://localhost:1313 -m "not periodic"` from the repo root with the site already being served.

With the `docker compose exec` and non-Docker commands you can pass any pytest arguments: a file or test (`test/e2e/test_404.py`), or `-k chromium` to run one browser only (`--browser` adds to the browsers in `pytest.ini` instead of replacing them). `make tests` takes no arguments.

### Layout and adding a test

* One file per page or feature, named `test_*.py`, in `test/e2e/`. Shared fixtures and data (expected nav items, mobile devices, ...) are in [`test/conftest.py`](./test/conftest.py); helpers for episode content are in `test/e2e/episode_data.py`.
* Tests take the `page` fixture and navigate with a **relative** path (`page.goto("/show/")`). Never hard-code a host: the base URL is supplied by `--base-url`, which is `http://localhost:1313` for `make tests` and `http://jb-com` in CI. If you serve the site on another address, pass your own `--base-url`.
* [`test/unit`](./test/unit) checks the built site files instead of a browser: build with `hugo --minify` first (or point `PUBLIC_DIR` at a build); without a build these tests are skipped.
* Assert with Playwright's `expect(...)`. A minimal example is [`test/e2e/test_404.py`](./test/e2e/test_404.py).
* Markers (declared in `pytest.ini` and `conftest.py`): `periodic` (checks of external services, run on a schedule by `.github/workflows/periodic_test.yml`; pytest runs them unless you pass `-m "not periodic"`, as `make tests` and the `E2E Tests` workflow do), `episodes` (per-episode tests, run in CI only when a PR touches episode content or templates), `only_browser("chromium")` / `skip_browser(...)` to restrict which browsers a test runs on.

## Frontend JavaScript

All site JS is in [`themes/jb/assets/js`](./themes/jb/assets/js). There is no npm or bundler; Hugo Pipes concatenates and (in production) minifies it.

| File | What it is | Loaded by |
| --- | --- | --- |
| `swiper-bundle.min.js` | **Vendored** [Swiper](https://swiperjs.com) 8.3.1 (MIT), minified. Don't edit it; replace the whole file to upgrade. | Global bundle |
| `navigation.js` | Navbar burger menu toggle | Global bundle |
| `live-indicator.js` | Highlights the navbar (`is-live`) while the live stream is on air | Global bundle |
| `main.js` | Configures the `.show-slider` Swiper carousel | Global bundle |
| `live.js` | HLS video/audio player on the `/live/` page (uses hls.js from a CDN) | `layouts/live/list.html`, built with `js.Build` |
| `search.js` | Pagefind search UI and result ranking on `/search/` | `layouts/search/list.html`, as an ES module |

The global bundle (`swiper-bundle.min.js`, `navigation.js`, `live-indicator.js`, `main.js`, in that order) is concatenated into `js/global.js` in [`partials/footer.html`](./themes/jb/layouts/partials/footer.html) and included on every page, so keep code in it cheap and safe to run on pages without the element it targets. For anything page-specific, load a separate file from that page's template instead: see [How to Add JS for a Page](./docs/page-specific-js.md).

## FAQ

### I want to help, what should I work on?

**❗ Note:** _Please do a quick search prior to opening an issue - maybe a relevant issue already exists._ 😉

* 🚀 The current focus and priority is on [Milestone 1.0](https://github.com/JupiterBroadcasting/jupiterbroadcasting.com/milestone/1)
* 📝 You can submit an idea or a feature by opening an [issue](https://github.com/JupiterBroadcasting/jupiterbroadcasting.com/issues).
* 💡 When you feel inspired about a particular issue or feature, please propose your implementation idea/strategy for approval via the issue comments, which indicates you are dedicated to solving this issue, thus avoiding duplication of effort.
* 💪 If you have a particular skillset, feel free to focus there.
* 🚩 Some tickets are specifically [labeled](https://github.com/JupiterBroadcasting/jupiterbroadcasting.com/labels) _"low priority"_, but others are so far of fairly equal importance. Any time there is something clearly urgent, the _"urgent"_ tag will be used.


### How do I assign an issue to myself?

* 🔑 The key is to communicate enough to avoid unnecessary duplication of effort, which has already happened, unfortunately.
* 🗨 Comment on an issue to signal your intentions and interest. The important thing is to communicate your intention and progress so we can help you find success. And, as we've seen already, it seems like when there's movement on a ticket we all get inspired. Progress is wonderfully contagious! ✨

### What is the stack used for the site?

* [Hugo](https://gohugo.io/) - static site generator
* [Bulma](https://bulma.io/) - frontend framework for UI components, written in SASS
* [pytest](https://docs.pytest.org/) + [Playwright](https://playwright.dev/python/) - end-to-end tests

### I don't see a package.json file, why don't you use npm/yarn?

* There was a deliberate choice not to integrate npm/yarn.
* It makes it easier to start contributing - all that's required is Docker (or the Hugo extended binary).
* The goal is to keep the site simple and fast - this means having as few dependencies as possible.
* Most third-party libraries are saved directly into the repo (see [Frontend JavaScript](#frontend-javascript)); a few, like hls.js on the live page, are loaded from a CDN.
* All of this is subject to change if there is a good reason for it.

### How do I style my UI components?

* Please try to use [Bulma](https://bulma.io/) as much as possible for all your frontend needs. It has a great documentation and is easy to grasp quickly. You can probably achieve everything you need using the Bulma CSS classes.
* Try and use the color variables defined in [_variables.sass](./themes/jb/assets/css/_variables.sass)
  * Some of the colors have multiple aliases for convenience.
  * All of these colors have been set-up for use with [Bulma modifiers syntax](https://bulma.io/documentation/overview/modifiers/#docsNav), here are some examples:
    ```
    <button class="button is-primary">is-jb-pink</button>
    <button class="button is-jb-pink">is-jb-pink</button>
    <button class="button is-lup-blue">is-lup-blue</button>
    ```
* If you end up not finding what you need there, or need to build something on top of Bulma, your CSS (technically SASS) would go into this [directory](./themes/jb/assets/css). 
  * Please try and follow the existing structure as an example.

---

Other than that - have fun! 🐧

...and don't be shy - [gitmoji.dev](https://gitmoji.dev/) 🌱
