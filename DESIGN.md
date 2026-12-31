# browser-arena: design

Status: reviewed. Under construction.

## 1. Goal

A framework to check which browsers and automation libraries are detected as bots, with:

- A single CLI that runs everything locally.
- A public, reproducible ranking with no product of our own behind it.
- Adding a library = writing a connector. Tests are not touched.

Out of scope: solving captchas, scraping, and improving the stealth of the libraries.

## 2. Architecture

```
CLI (runner, Python)
 ├── test server ── serves the pages and receives the signals
 └── connector (one container per library)
       └── library ── browser ──> test server or external website
```

- The **runner** reads the tests, starts a connector and sends it operations.
- The **connector** translates each operation into its library's API.
- The **server** receives what the page observes; the runner applies the test rule and decides the verdict.

## 3. Connector protocol

JSON, one message per line, over stdin/stdout. `stdout` is for the protocol only; logs go to `stderr`.

```json
{"id": 1, "op": "goto", "args": {"url": "http://localhost:8000/t/cdp-leak?run=abc"}}
{"id": 1, "ok": true}
{"id": 2, "op": "click", "args": {"selector": "#start"}}
{"id": 2, "ok": false, "error": "unsupported"}
```

| Operation | What it does |
|---|---|
| `hello` | Returns protocol version, name, library version, browser version and capabilities |
| `launch` | Opens the requested browser with a clean profile (`headless` or `headed`) |
| `goto` | Navigates to a URL |
| `click` | Clicks a selector |
| `type` | Types text into a selector |
| `wait` | Waits for a selector or a duration |
| `text` | Reads the text of a selector (external websites only) |
| `close` | Closes the browser |

In Python a base class implements the protocol, and the connector only defines methods. In other languages (Rust, etc.) the protocol is implemented directly. Python is used whenever the library has a driver for it.

Each connector has a manifest:

```yaml
# connectors/patchright/connector.yaml
name: patchright
browsers: [default, chrome, chromium]
modes: [headless, headed]
repo: https://github.com/Kaliiiiiiiiii-Vinyzu/patchright-python
```

The library version is pinned in its dependency file.

The browser is one more dimension of the matrix:

| Value | What it is |
|---|---|
| `default` | The one the library itself installs (only if it ships one) |
| `chrome`, `chromium` | Installed in the base image, the same for every connector |
| `firefox` | Whatever the library supports (Playwright uses its own build) |
| `stealth` | A separate stealth build of an engine (Obscura) |

Chrome and Chromium versions are not pinned: each result records the one used.

### Neutrality rules

- The connector uses the API that the library's documentation recommends.
- It adds no patches, flags or tricks of its own.
- The one exception is what Docker itself requires: the Chromium sandbox is off. Playwright and Patchright do that by default; nodriver (`sandbox=False`) and Moltskin (a `--no-sandbox` wrapper) need it set explicitly.
- A variant (for example, with a humanized mouse) is a separate ranking entry, with its own name.

`arena check <connector>` will verify that a connector follows the protocol.

## 4. Tests

```yaml
# suite/cdp-leak/test.yaml (next to page.html and rule.py)
category: protocol
steps:
  - goto: $page
  - click: "#start"
timeout: 15  # seconds
```

- The page runs the checks in JS and **sends the signals to the server**. This way the runner does not need `evaluate`, which can give the browser away.
- The rule that turns signals into a verdict lives next to the page. It returns the reasons for a detection; none means `human`.
- The server adds the headers of the page request to the signals.
- Each execution uses a unique `run` and a fresh browser.

### Verdicts

| Verdict | Meaning |
|---|---|
| `human` | Not detected |
| `detected` | Detected |
| `unsupported` | The connector does not support a required operation |
| `error` | Infrastructure failure, timeout or signals that never arrived |

`error` never counts as `detected`.

### Categories

| Category | Examples |
|---|---|
| `fingerprint` | `navigator.webdriver`, headless user agent, WebGL, fonts |
| `protocol` | CDP or driver leaks |
| `behavior` | mouse and keyboard events |
| `network` | headers, TLS, HTTP/2 |
| `external` | public detection pages and websites with antibot |

### Local and external

- **Local:** deterministic. They can fail CI.
- **External:** unstable and informative only. Here the verdict is read with `text`, at the risk that the reading itself has an influence; this is flagged in the results. Commercial sites are included by decision of the project owner; their terms of use have not been reviewed. Only the entries that pass the local tests visit them; a test with `blocks_web: false` counts in the ranking but does not keep an entry out. Visits are one per run, rate limited, and no captcha is solved. An unrecognised page is an `error`.

## 5. Controls

- **Unpatched Chrome and stock Playwright** are included as one more connector. They separate what the environment gives away from what the library gives away.
- **Manual mode** (`arena serve`): you open the tests in your everyday browser. If a test flags you as a bot, the test is wrong.

## 6. Environment

- A common base image (Xvfb, fonts, fixed locale and time zone) and one image per connector.
- Connectors share the network of the server container, so pages are served from `localhost`, which counts as a secure context.
- Containers receive no secrets. Connectors mount no host folders; the server mounts `suite/` read-only.
- Known limitation: a malicious connector could send fake signals to the server. Third-party connectors are reviewed before being accepted.
- Known limitation: software GPU and datacenter IP affect the results. Each result records the environment it was obtained in.
- TLS and HTTP/2 need HTTPS with a valid certificate; left for phase 3.

## 7. CLI

```
arena build                         # build the images
arena list                          # connectors and tests
arena run                           # everything, headed
arena run --mode all                # headed and headless
arena run -c patchright -t cdp-leak --mode headless
arena check patchright              # validate the connector
arena serve                         # manual mode
arena report                        # generate the ranking
arena site                          # static website (GitHub Pages, from docs/)
```

## 8. Scoring and ranking

- Each test runs once by default (`--runs N`); the default will be raised later.
- By default only headed runs, on Xvfb; headless-only engines run headless. `--mode` selects otherwise, and the main ranking is the headed one. How headless-only engines appear in it is still open.
- Score per category, browser and mode: `human / (human + detected)`.
- **Coverage** (tests with a verdict over the total) is shown next to the score, so that skipping tests does not raise it.
- No global score in the first version.
- Local tests give a score from 0 to 100, each test weighing 1 to 3 (`weight` in its `test.yaml`) by how surely it gives a bot away. Ties in that score are broken by websites passed, then by performance: memory, CPU time and render time in the `performance` test, as a geometric mean relative to the best entry. Memory is the peak of process and shared memory of the whole connector container.
- Raw results (JSON) are published with versions and environment. The ranking is published in the project README; later, a basic static website can show the details.

## 9. Where it runs

- **Local:** the same CLI.
- **GitHub CI:** local tests, to check that the connectors work.
- **VPS with cron:** full run and ranking update, using the VPS's own IP with no proxy. The IP affects all connectors equally.

## 10. Phases

1. Base image, CLI, protocol, Playwright connector and one local test.
2. nodriver, Patchright, Camoucat, more local tests, `arena check`, `arena serve` and CI.
3. External tests, `network` with HTTPS, ranking and cron on the VPS.

## 11. Open decisions

- Project license (nodriver is AGPL-3.0: check what that implies for its connector).
