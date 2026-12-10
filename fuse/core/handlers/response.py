"""Response Handlers.

Provides handler classes and methods for interacting with Braze API responses.
"""

from __future__ import annotations

import json
from typing import Any, Literal, overload

from requests import Response
from requests.structures import CaseInsensitiveDict


class BrazeResponse:
    """Represents a Braze API response.

    The BrazeResponse class provides utilities for interpreting and processing
    responses returned from the Braze API. It allows you to easily access the
    response body, status, headers, and additional details like rate limits
    and error messages. This class is designed to handle both successful and
    error responses, providing structured information as JSON or raw data when
    available.

    :ivar response: The original response object returned by the HTTP request.
    :type response: requests.Response
    :ivar _json_error: The error detail, if encountered during JSON parsing.
    :type json_error: Optional[str]
    :ivar _json: Parsed JSON content of the response, if present.
    :type json: Optional[dict]
    :ivar fast_json: Whether orjson is used to parse the response.
    :type fast_json: bool
    """

    def __init__(self, response, *, fast_json: bool = False):
        self.response = response
        self._json: Any = None
        self._json_error: str | None = None
        self.fast_json = fast_json

        try:
            if self.fast_json:
                # Include orjson library for enhanced JSON serialization and deserialization.
                import orjson

                self._json = orjson.loads(response.content)
            else:
                self._json = json.loads(response.content)
        except ValueError as e:
            self._json_error = str(e)

    def is_ok(self, success_code_prefix: str = "2") -> bool:
        """Determines if the HTTP response is considered successful based on the provided success code prefix.

        This method checks if the response contains valid JSON data and if the status code of the
        response starts with the specified success code prefix. By default, the method checks
        if the status code starts with '2' (generally indicative of HTTP success).

        :param success_code_prefix: A string specifying the prefix for HTTP status codes that
            indicates success. Default is '2'.
        :return: Boolean value indicating whether the response is successful (True) or not (False).
        :rtype: bool
        """

        return self._json is not None and str(
            self.response.status_code
        ).startswith(success_code_prefix)

    def partial_errors(self) -> list[dict]:
        """Returns the per-object errors in a successful response.

        Some endpoints, such as ``/users/track``, respond with a 2xx status
        even when some objects were rejected, listing them in an ``errors``
        array: for example ``{"type": "...", "input_array": "events",
        "index": 0}``. `is_ok` is True for such a response, so check this as
        well.

        :return: The ``errors`` array, or an empty list if there is none.
        :rtype: list[dict]
        """

        if not self.is_ok() or not isinstance(self._json, dict):
            return []
        errors = self._json.get("errors")
        return errors if isinstance(errors, list) else []

    @overload
    def body(self, as_json: Literal[True] = True) -> Any: ...
    @overload
    def body(self, as_json: Literal[False]) -> bytes: ...
    @overload
    def body(self, as_json: bool) -> Any: ...

    def body(self, as_json: bool = True) -> Any:
        """Returns the body content of the response, either in JSON format or as
        raw bytes, depending on the input parameter.

        :param as_json: Determines the format of the returned content. If set
            to True, the response body is returned as JSON. If False, the raw
            byte content of the response is returned.
        :type as_json: bool

        :return: The parsed JSON (usually a ``dict``), or the raw ``bytes``
            when ``as_json`` is False.
        """

        if as_json:
            return self._json
        else:
            return self.response.content

    def raw_body(self) -> bytes:
        """Retrieves the raw string content of the HTTP response.

        This method accesses the `content` attribute of the `Response` object
        contained within the class instance and returns its value. The returned
        content represents the raw data received from the HTTP response, which
        may be in byte format.

        :return: The raw HTTP response content, as received in the `Response`.
        :rtype: bytes
        """

        return self.response.content

    def native_response(self) -> Response:
        """Returns the native HTTP response object.

        This method provides access to the raw HTTP response object that can be used
        for advanced operations or direct manipulation not provided by higher-level
        abstractions.

        :returns: The original HTTP response object encapsulated within this class.
        :rtype: requests.Response
        """

        return self.response

    def status_code(self) -> int:
        """Provides the status code of the HTTP response.

        This method retrieves the HTTP status code from the response object
        associated with the current instance. The status code indicates the
        result of the HTTP request made. Commonly, it may represent success,
        redirect, client error, or server error.

        :return: HTTP response status code
        :rtype: int
        """

        return self.response.status_code

    def return_headers(self) -> CaseInsensitiveDict[str]:
        """Returns the headers of the HTTP response as a case-insensitive dictionary.

        This method retrieves the headers from the HTTP response object, providing
        them in a case-insensitive manner. The returned object allows headers to be
        accessed without case sensitivity, which ensures consistent and convenient
        interfacing regardless of capitalization in header keys.

        :return: Case-insensitive dictionary of HTTP response headers.
        :rtype: requests.structures.CaseInsensitiveDict
        """

        return self.response.headers

    def status(self) -> str:
        """Constructs a status string composed of the response's status code and reason.

        This method retrieves the HTTP response status code and, if available, the
        reason phrase associated with the response. It then combines both into a
        single formatted string for output. The `response.reason` is checked for
        availability before inclusion.

        :return: A string in the format "{status_code} {reason}" where `reason` is
                 omitted if not present.
        :rtype: str
        """

        if self.response.reason:
            return f"{self.response.status_code} {self.response.reason}"

        return str(self.response.status_code)

    def error(self) -> BrazeResponseError | Literal[False]:
        """Determines the error state based on the response and returns an error object
        if applicable.

        If the response indicates success, returns False. Otherwise, constructs and returns
        a `BrazeResponseError` object with the relevant status code and error message.

        This function checks whether the response was successful using the `is_ok`
        method. If the response was not successful, the function attempts to extract
        an error from `_json_error`, or, in its absence, uses the current status code
        and error message to construct an error object.

        :rtype: BrazeResponseError | Literal[False]
        :return: Returns `False` if there is no error. Otherwise, it returns a
            `BrazeResponseError` instance containing the status code and error
            message.
        """

        if self.is_ok():
            return False

        if self._json_error is None:
            code = self.status_code()
            message = self.error_message()
        else:
            code = self.status_code()
            message = self._json_error

        return BrazeResponseError(code, message)

    def error_message(self) -> str:
        """Constructs and returns an error message string based on the JSON response.

        The method checks for the presence of keys `error` and `message` in
        the JSON response data to extract an appropriate error message. If
        neither is present, defaults to a generic error message. The returned
        value is always a string, even if the message is not provided in the
        response data.

        :return: A string representing the error message, derived from the response JSON.
        :rtype: str
        """

        msg = ""
        body = self._json if isinstance(self._json, dict) else {}
        # Braze returns multiple root key-names for errors.
        if "error" in body:
            if body.get("error", False):
                msg = body.get("error", "")
        elif "message" in body:
            if body.get("message", False):
                msg = body.get("message", "")
        else:
            msg = "an error occurred but no details were provided"

        return str(msg)

    def rate_limit(self, header: str = "X-RateLimit-Limit") -> int | None:
        """Evaluates the rate limit value from a specific header in the HTTP response.

        The method extracts a numeric rate limit value from the provided header and returns it as an integer.
        If the header is not present or does not contain a valid value, the method will return None.

        :param header: The name of the HTTP header to extract the rate limit value from.
        :type header: str
        :return: The rate limit value from the specified header as an integer, or None if the value
                 is not present or invalid.
        :rtype: Optional[int]
        """

        val = self._field_from_headers(header)

        return int(val) if val else None

    def rate_limit_remaining(
        self, header: str = "X-RateLimit-Remaining"
    ) -> int | None:
        """Retrieve the remaining rate limit from the headers.

        This method extracts the rate limit information from the provided
        header key. If no value is found for the header or the header is
        missing, the method returns None. The extracted value is converted
        to an integer before being returned.

        :param header: The name of the header that contains the rate limit
                       remaining value.
        :type header: str
        :return: The remaining rate limit as an integer if the header exists,
                 otherwise None.
        :rtype: Optional[int]
        """

        val = self._field_from_headers(header)

        return int(val) if val else None

    def rate_limit_reset(
        self, header: str = "X-RateLimit-Reset"
    ) -> int | None:
        """Extract and convert the rate limit reset value from the provided HTTP headers
        as a Unix timestamp (epoch time in seconds).

        This function attempts to retrieve the value of the specified header from the HTTP
        response headers, convert it to an integer if present, and return it. If the header
        is not found in the response or its value is empty, the function returns None.

        :param header: The name of the HTTP header to extract the rate limit reset value
            from. Defaults to 'X-RateLimit-Reset'.
        :return: The rate limit reset time as an integer if the header is found and has a
            value; otherwise, None.
        :rtype: Optional[int]
        """

        val = self._field_from_headers(header)

        return int(val) if val else None

    def _field_from_headers(self, header: str) -> Any | None:
        """Extracts a specific header value from the response headers.

        This method searches for a header in the response headers dictionary
        using a case-insensitive comparison and returns its corresponding value
        if found, otherwise returns None.

        :param header: The name of the header to search for in the response
            headers.
        :type header: str
        :return: The value of the specified header if found in the response
            headers, otherwise None.
        :rtype: Union[Any, None]
        """

        return self.response.headers.get(header)


class BrazeResponseError:
    """Braze error response handler.

    This class represents an error response from Braze's API. It encapsulates
    the error details provided in the response, which usually include an error
    code and an error message for further handling or debugging purposes.

    :ivar code: Contains the error code returned by the API.
    :type code: int
    :ivar message: Contains the error message returned by the API.
    :type message: str
    """

    def __init__(self, code, message):
        self.code = code
        self.message = message

    def __repr__(self) -> str:
        return (
            f"BrazeResponseError(code={self.code!r}, message={self.message!r})"
        )
