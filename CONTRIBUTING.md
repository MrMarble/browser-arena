# Contributing

Anyone can contribute: a new library or browser, a new test, a fix or a better explanation. Open a pull
request; for a large change, an issue first saves work.

## AI is welcome

Use whatever tools you like, including AI agents. The pull request is still yours: read what you submit, run
it, and say what you checked and what you did not. A connector or test that was never run is not ready.

## Ground rules

- **Neutrality.** Every library is used as its own documentation says: no patches or flags of our own to make
  it pass. A change needed only to run inside the container is fine; comment it in the connector and list it
  in the README notes.
- **Free to run.** No accounts, license keys or paid plans.
- **English** for code, comments, documentation and commit messages.
- **Do not edit `docs/data.json` or `docs/index.html` by hand.** The `arena` workflow generates them.

## Setup

You need Docker and [uv](https://docs.astral.sh/uv/).

```sh
uv run arena build -c playwright     # base, server and one connector
uv run arena run -c playwright
```

## Add a connector

A folder in `connectors/<name>/`:

| File | Content |
|---|---|
| `connector.yaml` | `name`, `browsers`, `modes` and `repo` (the project's official repository) |
| `requirements.txt` | the library, pinned |
| `Dockerfile` | `FROM arena-base`, the library and its browser; downloads pinned and checked by hash |
| `connector.py` | a subclass of `Connector`, or of `PlaywrightPageConnector` for a Playwright-like API |

[`connectors/playwright/`](connectors/playwright/) is the simplest example. A connector does not have to be
written in Python: it only has to speak the [JSON protocol](DESIGN.md#3-connector-protocol) on stdin and stdout.

Then add its row to the README table. If the library is not in the `connectors` dependency group, add the
folder to the `ty` overrides in `pyproject.toml`.

## Add a test

A folder in `suite/<name>/` with `test.yaml` (category, `weight` from 1 to 3 as the README explains, and steps), `page.html` (collects signals and posts
them) and `rule.py` (`check(signals)` returns the reasons to flag a browser, empty if none).
[`suite/navigator-webdriver/`](suite/navigator-webdriver/) is a short example.

- A normal browser must pass: check with `uv run arena serve` in your own.
- Website tests (`web-*`) have a `url` instead of a page. One visit per run, no captcha solving, and only
  what the site calls a bot counts. The site's terms may not allow automated visits.

## Before opening the pull request

```sh
uv run ruff check
uv run ruff format
uv run --group connectors ty check
uv run arena run -c <connector>      # or -t <test>
```

The first three also run on every pull request.

## License

Contributions are under the [MIT license](LICENSE) of the repository.
