# Contributing

Setup, tests, and boundaries are in [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md).

Python support follows `requires-python` in `pyproject.toml` (**3.10 or newer**). Continuous integration runs the test suite and the synthetic perception eval on 3.10, 3.11, 3.12 and 3.13 (the list lives in `facts.yml`). Install development tools with `python -m pip install -r requirements-dev.txt` (the `dev` extra: pytest and httpx). `requirements.txt` is the runtime install and does not include those tools.

The software package version and the enclosure label are different numbers. See the version labels table in the [repository map](README.md#8-repository-map).

Read [SECURITY.md](SECURITY.md) before reporting a vulnerability, and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before taking part in issues or pull requests.
