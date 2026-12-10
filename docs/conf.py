"""Sphinx configuration for the Fuse documentation.

Build with ``just docs`` (or ``sphinx-build -W docs docs/_build/html``).
See https://www.sphinx-doc.org/en/master/usage/configuration.html
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Import the package from this checkout, so the docs match the source.
sys.path.insert(0, str(ROOT))

# -- Project ---------------------------------------------------------------

project = "Fuse"
author = "Phil Davies"
copyright = "2025, Phil Davies"
release = (ROOT / "VERSION").read_text().strip()
version = release

# -- General ---------------------------------------------------------------

extensions = [
    "myst_parser",  # Markdown pages, including CHANGELOG.md
    "sphinx.ext.autodoc",  # API reference from docstrings
    "sphinx.ext.intersphinx",  # links to Python and requests docs
    "sphinx.ext.viewcode",  # "[source]" links
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build", "public"]

# The docstrings use reStructuredText fields (:param:, :return:, ...).
autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
    "member-order": "bysource",
}
autodoc_typehints = "description"
autodoc_class_signature = "separated"
autoclass_content = "class"

# Fail the build (with -W) on any cross-reference that doesn't resolve,
# such as a docstring type that names no documented class.
nitpicky = True
nitpick_ignore = [
    # requests documents Response but not its CaseInsensitiveDict.
    ("py:class", "requests.structures.CaseInsensitiveDict"),
]

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "requests": ("https://requests.readthedocs.io/en/latest/", None),
}

myst_enable_extensions = ["colon_fence", "deflist", "substitution"]
myst_substitutions = {"release": release}
# Give Markdown headings anchors, so links such as CHANGELOG.md#unreleased work.
myst_heading_anchors = 3


# -- HTML ------------------------------------------------------------------

html_theme = "furo"
html_title = f"Fuse {release}"
# docs/public/ is served as _static/, e.g. _static/assets/fuse-banner.svg.
html_static_path = ["public"]
html_theme_options = {
    "source_repository": "https://github.com/phil-in-code/fuse/",
    "source_branch": "main",
    "source_directory": "docs/",
}
