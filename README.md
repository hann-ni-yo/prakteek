![Made in the EU](docs/assets/made-in-the-eu.svg)

## About
Declare, use and reuse development practices in a portable and vendor independent format. Free now and forever.

## Installation

### Prerequisites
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

### Testing

```shell
uv run python -m pytest

# dagger equivalent
dagger check --pytest
```

### Linting and formatting

#### Check without modifying

```shell
uv run ruff check . && uv run ruff format --check --diff .

# dagger equivalent
dagger check --ruff
```

#### Fix lint/format
 
```shell
uv run ruff check --fix . && uv run ruff format . 

# dagger equivalent
dagger call ruff projects fix -y && dagger generate --ruff -y
```

### Typecheck

```shell
uv run ty check

# dagger equivalent
dagger check --ty
```

### Example dagger runs
```shell
dagger generate -y
dagger call prakteek read-rule --directory=practices/cicd/common/license
```