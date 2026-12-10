"""HTTP Client

Base http client for building a request object for sending to the Braze REST-API service.
"""

from __future__ import annotations

from typing import Any

import requests
from requests import Response
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from fuse.core.model import API, HTTP, MIME

from .errors import BrazeClientError

#: Statuses retried for idempotent methods. POST is retried only on 429.
RETRY_STATUSES = (429, 500, 502, 503, 504)


class _BrazeRetry(Retry):
    """Retry policy for Braze requests.

    Idempotent methods (GET, PUT, DELETE, ...) are retried on 429 and 5xx.
    POST is retried only on 429: Braze rejects a rate-limited request without
    processing it, whereas a 5xx may follow a partial write (for example a
    message that was already sent).
    """

    def is_retry(self, method, status_code, has_retry_after=False):
        if status_code == 429 and self.total:
            return True
        return super().is_retry(method, status_code, has_retry_after)


def create_session(max_retries: int = 3) -> requests.Session:
    """Creates a session with connection pooling and Braze's retry policy.

    :param max_retries: Maximum retries per request; 0 disables retries.
    :return: A configured ``requests.Session``.
    """

    retry = _BrazeRetry(
        total=max_retries,
        backoff_factor=0.5,
        status_forcelist=RETRY_STATUSES,
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)

    session = requests.Session()
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def _query_params(data: Any) -> Any:
    """Returns GET data ready for the query string.

    ``requests`` writes Python's ``True`` as ``True``, but Braze's query
    parameters are typed as JSON booleans and expect ``true`` or ``false``,
    as in ``/canvas/data_series?include_step_breakdown=true``.
    """

    if not isinstance(data, dict):
        return data
    return {
        key: str(value).lower() if isinstance(value, bool) else value
        for key, value in data.items()
    }


def _http_request(
    url: str,
    method: str,
    data: Any,
    headers: dict | None = None,
    timeout: int = API.timeout,
    session: requests.Session | None = None,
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
    :type headers: dict | None
    :param timeout: Connection timeout in seconds; the read timeout will be set as
        double this value.
    :type timeout: int
    :param session: Optional session to send the request with, for connection
        pooling and retries. Defaults to a one-off request.
    :return: The HTTP response object resulting from the request.
    :rtype: Response
    :raises BrazeClientError: Custom error raised if the HTTP request encounters an
        error during execution.
    """

    method = method.upper()
    # Only GET sends its data as query parameters; other methods send a body.
    params, data = (
        (_query_params(data), None)
        if method == HTTP.Method.get
        else (None, data)
    )

    conn_timeout = timeout
    read_timeout = conn_timeout * 2

    # Copy into a new dict so `headers=None` works and the caller's dict is
    # not mutated, then add the User-Agent header identifying the fuse client.
    headers = {
        **(headers or {}),
        MIME.Header.user_agent: MIME.Header.UserAgent.fuse_client,
    }

    try:
        res = (session or requests).request(
            method,
            url,
            params=params,
            data=data,
            headers=headers,
            timeout=(conn_timeout, read_timeout),
        )
        return res

    except requests.RequestException as e:
        raise BrazeClientError(str(e)) from e
