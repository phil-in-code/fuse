"""Tests for the printable endpoint documentation."""

from __future__ import annotations

import ast
import inspect
import re
import textwrap

import pytest

from fuse.endpoints import documentation
from fuse.endpoints.documentation import SECTIONS, Documentation, render

ENDPOINTS = [ep for section in SECTIONS for ep in section.endpoints]
CALL = re.compile(r"braze\.(\w+)\.(\w+)\(")

# Groups whose public methods are endpoints. `export` only holds the shared
# details_request helper, and `documentation` is this module.
GROUPS = [
    "email",
    "export_campaigns",
    "export_canvas",
    "export_custom_events",
    "export_kpis",
    "export_purchases",
    "export_segments",
    "export_sessions",
    "export_users",
    "schedule",
    "send",
    "subscription",
    "template",
    "user",
]


def _public_methods(obj: object) -> set[str]:
    return {
        name
        for klass in type(obj).__mro__
        if klass.__module__.startswith("fuse.endpoints")
        and klass.__name__ != "Export"
        for name, value in vars(klass).items()
        if inspect.isfunction(value) and not name.startswith("_")
    }


def _documented() -> set[tuple[str, str]]:
    calls = set()
    for ep in ENDPOINTS:
        match = CALL.match(ep.call)
        assert match, ep.call
        calls.add((match[1], match[2]))
    return calls


def test_every_public_endpoint_method_is_documented(client):
    documented = _documented()
    missing = {
        (group, name)
        for group in GROUPS
        for name in _public_methods(getattr(client, group))
    } - documented

    assert missing == set()


def test_every_documented_call_exists(client):
    for group, name in _documented():
        assert callable(getattr(getattr(client, group), name)), (group, name)


@pytest.mark.parametrize("ep", ENDPOINTS, ids=lambda ep: ep.call)
def test_route_matches_the_path_the_method_sends_to(client, ep):
    match = CALL.match(ep.call)
    assert match
    method = getattr(getattr(client, match[1]), match[2])
    source = textwrap.dedent(inspect.getsource(method))
    paths = {
        (call.func.attr.removeprefix("api_").upper(), call.args[0].value)
        for call in ast.walk(ast.parse(source))
        if isinstance(call, ast.Call)
        and isinstance(call.func, ast.Attribute)
        and call.func.attr.startswith("api_")
        and call.args
        and isinstance(call.args[0], ast.Constant)
    }
    verb, path = ep.route.split(" ")

    assert (verb, path.removeprefix("/")) in paths


@pytest.mark.parametrize("ep", ENDPOINTS, ids=lambda ep: ep.call)
def test_links_point_at_the_braze_docs(ep):
    assert ep.url.startswith(
        (
            "https://www.braze.com/docs/api/",
            "https://web.archive.org/web/",
        )
    )
    assert "braze.com/docs/api/endpoints/" in ep.url


def test_render_wraps_descriptions_and_lists_each_endpoint():
    text = render(documentation.USER_DATA)
    lines = text.splitlines()

    assert lines[1] == "USER DATA"
    # Descriptions wrap at 79 columns; links can't be wrapped.
    assert all(len(line) <= 79 for line in lines if "https://" not in line)
    assert "braze.user.identify()" in lines
    assert "    POST /users/identify" in lines
    assert text.endswith("-" * 79 + "\n")


@pytest.mark.parametrize(
    ("method", "section"),
    [
        ("email", documentation.EMAIL),
        ("export_campaigns", documentation.EXPORT_CAMPAIGNS),
        ("export_canvas", documentation.EXPORT_CANVAS),
        ("export_custom_events", documentation.EXPORT_CUSTOM_EVENTS),
        ("export_kpis", documentation.EXPORT_KPIS),
        ("export_purchases", documentation.EXPORT_PURCHASES),
        ("export_segments", documentation.EXPORT_SEGMENTS),
        ("export_sessions", documentation.EXPORT_SESSIONS),
        ("export_users", documentation.EXPORT_USERS),
        ("messages_schedule", documentation.MESSAGES_SCHEDULE),
        ("messages_send", documentation.MESSAGES_SEND),
        ("subscription_groups", documentation.SUBSCRIPTION_GROUPS),
        ("templates", documentation.TEMPLATES),
        ("user_data", documentation.USER_DATA),
    ],
)
def test_each_method_prints_its_section(capsys, method, section):
    getattr(Documentation, method)()

    assert capsys.readouterr().out == render(section)


def test_all_prints_every_section(capsys, client):
    client.documentation.all()

    out = capsys.readouterr().out
    assert out == "\n".join(render(section) for section in SECTIONS)
    assert all(section.title in out for section in SECTIONS)
