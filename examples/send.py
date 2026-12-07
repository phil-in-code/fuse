""" Examples: Send Endpoints."""
from __future__ import annotations

import os

from fuse import BrazeClient
from fuse.core.handlers.response import BrazeResponse
from fuse.utils import message

braze = BrazeClient(os.environ['API_KEY'], fast_json=True)

# (Supported) FUNCTION: [campaign, canvas]

res: BrazeResponse | None = None

if os.environ['FUNCTION'] == 'campaign':

    recipients = message.recipient(
        email=os.environ['EMAIL'],
        trigger_properties={'type': 'dummy_event', 'value': '42'},
        send_to_existing_only=True,
    )

    res = braze.send.campaign(
        campaign_id=os.environ['CAMPAIGN_ID'],
        recipients=[recipients],
    )

if os.environ['FUNCTION'] == 'canvas':

    recipients = message.recipient(
        email=os.environ['EMAIL'],
        canvas_entry_properties={'type': 'example_event', 'value': '99'},
        send_to_existing_only=True,
    )

    res = braze.send.canvas_message(
        canvas_id=os.environ['CANVAS_ID'],
        recipients=[recipients],
    )

if os.environ['FUNCTION'] and res:
    print(f"Status Code: {res.status_code()}")
    print(f"JSON Body: {res.body()}")


# print(f"JSON Body: {res.body()}")
# print(f"Raw Body: {res.raw_body()}")
# print(f"Is OK: {res.is_ok()}")
# print(f"Status Code: {res.status_code()}")
# print(f"Status: {res.status()}")
# print(f"Return Headers: {res.return_headers()}")
# print(f"Rate Limit: {res.rate_limit()}")
# print(f"Rate Limit Remaining: {res.rate_limit_remaining()}")
# print(f"Rate Limit Reset: {res.rate_limit_reset()}")
# print(f"Error: {res.error()}")
# print(f"Error Message: {res.error_message()}")

# braze.documentation.messages_send()
