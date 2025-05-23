""" Core Errors.

Exception-based classes for API interactions.
"""


class BrazeClientError(Exception):
    """ Represents a custom exception for the Braze client.

    General-purpose exception designed to handle errors related to
    interactions or operations within the Braze client. Extend this
    exception to implement specific error handling for Braze client-based
    operations.
    """

    pass
