"""Release helper: version bumps, changelog notes and pre-tag checks.

The version lives in ``VERSION`` (read by the build) and is mirrored in
``fuse.__version__`` (sent in the User-Agent header). ``CHANGELOG.md``
follows Keep a Changelog 1.1.0, and releases are tagged ``v<version>``.

A pre-release, such as ``1.2.3-rc.1``, is a trial run of the next release:
it doesn't get a changelog entry of its own. Its notes are the Unreleased
entries, which stay in place for the release itself to take.

Usage::

    python tools/release.py bump minor        # or major, patch, 1.2.3
    python tools/release.py check [--tag v1.2.3]
    python tools/release.py notes 1.2.3

Standard library only, so it runs before the package is installed.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# https://semver.org/#is-there-a-suggested-regular-expression-regex-to-check-a-semver-string
SEMVER = re.compile(
    r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+(?P<build>[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)
INIT_VERSION = re.compile(r'^__version__ = "([^"]+)"$', re.MULTILINE)
UNRELEASED = re.compile(r"^## \[Unreleased\][^\n]*\n", re.MULTILINE)
UNRELEASED_LINK = re.compile(
    r"^\[unreleased\]: (?P<repo>\S+)/compare/(?P<base>\S+)\.\.\.HEAD$",
    re.MULTILINE | re.IGNORECASE,
)
PARTS = ("major", "minor", "patch")


class ReleaseError(Exception):
    """A release step can't go ahead; the message says why."""


@dataclass(frozen=True)
class Project:
    """The files a release reads and updates."""

    root: Path = ROOT

    @property
    def version_file(self) -> Path:
        return self.root / "VERSION"

    @property
    def init_file(self) -> Path:
        return self.root / "fuse" / "__init__.py"

    @property
    def changelog(self) -> Path:
        return self.root / "CHANGELOG.md"

    def version(self) -> str:
        version = self.version_file.read_text().strip()
        if not SEMVER.match(version):
            raise ReleaseError(f"VERSION is not a SemVer version: {version!r}")
        return version


def next_version(current: str, part: str) -> str:
    """Returns the version after ``current``.

    :param current: The current SemVer version.
    :param part: ``major``, ``minor`` or ``patch``, or an explicit version.
    :raises ReleaseError: If either version is invalid, or an explicit
        version isn't greater than the current one.
    """

    match = SEMVER.match(current)
    if not match:
        raise ReleaseError(f"not a SemVer version: {current!r}")
    major, minor, patch = (int(match[p]) for p in PARTS)

    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    if part == "patch":
        # A pre-release of x.y.z is released as x.y.z itself.
        if match["prerelease"]:
            return f"{major}.{minor}.{patch}"
        return f"{major}.{minor}.{patch + 1}"

    if not SEMVER.match(part):
        raise ReleaseError(
            f"expected major, minor, patch or a SemVer version: {part!r}"
        )
    if _precedence(part) <= _precedence(current):
        raise ReleaseError(f"{part} is not greater than {current}")
    return part


def _precedence(version: str) -> tuple:
    """A sort key following SemVer precedence (build metadata ignored)."""

    match = SEMVER.match(version)
    assert match
    core = tuple(int(match[p]) for p in PARTS)
    if not match["prerelease"]:
        # A release ranks above any of its pre-releases.
        return (*core, 1, ())
    ids = tuple(
        (0, int(i), "") if i.isdigit() else (1, 0, i)
        for i in match["prerelease"].split(".")
    )
    return (*core, 0, ids)


def is_prerelease(version: str) -> bool:
    """Whether ``version`` has a pre-release suffix, such as ``-rc.1``."""

    match = SEMVER.match(version)
    return bool(match and match["prerelease"])


def _body(changelog: str, heading: re.Match[str]) -> str:
    """Returns the text from ``heading`` to the next section or the links."""

    rest = changelog[heading.end() :]
    end = re.search(r"^## \[|^\[[^\]]+\]: ", rest, re.MULTILINE)
    return rest[: end.start() if end else len(rest)].strip()


def unreleased_notes(changelog: str) -> str:
    """Returns the text under ``## [Unreleased]``, without the heading."""

    heading = UNRELEASED.search(changelog)
    if not heading:
        raise ReleaseError("CHANGELOG.md has no '## [Unreleased]' section")
    return _body(changelog, heading)


def release_notes(changelog: str, version: str) -> str:
    """Returns the changelog entry for ``version``, without its heading.

    :raises ReleaseError: If the changelog has no entry for ``version``.
    """

    heading = re.search(
        rf"^## \[{re.escape(version)}\][^\n]*\n", changelog, re.MULTILINE
    )
    if not heading:
        raise ReleaseError(f"CHANGELOG.md has no entry for {version}")
    notes = _body(changelog, heading)
    if not notes:
        raise ReleaseError(f"the CHANGELOG.md entry for {version} is empty")
    return notes


