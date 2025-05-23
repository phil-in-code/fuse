""" Custom Exceptions.

Provides wrapper classes for endpoint related exceptions.
"""


class CampaignExportError(Exception):
    """
    Exception raised when Campaign Export based request-build encounters an error.
    """

    pass


class SegmentExportError(Exception):
    """
    Exception raised when Segment Export based request-build encounters an error
    """

    pass


class UserExportError(Exception):
    """
    Exception raised when User Export based request-build encounters an error.
    """

    pass


class EmailRequestError(Exception):
    """
    Exception raised when Email based request-build encounters an error.
    """

    pass


class MessageRequestError(Exception):
    """
    Exception raised when Message based request-build encounters an error
    """

    pass


class MissingFieldError(Exception):
    """
    Exception raised when an expected field is missing from the request.
    """

    pass


class MissingIdentifierError(Exception):
    """
    Exception raised when a required identifier is missing from the request.
    """

    pass


class TemplateRequestError(Exception):
    """
    Exception raised when Template based request-build encounters an error.
    """

    pass


class UserRequestError(Exception):
    """
    Exception raised when User based request-build encounters an error.
    """

    pass
