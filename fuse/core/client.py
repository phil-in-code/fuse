"""Core Client.

Core client for payload formatting and HTTP interactions.
"""

from __future__ import annotations

import json
from typing import Any

import requests

from fuse.core.handlers.response import BrazeResponse
from fuse.core.http_client import _http_request, create_session
from fuse.core.model import API, HTTP, MIME


class ClientCore:
    """Provides functionality for interacting with the Braze API to perform various HTTP
    requests (GET, POST, DELETE) authenticated with an API key, and tailored to a
    specific region.

    The `ClientCore` class is designed to handle requests to the Braze API, allowing
    flexible configuration of headers, timeouts, and optional JSON serialization.
    Options such as `fast_json` and `max_retries` are set at initialization.
    The class simplifies API interactions by providing dedicated methods for making
    requests and handling headers, as well as formatting JSON payloads.

    :ivar api_key: The API key used for authenticating requests to the Braze API.
    :type api_key: str
    :ivar region: The base URL region to which API requests are sent.
    :type region: str
    :ivar timeout: The timeout period (in seconds) for the HTTP requests.
    :type timeout: int
    :ivar fast_json: Whether orjson is used for JSON serialization.
    :type fast_json: bool
    """

    def __init__(
        self,
        api_key: str,
        region: str = API.Region.default,
        timeout: int = API.timeout,
        session: requests.Session | None = None,
        max_retries: int = 3,
        *,
        fast_json: bool = False,
    ):
        # Check before creating the session, so a missing optional dependency
        # fails here rather than on the first request.
        if fast_json:
            try:
                import orjson  # noqa: F401 (availability check)
            except ImportError as e:
                raise ImportError(
                    "fast_json=True requires the orjson package: "
                    "pip install orjson"
                ) from e

        self.api_key = api_key
        self.region = region
        self.timeout = timeout
        # One pooled session per client; retries rate-limited and failed requests.
        self.session = (
            session if session is not None else create_session(max_retries)
        )
        # Use orjson for request and response JSON.
        self.fast_json = fast_json

    def _http_request(
        self,
        endpoint: str,
        method: str,
        data: Any,
        headers: dict | None = None,
    ) -> BrazeResponse:
        """Send an HTTP request to the specified endpoint using the given method, data, and headers.

        This function constructs a full URL by combining the specified endpoint with the region
        associated with the client instance. It then sends an HTTP request with the parameters
        provided, handling optional headers, and wraps the response inside a BrazeResponse object
        for further processing. Timeouts are governed by the provided `timeout` parameter of the instance.

        :param endpoint: The API endpoint to which the request is sent. Should be a string
            relative to the base region URL.
        :param method: The HTTP method (e.g., 'GET', 'POST') to be used for the request.
        :param data: The payload of the request. Can include any serializable data
            type required by the API.
        :param headers: An optional dictionary of HTTP headers to include in the request.
            If no headers are provided, defaults to None.
        :return: A `BrazeResponse` object wrapping the HTTP response and any additional
            options configured.
        """

        clean_endpoint = endpoint.removeprefix("/")

        url = f"{self.region}/{clean_endpoint}"

        return BrazeResponse(
            _http_request(
                url, method, data, headers, self.timeout, self.session
            ),
            fast_json=self.fast_json,
        )

    def _default_headers(self, headers: dict | None) -> dict:
        """Prepares and returns the default HTTP headers for a request. This includes
        the mandatory headers required for the proper authentication and content
        type.

        It updates the base default headers with any additional headers
        provided as input.

        :param headers: Optional. A dictionary containing additional headers to
            include or override default headers in the request.
        :type headers: dict, optional
        :return: A dictionary containing the final set of HTTP headers for the
            request, combining default headers with the additional headers provided.
        :rtype: dict
        """

        default = {
            MIME.Header.content_type: MIME.Header.ContentType.application_json,
            MIME.Header.authorization: f"{MIME.Header.Authorization.bearer} {self.api_key}",
        }
        if headers:
            headers = dict(default, **headers)
        else:
            headers = default

        return headers

    def _api_request(
        self,
        endpoint: str,
        method: str,
        data: Any,
        headers: dict | None = None,
    ) -> BrazeResponse:
        """Makes an API request to a specified endpoint with given method, data, and headers.
        This method sends a request to the Braze API and applies default headers if no
        custom headers are provided.

        :param endpoint: The URL path of the API endpoint to which the request is sent.
        :type endpoint: str
        :param method: The HTTP method to use for the request, such as 'GET' or 'POST'.
        :type method: str
        :param data: The payload to include in the request, typically in string format.
        :type data: str
        :param headers: Optional dictionary of additional headers to include in the request.
        :type headers: dict, optional
        :return: The response from the API as a `BrazeResponse` object.
        :rtype: BrazeResponse
        """

        return self._http_request(
            endpoint, method, data, self._default_headers(headers)
        )

    def api_get(
        self,
        endpoint: str,
        data: dict | None = None,
        headers: dict | None = None,
    ) -> BrazeResponse:
        """Executes an API GET request to the specified endpoint, optionally sending data
        and headers. This method communicates with the backend and is designed to
        handle the HTTP GET method, returning the server's response.

        :param endpoint: The API endpoint to which the GET request is sent.
        :type endpoint: str
        :param data: Optional dictionary containing data to be sent in the request.
                     Defaults to None.
        :type data: dict, optional
        :param headers: An optional dictionary containing HTTP headers to be included
                        with the request. Defaults to None.
        :type headers: dict, optional
        :return: An instance of BrazeResponse representing the server's response to
                 the GET request.
        :rtype: BrazeResponse
        """

        return self._api_request(endpoint, HTTP.Method.get, data, headers)

    def api_post(
        self, endpoint: str, data: dict, headers: dict | None = None
    ) -> BrazeResponse:
        """Sends a POST request to the specified API endpoint with the given data and headers.

        It formats the data as a JSON payload before making the request.

        :param endpoint: The API endpoint to send the POST request to.
        :type endpoint: str
        :param data: A dictionary containing the data to be sent in the request payload.
        :type data: dict
        :param headers: Optional HTTP headers to include in the request. Defaults to None.
        :type headers: dict, optional
        :return: The response object from the API request.
        :rtype: object
        """

        return self._api_request(
            endpoint,
            HTTP.Method.post,
            self._format_json_payload(data),
            headers,
        )

    def api_delete(
        self,
        endpoint: str,
        data: dict | None = None,
        headers: dict | None = None,
    ) -> BrazeResponse:
        """
        Performs a DELETE request to the specified API endpoint using the given data
        and headers.

        This method facilitates interaction with an external API by sending a DELETE
        HTTP request. The caller can specify the target endpoint and optionally
        provide request body data or additional request headers to customize
        the request. The method encapsulates the request logic and delegates
        actual execution to a lower-level `_api_request` method.

        :param endpoint: The API endpoint to send the DELETE request to.
        :type endpoint: str
        :param data: Optional data to send as the JSON request body. Defaults to None.
        :type data: dict, optional
        :param headers: Custom headers to be included in the DELETE request. Defaults to None.
        :type headers: dict, optional
        :return: The response object resulting from the API request.
        """

        return self._api_request(
            endpoint, HTTP.Method.delete, self._json_body(data), headers
        )

    def api_put(
        self, endpoint: str, data: dict, headers: dict | None = None
    ) -> BrazeResponse:
        """Sends a PUT request with a JSON body to the specified endpoint.

        :param endpoint: The API endpoint to send the PUT request to.
        :param data: The data to send as the JSON request body.
        :param headers: Optional HTTP headers to include in the request.
        :return: The response from the API as a `BrazeResponse` object.
        """

        return self._api_request(
            endpoint, HTTP.Method.put, self._format_json_payload(data), headers
        )

    def api_patch(
        self, endpoint: str, data: dict, headers: dict | None = None
    ) -> BrazeResponse:
        """Sends a PATCH request with a JSON body to the specified endpoint.

        :param endpoint: The API endpoint to send the PATCH request to.
        :param data: The data to send as the JSON request body.
        :param headers: Optional HTTP headers to include in the request.
        :return: The response from the API as a `BrazeResponse` object.
        """

        return self._api_request(
            endpoint,
            HTTP.Method.patch,
            self._format_json_payload(data),
            headers,
        )

    def _json_body(self, data: dict | None) -> bytes | str | None:
        """Serialises `data` as JSON, or returns None when there is no data."""

        return None if data is None else self._format_json_payload(data)

    def _format_json_payload(self, data: dict) -> bytes | str | Any:
        """Formats the given data into a JSON payload using the appropriate serialization
        library. If `self.json_serialize` is enabled, it opts for `orjson` for enhanced
        JSON serialization and deserialization. Otherwise, it falls back to Python's
        built-in `json` module.

        :param data: The data to be serialized into JSON format.
        :type data: dict
        :return: A JSON serialized representation of the data, the type of which
                 depends on the serialization method selected (`bytes`, `str` or `Any`).
        :rtype: Union[bytes, str, Any]
        """

        if self.fast_json:
            # Include orjson library for enhanced JSON serialization and deserialization.
            import orjson

            return orjson.dumps(data)
        else:
            return json.dumps(data)
