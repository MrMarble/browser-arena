# browser-arena

Compare browser automation libraries against bot detection tests.
The design is described in [DESIGN.md](DESIGN.md).

Requires Docker and [uv](https://docs.astral.sh/uv/).

```sh
uv run arena build                  # build the images
uv run arena list                   # list connectors and tests
uv run arena run                    # headed (on Xvfb) where supported, once per test
uv run arena run --mode all         # headed and headless
uv run arena run --mode headless --runs 5
```

Raw results are saved in `results/`.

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
