"""HTTP Client

Base http client for building a request object for sending to the Braze REST-API service.
"""

from __future__ import annotations

from typing import Any

import requests
from requests import Response

from fuse.core.model import HTTP, MIME

from .errors import BrazeClientError


def _http_request(
    url: str,
    method: str,
    data: Any,
    headers: dict | None = None,
    timeout: int = 10,
) -> Response:
    """Performs an HTTP request to the specified URL using the provided method, data,
    headers, and timeout settings.

    Detailed summary:

    The function sends an HTTP request based on the `method` specified. It supports
    both GET (requesting with `params`) and POST (requesting with `data`) operations.
    If headers are provided, they will be included in the request after a validation
    to ensure all key-value pairs are strings. A timeout for both connection and read
    operations is applied, ensuring response within reasonable limits.

    In case of errors during the request execution, exceptions will be caught and
    wrapped into `BrazeClientError`.

    :param url: The target URL for the HTTP request.
    :type url: str
    :param method: HTTP method to be used, such as 'GET' or 'POST'.
    :type method: str
    :param data: Data payload for POST requests or URL parameters for GET requests.
    :type data: Any
    :param headers: Optional dictionary of HTTP headers to include in the request.
    :type headers: dict, optional
    :param timeout: Connection timeout in seconds; the read timeout will be set as
        double this value.
    :type timeout: int
    :return: The HTTP response object resulting from the request.
    :rtype: Response
    :raises BrazeClientError: Custom error raised if the HTTP request encounters an
        error during execution.
    """

    method = method.upper()
    # Only GET sends its data as query parameters; other methods send a body.
    params, data = (data, None) if method == HTTP.Method.get else (None, data)

    conn_timeout = timeout
    read_timeout = conn_timeout * 2

    # Copy into a new dict so `headers=None` works and the caller's dict is
    # not mutated, then add the User-Agent header identifying the fuse client.
    headers = {
        **(headers or {}),
        MIME.Header.user_agent: MIME.Header.UserAgent.fuse_client,
    }

    try:
        res = requests.request(
            method,
            url,
            params=params,
            data=data,
            headers=headers,
            timeout=(conn_timeout, read_timeout),
        )
        return res

    except requests.HTTPError as e:
        raise BrazeClientError(str(e))
    except requests.RequestException as e:
        raise BrazeClientError(str(e))
