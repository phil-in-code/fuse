from unittest import mock

import pytest

from fuse import BrazeClient
from fuse.endpoints.handlers.exceptions import (
    MissingFieldError,
    MissingIdentifierError,
    OutOfBoundsError,
    UnsupportedValueError,
)


@pytest.fixture
def client() -> BrazeClient:
    return BrazeClient("key", region="US-01")


def test_templates_list_sends_modified_before(client: BrazeClient) -> None:
    with mock.patch.object(client.template, "api_get") as api_get:
        client.template.list(modified_before="2024-01-01")

    api_get.assert_called_once_with(
        "templates/email/list", {"modified_before": "2024-01-01"}
    )


# The tests below record requests with the `sent` fixture from conftest.py.


@pytest.mark.parametrize(
    "method", ["list", "list_content_blocks"], ids=["email", "content_blocks"]
)
@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({}, {}),
        (
            {
                "modified_after": "2026-01-01T00:00:00Z",
                "modified_before": "2026-02-01T00:00:00Z",
                "limit": 1000,
                "offset": 20,
            },
            {
                "modified_after": "2026-01-01T00:00:00Z",
                "modified_before": "2026-02-01T00:00:00Z",
                "limit": 1000,
                "offset": 20,
            },
        ),
    ],
    ids=["no filters", "every filter"],
)
def test_list_filters(client, sent, method, kwargs, expected) -> None:
    getattr(client.template, method)(**kwargs)

    (req,) = sent
    assert req.method == "GET"
    assert (
        req.endpoint
        == {
            "list": "templates/email/list",
            "list_content_blocks": "content_blocks/list",
        }[method]
    )
    assert req.data == expected


@pytest.mark.parametrize("method", ["list", "list_content_blocks"])
def test_list_limit_is_at_most_1000(client, sent, method) -> None:
    with pytest.raises(OutOfBoundsError, match="1000 or less"):
        getattr(client.template, method)(limit=1001)

    assert sent == []


def test_create_email_template(client, sent) -> None:
    client.template.create(
        "Welcome",
        "Hello {{${first_name}}}",
        "<p>Hi</p>",
        plaintext_body="Hi",
        preheader="Welcome aboard",
        tags=["onboarding"],
        should_inline_css=False,
    )

    (req,) = sent
    assert (req.endpoint, req.method) == ("templates/email/create", "POST")
    assert req.data == {
        "template_name": "Welcome",
        "subject": "Hello {{${first_name}}}",
        "body": "<p>Hi</p>",
        "plaintext_body": "Hi",
        "preheader": "Welcome aboard",
        "tags": ["onboarding"],
        "should_inline_css": False,
    }


def test_create_email_template_sends_only_required_fields(
    client, sent
) -> None:
    client.template.create("Welcome", "Hello", "<p>Hi</p>")

    assert sent[0].data == {
        "template_name": "Welcome",
        "subject": "Hello",
        "body": "<p>Hi</p>",
    }


@pytest.mark.parametrize("missing", ["template_name", "subject", "body"])
def test_create_email_template_requires_fields(client, sent, missing) -> None:
    fields = {"template_name": "T", "subject": "S", "body": "B"} | {
        missing: ""
    }

    with pytest.raises(MissingFieldError, match=missing):
        client.template.create(**fields)

    assert sent == []


@pytest.mark.parametrize(
    ("size", "ok"), [(400 * 1024, True), (400 * 1024 + 1, False)]
)
def test_email_body_is_at_most_400_kb(client, sent, size, ok) -> None:
    body = "x" * size

    if ok:
        client.template.create("T", "S", body)
        client.template.update("t1", body=body)
        assert len(sent) == 2
    else:
        with pytest.raises(OutOfBoundsError, match="400 KB"):
            client.template.create("T", "S", body)
        with pytest.raises(OutOfBoundsError, match="400 KB"):
            client.template.update("t1", body=body)
        assert sent == []


def test_update_email_template_sends_only_given_fields(client, sent) -> None:
    client.template.update("t1", subject="New", tags=[])

    (req,) = sent
    assert (req.endpoint, req.method) == ("templates/email/update", "POST")
    assert req.data == {
        "email_template_id": "t1",
        "subject": "New",
        "tags": [],
    }


