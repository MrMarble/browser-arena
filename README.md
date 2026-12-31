# browser-arena

Compare browser automation libraries against bot detection tests.
The design is described in [DESIGN.md](DESIGN.md).

Requires Docker and [uv](https://docs.astral.sh/uv/).

```sh
uv run arena build                  # build the images
uv run arena list                   # list connectors and tests
uv run arena serve                  # open the tests in your own browser
uv run arena run                    # headed (on Xvfb) where supported, once per test
uv run arena run --mode all         # headed and headless
uv run arena run --external         # local tests, then websites for the entries that passed them all
uv run arena report                 # ranking from the latest results
uv run arena site                   # static website with the ranking, in docs/
uv run arena run --mode headless --runs 5
```

Raw results are saved in `results/`.

## GitHub Actions

The `arena` workflow runs on demand only (Actions tab, or `gh workflow run arena.yml`), with one job per
connector. It keeps the images in ghcr.io and uses them as build cache, so only what changed is built.
Browsers stay at the version of the cached layer until a run with `rebuild`.

```sh
gh workflow run arena.yml -f connectors="nodriver moli" -f external=false
```

To reuse those images on your machine, after `docker login ghcr.io` with a token that can read packages:

```sh
uv run arena build -c nodriver --registry ghcr.io/mrmarble/browser-arena
```

Keep the packages private: several images contain browsers whose licenses do not allow redistribution.

## Tests

| Test | Flags a browser when |
|---|---|
| navigator-webdriver | `navigator.webdriver` is true |
| headless-ua | the user agent or client hints say headless |
| consistency | window, iframe and worker report different values |
| engine-features | canvas, layout or audio do not work, or a "Chrome" lacks Chrome features |
| http-headers | request headers are missing or contradict JavaScript |
| botd | [BotD](https://github.com/fingerprintjs/BotD) says it is a bot |
| automation-globals | a variable left by an automation tool is visible |
| native-functions | built-in functions or `navigator` properties were rewritten |
| window-screen | window and screen sizes are impossible |
| notification-permission | the two permission APIs contradict each other |
| known-browser | the user agent is not the one of a known browser |

A test must not flag a normal browser: check new ones with `arena serve`.

### Performance and ranking

Every run records the launch time and the peak memory and CPU time of the connector's container (library
and browser together). The `performance` test does the same fixed JavaScript, layout and canvas work
in every browser, three times by default.

`arena report` orders the entries by local tests passed, then by websites passed (only if all entries
visited the same ones), and breaks ties with performance: the `Cost` column is the geometric mean of
memory, CPU time and render time, relative to the best entry (1.0 is the best). Engines that do not render
have no render time and go last in a tie, as do
those that cannot finish the workload (`unsupported`). Compare results from one machine only; they are not portable.

### Website

`arena site [result files]` writes `docs/`: a page with the whole ranking in its HTML, and the same data in `data.json`. Only the ranking, versions
and each test's verdict and reasons are published, not the signals or page text. To publish it with GitHub
Pages, commit `docs/` and choose "Deploy from a branch", folder `/docs`, in the repository settings. To look
at it locally, open `docs/index.html`.

### External websites

`web-*` tests load a third-party site. Some check whether the real page or a block page is served:
Cloudflare (a challenge page and a community forum), DataDome (and Hermès), Akamai, PerimeterX,
Kasada (Wizz Air and Ticketmaster), Imperva, Shape, Amazon, Google and Reddit. The others read the verdict
of a public detection page: browser-use, CleanTalk, Scrapfly, BrowserScan, APIVoid, Pixelscan, Sannysoft,
CreepJS, DeviceAndBrowserInfo and Fingerprint-Scan. Two use the free tools of undetectedlabs.com: the
reCAPTCHA v3 score (below 0.5 counts as a bot; the tool allows 5 checks per hour, so the runner spaces
those visits about 12 minutes apart) and the TLS, HTTP/2 and header fingerprint, which the local
tests cannot see because their server speaks plain HTTP. Only what a page calls a bot counts, not what it calls
suspicious, and checks that depend on the machine (GPU, IP address) are left out. With `--external`, all
local tests run first and only the entries that pass every one of them visit the websites, in random
order. `-t web-...` runs a single website test without that filter. Each run is one visit per website, with
a pause in between, and solves no captchas. The results depend on your IP address, and the
sites' terms may not allow automated visits.

## Connectors

| Connector | Browsers | Modes |
|---|---|---|
| playwright | default, chrome, chromium, firefox | headed, headless |
| patchright | default, chrome, chromium | headed, headless |
| nodriver | chrome, chromium | headed, headless |
| moltskin | default (patched Chromium) | headed, headless |
| obscura | default, stealth | headless |
| lightpanda | default | headless |
| blood | default | headless |
| moli | default | headless |
| fortress | default (patched Chromium) | headed, headless |
| steel | default (Chromium of its image) | headed, headless |
| camoucat (formerly Camoufox) | default (patched Firefox) | headed, headless |
| invisible-playwright | default (patched Firefox) | headed, headless |
| cloakbrowser | default (patched Chromium) | headed, headless |
| clearcote | default (patched Chromium) | headed, headless |
| shardbrowser | default (patched Chromium) | headed, headless |
| playwright-stealth | default, chrome, chromium, firefox | headed, headless |
| selenium | chrome, chromium, firefox | headed, headless |
| seleniumbase (CDP Mode) | chrome, chromium | headed, headless |
| zendriver | chrome, chromium | headed, headless |
| pydoll | chrome, chromium | headed, headless |

Notes on some of them:

- cloakbrowser is pinned to 0.6.5, the last release that runs without a license key. Its browser is older
  than what the project ships today.
- fortress runs without a license key, which limits it to its first-generation engine. The launcher gets
  `--no-first-run`, because the first-run dialog blocks a headed start in the container.
- steel is its server in the official image, pinned by digest, and keeps its default 1920x1080 window, which
  is larger than the virtual display.
- invisible-playwright has a non-commercial license, and its browser sends an anonymous launch counter.
- clearcote, shardbrowser and fortress download closed or separately licensed browser builds when the image is built.
- playwright-stealth drops one header of the library, a randomly generated `accept-encoding` that is often
  invalid and makes Chromium refuse to load pages.
- clearcote looks up the public IP address at launch to set time zone and language (its default).

Not included, because they need an account and mostly a paid plan: Donut Browser, AdsPower, Dolphin Anty,
Kameleo, Multilogin, GoLogin, Octo Browser and Surfsky.

Lint, format and type check:

```sh
uv run ruff check
uv run ruff format
uv run --group connectors ty check
```

Changes in `suite/` apply immediately. If you change `arena/` or a connector, run `uv run arena build`.
