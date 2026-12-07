"""Custom Exceptions.

Provides wrapper classes for endpoint related exceptions.
"""

from fuse.core.errors import FuseError


class CampaignExportError(FuseError):
    """
    Exception raised when Campaign Export based request-build encounters an error.
    """


class SegmentExportError(FuseError):
    """
    Exception raised when Segment Export based request-build encounters an error
    """


class UserExportError(FuseError):
    """
    Exception raised when User Export based request-build encounters an error.
    """


class EmailRequestError(FuseError):
    """
    Exception raised when Email based request-build encounters an error.
    """


class MessageRequestError(FuseError):
    """
    Exception raised when Message based request-build encounters an error
    """


class MissingFieldError(FuseError):
    """
    Exception raised when an expected field is missing from the request.
    """


class MissingIdentifierError(FuseError):
    """
    Exception raised when a required identifier is missing from the request.
    """


class TemplateRequestError(FuseError):
    """
    Exception raised when Template based request-build encounters an error.
    """


class UserRequestError(FuseError):
    """
    Exception raised when User based request-build encounters an error.
    """
