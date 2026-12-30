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
uv run arena run --external         # also visit the external websites
uv run arena run --mode headless --runs 5
```

Raw results are saved in `results/`.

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

### External websites

`web-*` tests load a third-party site and check whether the real page or a block page is served:
Cloudflare (a challenge page and a community forum), DataDome, Akamai, PerimeterX, Kasada, Imperva,
Shape, and the browser-use bot detection page. They run only with `--external` or `-t`, make one visit
per run with a pause in between, and solve no captchas. The results depend on your IP address, and the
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

Donut Browser is not included: starting a browser through its API requires a paid plan.

Lint, format and type check:

```sh
uv run ruff check
uv run ruff format
uv run ty check
```

Changes in `suite/` apply immediately. If you change `arena/` or a connector, run `uv run arena build`.
