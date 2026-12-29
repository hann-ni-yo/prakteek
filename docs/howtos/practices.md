# How to init a practice
Move to the practice directory ie:

```shell
cd practices/cicd/common/license

touch dagger.toml
dagger module install dagger.io/python/ruff
dagger module install dagger.io/python/pytest
dagger module install dagger.io/python/ty
dagger module install github.com/dagger/python-sdk
dagger module client add https://github.com/hann-ni-yo/prakteek@0.1.0 --sdk=python

uv sync
uv add --dev ruff
uv add --dev ty
uv add --dev pytest
uv add --dev pytest-asyncio
```