""" Examples: Export-Users Endpoints."""

import os
from typing import Union

from fuse import BrazeClient
from fuse.core.handlers.response import BrazeResponse


braze = BrazeClient(os.environ['API_KEY'], fast_json=False)


# (Supported) FUNCTION: [profile_external_id, profile_email]

res: Union[BrazeResponse, None] = None

if os.environ['FUNCTION'] == 'profile_external_id':
    res = braze.export_users.profile(external_id=os.environ[os.environ['EXTERNAL_ID']])

if os.environ['FUNCTION'] == 'profile_email':
    res = braze.export_users.profile(email_address=os.environ['EMAIL'])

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

# braze.documentation.export_users()
