# browser-arena

Which browser automation libraries and browsers get detected as bots? This arena runs the same tests on
each of them, every one as its own documentation says to use it, and publishes a ranking.

**[See the ranking](https://mrmarble.dev/browser-arena/)** · [raw data](https://mrmarble.dev/browser-arena/data.json)

- **20 connectors**, in the browsers and modes each one supports.
- **Local tests**: 14 bot detection checks served by the arena itself, so results do not depend on the network.
- **Websites**: 25 third-party pages, visited only by the entries that pass the local tests (all but `user-activation`, a weak hint).
- **Performance**: launch time, memory, CPU and render time, used to break ties.

Read the numbers with care: websites are visited once per run and their answer depends on the IP address and
can change between runs, not every entry has website results yet, and the performance figures come from
different machines.

## Connectors

Each name links to the project's repository.

| Connector | Browsers | Modes |
|---|---|---|
| [playwright](https://github.com/microsoft/playwright-python) | default, chrome, chromium, firefox | headed, headless |
| [patchright](https://github.com/Kaliiiiiiiiii-Vinyzu/patchright-python) | default, chrome, chromium | headed, headless |
| [nodriver](https://github.com/UltrafunkAmsterdam/nodriver) | chrome, chromium | headed, headless |
| [moltskin](https://github.com/yushui2022/Moltskin-Browser) | default (patched Chromium) | headed, headless |
| [obscura](https://github.com/h4ckf0r0day/obscura) | default, stealth | headless |
| [lightpanda](https://github.com/lightpanda-io/browser) | default | headless |
| [blood](https://github.com/context-dot-dev/blood-browser) | default | headless |
| [moli](https://github.com/lexmount/moli) | default | headless |
| [fortress](https://github.com/tiliondev/fortress) | default (patched Chromium) | headed, headless |
| [steel](https://github.com/steel-dev/steel-browser) | default (Chromium of its image) | headed, headless |
| [camoucat](https://github.com/daijro/camoucat) (formerly Camoufox) | default (patched Firefox) | headed, headless |
| [invisible-playwright](https://github.com/oss-invisible/playwright) | default (patched Firefox) | headed, headless |
| [cloakbrowser](https://github.com/CloakHQ/CloakBrowser) | default (patched Chromium) | headed, headless |
| [clearcote](https://github.com/clearcotelabs/clearcote-browser) | default (patched Chromium) | headed, headless |
| [shardbrowser](https://github.com/ProxyShard/ShardBrowser) | default (patched Chromium) | headed, headless |
| [playwright-stealth](https://github.com/Mattwmaster58/playwright_stealth) | default, chrome, chromium, firefox | headed, headless |
| [selenium](https://github.com/SeleniumHQ/selenium) | chrome, chromium, firefox | headed, headless |
| [seleniumbase](https://github.com/seleniumbase/SeleniumBase) (CDP Mode) | chrome, chromium | headed, headless |
| [zendriver](https://github.com/cdpdriver/zendriver) | chrome, chromium | headed, headless |
| [pydoll](https://github.com/autoscrape-labs/pydoll) | chrome, chromium | headed, headless |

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

## Tests

| Test | Weight | Flags a browser when |
|---|--:|---|
| navigator-webdriver | 3 | `navigator.webdriver` is true |
| headless-ua | 3 | the user agent or client hints say headless |
| consistency | 2 | window, iframe and worker report different values |
| engine-features | 2 | canvas, layout or audio do not work, or a "Chrome" lacks Chrome features |
| http-headers | 2 | request headers are missing or contradict JavaScript |
| botd | 3 | [BotD](https://github.com/fingerprintjs/BotD) says it is a bot |
| automation-globals | 3 | a variable left by an automation tool is visible |
| native-functions | 2 | built-in functions or `navigator` properties were rewritten |
| window-screen | 1 | window and screen sizes are impossible |
| notification-permission | 1 | the two permission APIs contradict each other |
| known-browser | 2 | the user agent is not the one of a known browser |
| cdp-debugger | 2 | a DevTools client that enabled the `Runtime` domain is listening |
| launch-switches | 1 | popup blocking or the limit on history changes is turned off |
| user-activation | 1 | the page counts as used although nobody clicked or typed (does not block the websites) |

The local score (0 to 100) is the weight of the tests passed over the weight of all of them: 3 for what
gives a bot away on its own, 2 for a serious inconsistency or trace, 1 for a weak hint that a person could also
set off. The weights are our judgement, not a measurement.

A test must not flag a normal browser: check new ones with `arena serve`.

### Performance and ranking

Every run records the launch time and the peak memory and CPU time of the connector's container (library
and browser together). The `performance` test does the same fixed JavaScript, layout and canvas work
in every browser, three times by default.

`arena report` shows that score and the count of tests passed. It orders the entries by their local score, then by the share of websites passed (entries
without website results go after those with them), and breaks ties with performance: the `Cost` column is the geometric mean of
memory, CPU time and render time, relative to the best entry (1.0 is the best). Engines that do not render
have no render time and go last in a tie, as do
those that cannot finish the workload (`unsupported`). Compare results from one machine only; they are not portable.

### External websites

`web-*` tests load a third-party site. Some check whether the real page or a block page is served:
Cloudflare (a challenge page and a community forum), DataDome (and Hermès), Akamai, PerimeterX,
Kasada (Wizz Air and Ticketmaster), Imperva, Shape, Amazon, Google and Reddit. The others read the verdict
of a public detection page: browser-use, CleanTalk, Scrapfly, BrowserScan, Pixelscan, Sannysoft,
CreepJS, DeviceAndBrowserInfo and Fingerprint-Scan. Two use the free tools of undetectedlabs.com: the
reCAPTCHA v3 score (below 0.5 counts as a bot; the tool allows 5 checks per hour, so the runner spaces
those visits about 12 minutes apart) and the TLS, HTTP/2 and header fingerprint, which the local
tests cannot see because their server speaks plain HTTP. Only what a page calls a bot counts, not what it calls
suspicious, and checks that depend on the machine (GPU, IP address) are left out. With `--external`, all
local tests run first and only the entries that pass them visit the websites (`blocks_web: false` in a
`test.yaml` exempts a test, which still counts in the ranking), in random
order. `-t web-...` runs a single website test without that filter. Each run is one visit per website, with
a pause in between, and solves no captchas. The results depend on your IP address, and the
sites' terms may not allow automated visits.

## Running it

Requires Docker and [uv](https://docs.astral.sh/uv/).

```sh
uv run arena build                  # build the images
uv run arena list                   # list connectors and tests
uv run arena serve                  # open the tests in your own browser
uv run arena run                    # headed (on Xvfb) where supported, once per test
uv run arena run --mode all         # headed and headless
uv run arena run --external         # local tests, then websites for the entries that passed them
uv run arena report                 # ranking from the latest results
uv run arena site                   # static website with the ranking, in docs/
uv run arena run --mode headless --runs 5
```

Raw results are saved in `results/`.

### Website

`arena site [result files]` writes `docs/`: a page with the whole ranking in its HTML, and the same data in `data.json`. Only the ranking, versions
and each test's verdict and reasons are published, not the signals or page text. To publish it with GitHub
Pages, commit `docs/` and choose "Deploy from a branch", folder `/docs`, in the repository settings. To look
at it locally, open `docs/index.html`.

## GitHub Actions

The `arena` workflow runs on demand only (Actions tab, or `gh workflow run arena.yml`), with one job per
connector that builds its own images, so browsers are up to date. No image is pushed anywhere: several
contain browsers whose licenses do not allow redistribution.

The run updates the website with what it measured and keeps everything else, so running a few connectors is
enough to refresh them. Turn `publish` off to leave the website alone. `arena site` does the same locally;
delete `docs/data.json` first to start over.

```sh
gh workflow run arena.yml -f connectors="nodriver moli" -f external=false
```

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md). Contributions are welcome, AI-assisted ones too.

Lint, format and type check:

```sh
uv run ruff check
uv run ruff format
uv run --group connectors ty check
```

Changes in `suite/` apply immediately. If you change `arena/` or a connector, run `uv run arena build`.

## License

[MIT](LICENSE). It covers the code of this repository. The libraries and browsers the connectors install keep
their own licenses, some of them copyleft, non-commercial or closed, and `suite/botd/` includes BotD under its
MIT license.
