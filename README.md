# Installation
This app is a simple cli that lists best software engineering practices

## Prerequisites
1. Make sure you have [uv](https://github.com/astral-sh/uv) installed.
2. Run this script:
```shell
uv venv

# Install whatever python version is declared in pyproject.toml
uv python install

# Install the dependencies
uv sync --all-extras --dev
```

## Testing

```shell
uv run python -m pytest
```

## Linting

```shell
uv run ruff format . && uv run ruff check .
```

## Typecheck
```shell
uvx ty check
```