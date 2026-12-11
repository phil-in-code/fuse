"""The release script (tools/release.py) and the repository's version
files."""

from __future__ import annotations

from pathlib import Path

import pytest

import fuse
from tools import release
from tools.release import Project, ReleaseError

REPO = "https://github.com/o/r"

CHANGELOG = f"""# Changelog

## [Unreleased]

### Added

- A thing.

## [1.2.0] - 2026-01-01

### Fixed

- Another thing.

[unreleased]: {REPO}/compare/v1.2.0...HEAD
[1.2.0]: {REPO}/compare/v1.1.0...v1.2.0
"""


@pytest.fixture
def project(tmp_path: Path) -> Project:
    (tmp_path / "fuse").mkdir()
    (tmp_path / "fuse" / "__init__.py").write_text(
        '"""Doc."""\n\n__version__ = "1.2.0"\n'
    )
    (tmp_path / "VERSION").write_text("1.2.0\n")
    (tmp_path / "CHANGELOG.md").write_text(CHANGELOG)
    return Project(tmp_path)


@pytest.mark.parametrize(
    ("current", "part", "expected"),
    [
        ("1.2.3", "major", "2.0.0"),
        ("1.2.3", "minor", "1.3.0"),
        ("1.2.3", "patch", "1.2.4"),
        ("0.8.4", "minor", "0.9.0"),
        ("1.3.0-rc.1", "patch", "1.3.0"),
        ("1.2.3", "1.3.0-rc.1", "1.3.0-rc.1"),
        ("1.3.0-rc.1", "1.3.0-rc.2", "1.3.0-rc.2"),
        ("1.3.0-rc.1", "1.3.0", "1.3.0"),
        ("1.3.0-alpha", "1.3.0-alpha.1", "1.3.0-alpha.1"),
        ("1.3.0-rc.9", "1.3.0-rc.10", "1.3.0-rc.10"),
    ],
)
def test_next_version(current: str, part: str, expected: str) -> None:
    assert release.next_version(current, part) == expected


@pytest.mark.parametrize(
    ("current", "part", "match"),
    [
        ("1.2.3", "1.2.3", "not greater"),
        ("1.2.3", "1.2.0", "not greater"),
        ("1.3.0", "1.3.0-rc.1", "not greater"),
        ("1.2.3", "v1.3.0", "SemVer"),
        ("1.2.3", "1.3", "SemVer"),
        ("1.2", "patch", "SemVer"),
    ],
)
def test_next_version_rejects(current: str, part: str, match: str) -> None:
    with pytest.raises(ReleaseError, match=match):
        release.next_version(current, part)


def test_bump_releases_the_unreleased_entries(project: Project) -> None:
    assert release.bump(project, "minor", date="2026-02-03") == "1.3.0"

    assert project.version_file.read_text() == "1.3.0\n"
    assert '__version__ = "1.3.0"' in project.init_file.read_text()
    changelog = project.changelog.read_text()
    assert "## [Unreleased]\n\n## [1.3.0] - 2026-02-03\n" in changelog
    assert release.release_notes(changelog, "1.3.0") == (
        "### Added\n\n- A thing."
    )
    assert release.unreleased_notes(changelog) == ""
    assert changelog.endswith(
        f"[unreleased]: {REPO}/compare/v1.3.0...HEAD\n"
        f"[1.3.0]: {REPO}/compare/v1.2.0...v1.3.0\n"
        f"[1.2.0]: {REPO}/compare/v1.1.0...v1.2.0\n"
    )
    assert release.check(project, tag="v1.3.0") == "1.3.0"


def test_bump_keeps_a_commit_base_for_the_first_tag(project: Project):
    # Before any tag exists, the Unreleased link compares from a commit.
    project.changelog.write_text(
        CHANGELOG.replace("compare/v1.2.0...HEAD", "compare/abc1234...HEAD")
    )

    release.bump(project, "patch", date="2026-02-03")

    assert f"[1.2.1]: {REPO}/compare/abc1234...v1.2.1" in (
        project.changelog.read_text()
    )


def test_bump_refuses_an_empty_unreleased_section(project: Project):
    release.bump(project, "minor", date="2026-02-03")

    with pytest.raises(ReleaseError, match="nothing under"):
        release.bump(project, "minor", date="2026-02-04")

    assert project.version_file.read_text() == "1.3.0\n"


def test_bump_refuses_an_existing_version(project: Project) -> None:
    project.changelog.write_text(
        CHANGELOG.replace(
            "## [1.2.0]", "## [2.0.0] - 2026-01-02\n\n- X.\n\n## [1.2.0]"
        )
    )

    with pytest.raises(ReleaseError, match="already has an entry"):
        release.bump(project, "major")

    # Nothing is written when a step fails.
    assert project.version_file.read_text() == "1.2.0\n"