def test_update_email_template_every_field(client, sent) -> None:
    client.template.update(
        "t1",
        template_name="N",
        subject="S",
        body="B",
        plaintext_body="P",
        preheader="H",
        tags=["a"],
        should_inline_css=True,
    )

    assert sent[0].data == {
        "email_template_id": "t1",
        "template_name": "N",
        "subject": "S",
        "body": "B",
        "plaintext_body": "P",
        "preheader": "H",
        "tags": ["a"],
        "should_inline_css": True,
    }


def test_update_email_template_needs_a_field(client, sent) -> None:
    with pytest.raises(MissingFieldError, match="at least one field"):
        client.template.update("t1")

    assert sent == []


@pytest.mark.parametrize(
    ("method", "kwargs", "field"),
    [
        ("update", {"subject": "S"}, "email_template_id"),
        ("content_block_information", {}, "content_block_id"),
        ("update_content_block", {"name": "n"}, "content_block_id"),
    ],
)
def test_identifier_is_required(client, sent, method, kwargs, field) -> None:
    with pytest.raises(MissingIdentifierError, match=field):
        getattr(client.template, method)("", **kwargs)

    assert sent == []


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({}, {"content_block_id": "cb1"}),
        (
            {
                "include_inclusion_data": True,
                "include_has_translatable_content": True,
            },
            {
                "content_block_id": "cb1",
                "include_inclusion_data": "true",
                "include_has_translatable_content": "true",
            },
        ),
    ],
)
def test_content_block_information(client, sent, kwargs, expected) -> None:
    client.template.content_block_information("cb1", **kwargs)

    (req,) = sent
    assert (req.endpoint, req.method) == ("content_blocks/info", "GET")
    assert req.data == expected


def test_create_content_block(client, sent) -> None:
    client.template.create_content_block(
        "footer_v2",
        "<p>Unsubscribe</p>",
        description="Footer",
        state="draft",
        tags=["email"],
    )

    (req,) = sent
    assert (req.endpoint, req.method) == ("content_blocks/create", "POST")
    assert req.data == {
        "name": "footer_v2",
        "content": "<p>Unsubscribe</p>",
        "description": "Footer",
        "state": "draft",
        "tags": ["email"],
    }


def test_create_content_block_sends_only_required_fields(client, sent):
    client.template.create_content_block("footer", "x")

    assert sent[0].data == {"name": "footer", "content": "x"}


@pytest.mark.parametrize("missing", ["name", "content"])
def test_create_content_block_requires_fields(client, sent, missing) -> None:
    fields = {"name": "n", "content": "c"} | {missing: ""}

    with pytest.raises(MissingFieldError, match=missing):
        client.template.create_content_block(**fields)

    assert sent == []


def test_update_content_block(client, sent) -> None:
    client.template.update_content_block(
        "cb1",
        name="footer-v3",
        content="<p>New</p>",
        description="",
        state="active",
        tags=["a", "b"],
    )

    (req,) = sent
    assert (req.endpoint, req.method) == ("content_blocks/update", "POST")
    assert req.data == {
        "content_block_id": "cb1",
        "name": "footer-v3",
        "content": "<p>New</p>",
        "description": "",
        "state": "active",
        "tags": ["a", "b"],
    }


def test_update_content_block_sends_only_given_fields(client, sent) -> None:
    client.template.update_content_block("cb1", state="active")

    assert sent[0].data == {"content_block_id": "cb1", "state": "active"}


@pytest.mark.parametrize(
    "method", ["create_content_block", "update_content_block"]
)
@pytest.mark.parametrize(
    ("kwargs", "error", "match"),
    [
        ({"name": "n" * 101}, OutOfBoundsError, "100 characters"),
        ({"name": "has space"}, UnsupportedValueError, "letters, numbers"),
        ({"name": "émoji"}, UnsupportedValueError, "letters, numbers"),
        ({"description": "d" * 251}, OutOfBoundsError, "250 characters"),
        ({"state": "archived"}, UnsupportedValueError, "active, draft"),
    ],
)
def test_content_block_validation(
    client, sent, method, kwargs, error, match
) -> None:
    fields = {"name": "ok", "content": "c"} | kwargs
    args = () if method == "create_content_block" else ("cb1",)

    with pytest.raises(error, match=match):
        getattr(client.template, method)(*args, **fields)

    assert sent == []


@pytest.mark.parametrize(
    ("name", "description"), [("a" * 100, "d" * 250), ("A-z_0-9", "")]
)
def test_content_block_limits_are_inclusive(
    client, sent, name, description
) -> None:
    client.template.create_content_block(name, "c", description=description)

    assert sent[0].data["name"] == name
