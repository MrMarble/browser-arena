# browser-arena

Compare browser automation libraries against bot detection tests.
The design is described in [DESIGN.md](DESIGN.md).

Requires Docker and [uv](https://docs.astral.sh/uv/).

```sh
uv run arena build                  # build the images
uv run arena list                   # list connectors and tests
uv run arena run                    # headed only (on Xvfb), once per test
uv run arena run --mode all         # headed and headless
uv run arena run --mode headless --runs 5
```

Raw results are saved in `results/`.

Lint, format and type check:

```sh
uv run ruff check
uv run ruff format
uv run ty check
```

Changes in `suite/` apply immediately. If you change `arena/` or a connector, run `uv run arena build`.
