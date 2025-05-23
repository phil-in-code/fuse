""" Core Model: MIME Types, HTTP Methods, and more.

Classes and constants related to the core model of the Fuse client.
"""

from fuse import __version__


class API:
    """ API Constants."""

    class Region:
        """ API Regions - datacenter location for Braze Workspace."""

        default = 'https://rest.fra-02.braze.eu'


class HTTP:
    """ HTTP Constants."""

    class Method:
        """ HTTP Methods."""

        get = 'GET'
        post = 'POST'
        put = 'PUT'
        delete = 'DELETE'
        patch = 'PATCH'


class MIME:
    """ MIME Types."""

    class Header:
        """ HTTP Header Constants."""

        authorization = 'Authorization'
        content_type = 'Content-Type'
        user_agent = 'User-Agent'
        # Custom header required for bulk user updates using the `track` endpoint.
        x_braze_bulk = 'X-Braze-Bulk'

        class Authorization:
            """ API Authorization strategies."""

            basic = 'Basic'
            bearer = 'Bearer'

        class ContentType:
            """ HTTP Content Types."""

            application_json = 'application/json'
            text_plain = 'text/plain'

        class UserAgent:
            """ User Agent Header."""

            fuse_client = f"python-fuse-client v{__version__}"


class Options:
    """ List of supported kwargs as client options."""

    class JSON:
        """ List of supported JSON options."""

        # Use the orjson package for improved JSON serialization and deserialization performance.
        custom_serializer = 'fast_json'
