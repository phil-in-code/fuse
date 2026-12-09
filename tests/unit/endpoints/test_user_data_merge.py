from fuse import BrazeClient


def test_merge_email_defaults_prioritization(client: BrazeClient, sent):
    client.user.merge_email("a@example.com")

    (req,) = sent
    assert (req.endpoint, req.method) == ("users/merge", "POST")
    assert req.data == {
        "merge_updates": [
            {
                "identifier_to_merge": {
                    "email": "a@example.com",
                    "prioritization": [
                        "unidentified",
                        "most_recently_updated",
                    ],
                },
                "identifier_to_keep": {
                    "email": "a@example.com",
                    "prioritization": ["identified", "most_recently_updated"],
                },
            }
        ]
    }


def test_merge_email_with_prioritization(client: BrazeClient, sent) -> None:
    client.user.merge_email(
        "a@example.com",
        merge_prioritization=["least_recently_updated"],
        keep_prioritization=["most_recently_updated"],
    )

    (update,) = sent[0].data["merge_updates"]
    assert update["identifier_to_merge"]["prioritization"] == [
        "least_recently_updated"
    ]
    assert update["identifier_to_keep"]["prioritization"] == [
        "most_recently_updated"
    ]


def test_track_email_alias(client: BrazeClient, sent) -> None:
    client.user.track_email_alias("a@example.com", "a", "l")

    (req,) = sent
    assert (req.endpoint, req.method) == ("users/track", "POST")
    assert req.data == {
        "attributes": [
            {
                "_update_existing_only": False,
                "user_alias": {"alias_name": "a", "alias_label": "l"},
                "email": "a@example.com",
            }
        ]
    }


def test_identify(client: BrazeClient, sent) -> None:
    client.user.identify("u1", "a", "l")

    (req,) = sent
    assert (req.endpoint, req.method) == ("users/identify", "POST")
    assert req.data == {
        "aliases_to_identify": [
            {
                "external_id": "u1",
                "user_alias": {"alias_name": "a", "alias_label": "l"},
            }
        ],
        "merge_behavior": "merge",
    }