def test_a_prerelease_leaves_the_unreleased_entries(project: Project):
    assert release.bump(project, "1.3.0-rc.1") == "1.3.0-rc.1"

    assert project.version_file.read_text() == "1.3.0-rc.1\n"
    assert '__version__ = "1.3.0-rc.1"' in project.init_file.read_text()
    changelog = project.changelog.read_text()
    assert changelog == CHANGELOG
    assert release.check(project, tag="v1.3.0-rc.1") == "1.3.0-rc.1"
    assert release.version_notes(changelog, "1.3.0-rc.1") == (
        "### Added\n\n- A thing."
    )

    # The release itself then takes the Unreleased entries.
    assert release.bump(project, "patch", date="2026-02-03") == "1.3.0"
    changelog = project.changelog.read_text()
    assert "## [Unreleased]\n\n## [1.3.0] - 2026-02-03\n" in changelog
    assert f"[1.3.0]: {REPO}/compare/v1.2.0...v1.3.0" in changelog
    assert release.check(project, tag="v1.3.0") == "1.3.0"


def test_a_prerelease_needs_unreleased_entries(project: Project) -> None:
    release.bump(project, "minor", date="2026-02-03")

    with pytest.raises(ReleaseError, match="for 1.4.0-rc.1"):
        release.bump(project, "1.4.0-rc.1")
    assert project.version_file.read_text() == "1.3.0\n"

    project.version_file.write_text("1.4.0-rc.1\n")
    project.init_file.write_text('__version__ = "1.4.0-rc.1"\n')
    with pytest.raises(ReleaseError, match="for 1.4.0-rc.1"):
        release.check(project)


def test_bump_needs_the_unreleased_link(project: Project) -> None:
    project.changelog.write_text(CHANGELOG.split("[unreleased]:")[0])

    with pytest.raises(ReleaseError, match="link"):
        release.bump(project, "minor")


def test_bump_needs_a_version_line(project: Project) -> None:
    project.init_file.write_text('"""No version."""\n')

    with pytest.raises(ReleaseError, match="__version__"):
        release.bump(project, "minor")

    assert project.changelog.read_text() == CHANGELOG


def test_check_rejects_mismatched_versions(project: Project) -> None:
    project.version_file.write_text("1.2.1\n")

    with pytest.raises(ReleaseError, match="__version__ is 1.2.0"):
        release.check(project)


def test_check_rejects_a_missing_changelog_entry(project: Project) -> None:
    project.changelog.write_text(CHANGELOG.replace("## [1.2.0]", "## [1.1.0]"))

    with pytest.raises(ReleaseError, match="no entry for 1.2.0"):
        release.check(project)


def test_check_rejects_an_empty_changelog_entry(project: Project) -> None:
    project.changelog.write_text(
        CHANGELOG.replace("### Fixed\n\n- Another thing.\n", "")
    )

    with pytest.raises(ReleaseError, match="is empty"):
        release.check(project)


def test_check_rejects_the_wrong_tag(project: Project) -> None:
    with pytest.raises(ReleaseError, match="tag v1.2.1"):
        release.check(project, tag="v1.2.1")


def test_check_rejects_an_invalid_version_file(project: Project) -> None:
    project.version_file.write_text("1.2\n")

    with pytest.raises(ReleaseError, match="not a SemVer"):
        release.check(project)


def test_changelog_needs_an_unreleased_section() -> None:
    with pytest.raises(ReleaseError, match="Unreleased"):
        release.unreleased_notes("# Changelog\n")


def test_main_reports_errors(
    project: Project, monkeypatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(release, "Project", lambda: project)

    assert release.main(["check", "--tag", "v9.9.9"]) == 1
    assert "doesn't match" in capsys.readouterr().err

    assert release.main(["notes"]) == 0
    assert capsys.readouterr().out == "### Fixed\n\n- Another thing.\n"

    assert release.main(["bump", "patch", "--date", "2026-02-03"]) == 0
    assert release.main(["check"]) == 0
    assert "OK: 1.2.1" in capsys.readouterr().out


# The repository's own files.


def test_version_file_matches_the_package() -> None:
    assert Project().version() == fuse.__version__


def test_changelog_has_an_unreleased_section_and_link() -> None:
    changelog = Project().changelog.read_text()

    release.unreleased_notes(changelog)
    assert release.UNRELEASED_LINK.search(changelog)
