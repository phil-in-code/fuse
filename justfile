set quiet

VENV_NAME := ".venv"
VENV_BIN := if os() == "windows" { VENV_NAME / "Scripts" } else { VENV_NAME / "bin" }

export PATH := `pwd` / VENV_BIN + ":" + env('PATH')

# Code that CI lints and formats (pyright's paths are in pyproject.toml).
SRC := "fuse tests tools examples docs"

_default:
    just --list --unsorted

# ⭐ run format, lint, type checks, and tests with the coverage minimum, as CI does
prepare: format lint typecheck coverage

# ⭐ run all unit tests
[positional-arguments]
test *args: install-test-deps
    pytest "$@"

# ⭐ run the tests and report branch coverage
coverage: install-test-deps
    coverage run -m pytest -q
    coverage report

# write an HTML coverage report to htmlcov/
coverage-html: coverage
    coverage html
    echo "open htmlcov/index.html"

# ⭐ build the HTML documentation into docs/_build/html (warnings fail the build)
docs: install-docs-deps
    sphinx-build -W --keep-going -b html docs docs/_build/html
    echo "open docs/_build/html/index.html"

# run a single test by name
test-one test_name: install-test-deps
    pytest -k "{{ test_name }}"

# run the tests on every supported python version (see tox.toml)
test-all: install-dev-deps
    tox

# ⭐ check for potential mistakes
lint: install-dev-deps
    ruff check {{ SRC }}

# fix lint findings that ruff can fix automatically
lint-fix: install-dev-deps
    ruff check --fix {{ SRC }}

# ⭐ check types with pyright (settings in pyproject.toml)
typecheck: install-dev-deps install-test-deps
    # suppress version update warnings
    PYRIGHT_PYTHON_IGNORE_WARNINGS=1 pyright

# ⭐ format all code
format: install-dev-deps
    ruff format {{ SRC }} > /dev/null

# verify formatting, but don't modify files
format-check: install-dev-deps
    ruff format {{ SRC }} --check > /dev/null

# remove venv & build artifacts
clean:
    rm -rf {{ VENV_NAME }} venv .tox build dist *.egg-info .pytest_cache .ruff_cache .coverage htmlcov docs/_build

# blow away and reinstall virtual env
reset: clean && venv

# build the package for upload
build: install-build-deps
    rm -rf dist
    python -m build
    python -m twine check dist/*

# install the tools for local development & static checks
install-dev-deps: (install "-r" "requirements-dev.txt")

# install everything for unit tests (matches CI)
install-test-deps: (install "pytest==8.*" "coverage==7.*" "orjson==3.10.*")

# install Sphinx and the documentation theme (pip 25.1+ reads --group)
install-docs-deps: (install "pip>=25.1") (install "--group" "docs")

# install dependencies to build the package
# twine 6.1+ reads the Metadata 2.4 License-Expression field
install-build-deps: (install "build" "twine>=6.1")

_install-all: install-dev-deps install-test-deps install-build-deps

# installs packages into the local venv; mostly used by other recipes
[positional-arguments]
install +packages: venv
    # always log deps in CI, but don't do it locally
    python -I -m pip install "$@" --disable-pip-version-check {{ if env("CI", "") == "true" {""} else if is_dependency() == "true" {"--quiet"} else {""} }}

# create a virtualenv if it doesn't exist; always installs the local package
[private]
venv:
    [ -d {{ VENV_NAME }} ] || ( \
        python3 -m venv {{ VENV_NAME }} && \
        {{ VENV_BIN }}/python -I -m pip install -e . --quiet --disable-pip-version-check \
    )

[private]
profile-imports name:
    python -X importtime -c "import fuse" 2> {{ name }}.txt
    tuna {{ name }}.txt

# ⭐ release the Unreleased changelog entries: major, minor, patch or X.Y.Z
bump part:
    python3 tools/release.py bump {{ part }}

# check VERSION, fuse.__version__ and CHANGELOG.md agree
release-check:
    python3 tools/release.py check

# print the changelog entry for a version (default: VERSION)
release-notes version="":
    python3 tools/release.py notes {{ version }}

# tag the current main commit as v<VERSION>; push the tag to publish the release
tag: release-check
    #!/usr/bin/env bash
    set -euo pipefail
    version="v$(cat VERSION)"
    [ "$(git branch --show-current)" = main ] || { echo "tag from main" >&2; exit 1; }
    [ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "commit your changes first" >&2; exit 1; }
    git fetch --quiet origin main
    [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] || { echo "main isn't in step with origin/main" >&2; exit 1; }
    git tag -a "$version" -m "$version"
    echo "Tagged $version. Publish it with: git push origin $version"

# ⭐ print the SDK version and the lowest runtime it supports
print-version-info:
    #!/usr/bin/env bash
    set -euo pipefail
    echo "sdk-version: $(cat VERSION)"
    echo "minimum-runtime-version: $(sed -nE 's/^requires-python = ">=([^"]+)"/\1/p' pyproject.toml)"