def version_notes(changelog: str, version: str) -> str:
    """Returns the release notes for ``version``.

    A release's notes are its changelog entry. A pre-release has no entry
    of its own, so its notes are the Unreleased entries.

    :raises ReleaseError: If there are no notes for ``version``.
    """

    if not is_prerelease(version):
        return release_notes(changelog, version)
    notes = unreleased_notes(changelog)
    if not notes:
        raise ReleaseError(
            f"nothing under '## [Unreleased]' in CHANGELOG.md for {version}"
        )
    return notes


def release_changelog(changelog: str, version: str, date: str) -> str:
    """Moves the Unreleased entries into a new ``version`` section.

    Adds ``## [version] - date`` under an empty ``## [Unreleased]`` and
    updates the compare links at the bottom of the file.

    :raises ReleaseError: If there is nothing under Unreleased, the version
        already has an entry, or the Unreleased link is missing.
    """

    if not unreleased_notes(changelog):
        raise ReleaseError(
            "nothing under '## [Unreleased]' in CHANGELOG.md to release"
        )
    if re.search(rf"^## \[{re.escape(version)}\]", changelog, re.MULTILINE):
        raise ReleaseError(f"CHANGELOG.md already has an entry for {version}")

    link = UNRELEASED_LINK.search(changelog)
    if not link:
        raise ReleaseError(
            "CHANGELOG.md has no '[unreleased]: <repo>/compare/<base>...HEAD' "
            "link"
        )
    repo, base = link["repo"], link["base"]

    changelog = UNRELEASED.sub(
        f"## [Unreleased]\n\n## [{version}] - {date}\n", changelog, count=1
    )
    return UNRELEASED_LINK.sub(
        f"[unreleased]: {repo}/compare/v{version}...HEAD\n"
        f"[{version}]: {repo}/compare/{base}...v{version}",
        changelog,
        count=1,
    )


def bump(project: Project, part: str, date: str | None = None) -> str:
    """Releases the Unreleased changes as a new version.

    Updates ``VERSION``, ``fuse.__version__`` and ``CHANGELOG.md``; it
    doesn't commit or tag. A pre-release leaves ``CHANGELOG.md`` as it is,
    but still needs Unreleased entries for its notes.

    :return: The new version.
    """

    current = project.version()
    version = next_version(current, part)
    date = date or datetime.now(UTC).date().isoformat()

    changelog = project.changelog.read_text()
    if is_prerelease(version):
        version_notes(changelog, version)
    else:
        changelog = release_changelog(changelog, version, date)
    init = project.init_file.read_text()
    if not INIT_VERSION.search(init):
        raise ReleaseError("fuse/__init__.py has no __version__ line")

    project.changelog.write_text(changelog)
    project.version_file.write_text(f"{version}\n")
    project.init_file.write_text(
        INIT_VERSION.sub(f'__version__ = "{version}"', init, count=1)
    )
    return version


def check(project: Project, tag: str | None = None) -> str:
    """Checks the files agree before tagging (or on a pushed tag).

    :param tag: The release tag, such as ``v1.2.3``, to check against.
    :return: The version.
    :raises ReleaseError: Describing the first problem found.
    """

    version = project.version()

    init = INIT_VERSION.search(project.init_file.read_text())
    if not init or init[1] != version:
        found = init[1] if init else "nothing"
        raise ReleaseError(
            f"fuse.__version__ is {found}, but VERSION is {version}"
        )

    version_notes(project.changelog.read_text(), version)

    if tag is not None and tag != f"v{version}":
        raise ReleaseError(f"tag {tag} doesn't match VERSION v{version}")
    return version


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Bump the version, check it or print release notes."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    bump_cmd = commands.add_parser(
        "bump", help="release the Unreleased changes as a new version"
    )
    bump_cmd.add_argument(
        "part", help="major, minor, patch, or an explicit version"
    )
    bump_cmd.add_argument("--date", help="release date (default: today, UTC)")

    check_cmd = commands.add_parser(
        "check", help="check VERSION, __version__ and CHANGELOG.md agree"
    )
    check_cmd.add_argument("--tag", help="the release tag, e.g. v1.2.3")

    notes_cmd = commands.add_parser(
        "notes", help="print a version's changelog entry"
    )
    notes_cmd.add_argument("version", nargs="?", help="default: VERSION")

    args = parser.parse_args(argv)
    project = Project()

    try:
        if args.command == "bump":
            version = bump(project, args.part, args.date)
            print(f"Bumped to {version}. Review, commit, then tag v{version}.")
        elif args.command == "check":
            version = check(project, args.tag)
            print(f"OK: {version}")
        else:
            version = args.version or project.version()
            print(version_notes(project.changelog.read_text(), version))
    except ReleaseError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
