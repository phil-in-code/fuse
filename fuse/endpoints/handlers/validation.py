"""Endpoints Validation.

Helper functions for validating common data values and objects related to Braze API requests.
"""

from __future__ import annotations

from fuse.endpoints.handlers.exceptions import (
    MissingFieldError,
    OutOfBoundsError,
    UnsupportedValueError,
)
from fuse.endpoints.models.common import Prioritization, RequestFields


def if_greater_than(
    field: int, threshold: int, description: str | None = None
) -> None:
    """Evaluates if a given field value is greater than a specified threshold
    and raises an OutOfBoundsError (a ValueError) with a descriptive error message when the
    condition is met.

    This function allows an optional description parameter to customize
    the error message. If the description is not provided, a default
    error message is used.

    :param field: The value to be evaluated against the threshold.
    :param threshold: The maximum allowed value for the field.
    :param description: Custom error message to be used if the condition
        is met. Defaults to None.
    :return: This function does not return any value.
    :raises OutOfBoundsError: Raised when the field value exceeds the threshold.
    """

    error_message = f"out of bounds, enter a value <= {threshold}"

    if description:
        error_message = description

    if field > threshold:
        raise OutOfBoundsError(error_message)


def email_prioritization(recipients: list[dict]) -> None:
    """Evaluates and checks the validity of email recipients and their prioritization fields.

    This function ensures that each provided recipient dictionary includes the necessary
    'email' and 'prioritization' keys, and further validates that the prioritization listed
    are supported by the application. If any recipient data is invalid, a `MissingFieldError` is raised.

    :param recipients: A list of dictionaries where each dictionary represents an email recipient.
                      Each dictionary should include an 'email' key representing the recipient's email
                      and a 'prioritization' key containing a list of prioritization levels.
    :type recipients: List[dict]
    :raises MissingFieldError: If a recipient lacks the required 'prioritization' field.
    :raises UnsupportedValueError: If an unsupported prioritization level is encountered.
    :return: None
    """

    for recipient in recipients:
        if (
            RequestFields.User.email in recipient
            and not RequestFields.UserData.prioritization in recipient
        ):
            raise MissingFieldError(
                "missing prioritization array for email recipient"
            )
        elif (
            RequestFields.User.email in recipient
            and RequestFields.UserData.prioritization in recipient
        ):
            for priority in recipient[RequestFields.UserData.prioritization]:
                if priority not in Prioritization.supported():
                    raise UnsupportedValueError(
                        f"email prioritization not supported: {priority!r}"
                    )
