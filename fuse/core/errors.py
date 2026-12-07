"""Core Errors.

Exception-based classes for API interactions.
"""


class FuseError(Exception):
    """Base class for every exception raised by the Fuse SDK.

    Catch this to handle any Fuse error with a single ``except`` clause.
    """


class BrazeClientError(FuseError):
    """Represents a custom exception for the Braze client.

    General-purpose exception designed to handle errors related to
    interactions or operations within the Braze client. Extend this
    exception to implement specific error handling for Braze client-based
    operations.
    """
