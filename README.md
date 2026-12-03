# Installation
This app is a simple cli that lists best software engineering practices

## Prerequisites
1. Make sure you have installed:
- [uv](https://github.com/astral-sh/uv)  
- [dagger-cli](https://docs.dagger.io/getting-started/install/) 

2. Run this script:
```shell
uv venv

# Install whatever python version is declared in pyproject.toml
uv python install

# Install the dependencies
uv sync --locked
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

## Example dagger runs
```shell
dagger generate -y
dagger call prakteek read-rule --directory=practices/cicd/common/license
```