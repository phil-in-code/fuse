"""Export Endpoints.

With this collection of endpoints, you can access and export various levels of details on your KPIs,
News Feed cards, app sessions, users, segments, campaigns, and Canvases.

Resources:
https://www.braze.com/docs/api/endpoints/export

"""

from __future__ import annotations

from fuse.core.client import ClientCore
from fuse.core.handlers.response import BrazeResponse
from fuse.endpoints.handlers.exceptions import (
    CampaignExportError,
    CanvasExportError,
    MissingIdentifierError,
    SegmentExportError,
)
from fuse.endpoints.models.common import RequestFields


class Export(ClientCore):
    """Represents the Export functionality of the ClientCore system.

    Provides tools for making export-related API requests using the provided
    authentication credentials and configuration settings.

    :ivar api_key: API key used for authenticating API requests.
    :type api_key: str
    :ivar region: The region associated with the API being accessed.
    :type region: str
    :ivar timeout: Timeout duration for API requests.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout, **kwargs):
        super().__init__(api_key, region, timeout, **kwargs)

    def details_request(
        self, key: str, _id: str, endpoint: str
    ) -> BrazeResponse:
        """Sends a GET request to retrieve details based on the provided key, ID, and endpoint.

        The method constructs a dictionary containing the specified key as a key
        and the associated `_id` as its value. It then calls the `api_get` method
        with the provided endpoint and the constructed data.

        :param key: The key to be used in the constructed data for the GET request.
        :param _id: The identifier to be associated with the key in the request data.
        :param endpoint: The API endpoint to which the GET request will be sent.
        :return: A BrazeResponse object resulting from the GET request operation.
        :rtype: BrazeResponse
        """

        data = {key: _id}

        return self.api_get(endpoint, data)


class Campaigns(ClientCore):
    """Represents the Campaigns functionality, including retrieval and operation on campaign data.

    This class provides methods to interact with the Braze API for campaign-related operations.
    It allows users to fetch campaign analytics, details, lists, and timeseries data for
    specific sends. The Campaigns class inherits from the ClientCore base class, which
    manages the underlying API connection and request handling.

    :ivar api_key: The API key for authentication with the Braze API.
    :type api_key: str
    :ivar region: The Braze API region where the requests are directed.
    :type region: str
    :ivar timeout: The timeout setting (in seconds) for API requests.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def analytics(
        self, campaign_id: str, days: int, end_date: str | None = None
    ) -> BrazeResponse:
        """Fetches campaign analytics data for a given campaign within a specific time range.

        This method retrieves data points related to the provided campaign ID over a
        specified number of days. Optionally, an end date can be supplied to delimit
        the window of time for which the analytics data should be fetched. The method
        throws an error if the given number of days exceeds the allowed maximum or
        falls below the minimum.

        :param campaign_id: The unique identifier of the campaign to retrieve analytics for.
        :param days: The number of days for which analytics data is requested.
            Must be a value between 1 and 100 (inclusive).
        :param end_date: (Optional) A specific end date to finalize the time range.
        :return: An instance of BrazeResponse containing the analytics data.
        :rtype: BrazeResponse
        :raises CampaignExportError: If the value of `days` exceeds 100 or is less than 1.
        """

        if days > 100:
            raise CampaignExportError(
                "length of days is greater than max: 100"
            )
        if days < 1:
            raise CampaignExportError("length of days is less than min: 1")

        data = {
            RequestFields.Message.campaign_id: campaign_id,
            RequestFields.Export.length: days,
        }

        if end_date:
            data[RequestFields.Export.ending_at] = end_date

        return self.api_get("campaigns/data_series", data)

    def details(self, campaign_id: str) -> BrazeResponse:
        """Fetches detailed information about a specific campaign by its ID.

        This method sends a GET request to the "campaigns/details" Braze API
        endpoint to retrieve the details associated with the specified campaign.
        The campaign ID determines which campaign's details are retrieved. The
        response contains the campaign's associated metadata and properties.

        :param campaign_id: The unique identifier of the campaign whose details
            are to be fetched.
        :return: The response object containing details of the specified campaign.
        :rtype: BrazeResponse
        """

        data = {RequestFields.Message.campaign_id: campaign_id}

        return self.api_get("campaigns/details", data)

    def list(
        self,
        page: int = 0,
        sort: str = "desc",
        archived: bool = False,
        last_edit: str | None = None,
    ) -> BrazeResponse:
        """Retrieves a list of campaigns based on the provided filtering options.

        This function interacts with the API to fetch campaigns by applying filters such as pagination,
        sort direction, archival status, and last edited timestamp.

        NOTE: campaigns are returned in groups of 100 sorted by time of creation (oldest to newest by default).

        :param page: The page number for the paginated campaigns list. Defaults to 0.
        :param sort: Sorting direction for the campaigns, either 'asc' or 'desc'. Defaults to 'desc'.
        :param archived: Whether to include archived campaigns in the results. Defaults to False.
        :param last_edit: Fetch campaigns edited on or after this timestamp, formatted as a string.
        :return: Response object containing the list of campaigns with the applied filters.
        :rtype: BrazeResponse
        """

        data = {}

        if page:
            data.update({RequestFields.Filter.page: page})

        if sort:
            data.update({RequestFields.Filter.sort_direction: sort})

        if archived:
            data.update({RequestFields.Export.include_archived: True})

        if last_edit:
            data.update({RequestFields.Export.last_edit_time: last_edit})

        return self.api_get("campaigns/list", data)

    def send(
        self,
        campaign_id: str,
        send_id: str,
        days: int,
        end_date: str | None = None,
    ) -> BrazeResponse:
        """Sends a timeseries request for a specific campaign and send ID.

        The function validates the provided `days` value for being within the allowed range,
        prepares the request data, and makes an API call to fetch the data series.

        :param campaign_id: The unique identifier for the campaign.
        :param send_id: The unique identifier for the send event within the campaign.
        :param days: The number of days for which to retrieve the data series.
        :param end_date: Optional. The custom ending date for the data series in
            string format.
        :return: The API response encapsulated in a `BrazeResponse` object.
        :raises CampaignExportError: Raised if the value of `days` is either greater
            than 100 or less than 1.
        """

        if days > 100:
            raise CampaignExportError(
                "length of days is greater than max: 100"
            )
        if days < 1:
            raise CampaignExportError("length of days is less than min: 1")

        data = {
            RequestFields.Message.campaign_id: campaign_id,
            RequestFields.Message.send_id: send_id,
            RequestFields.Export.length: days,
        }

        if end_date:
            data[RequestFields.Export.ending_at] = end_date

        return self.api_get("sends/data_series", data)


class Canvas(ClientCore):
    """Represents operations for managing and fetching canvas data through the Braze API.

    This class provides methods to interact with the Braze API for various canvas-related
    actions, including exporting data, fetching details, and listing canvases. It requires
    an API key, region, and timeout during initialization. The methods allow precise control
    over exported or fetched data through filters and optional flags.

    :ivar api_key: API key used for authentication with the Braze API.
    :type api_key: str
    :ivar region: Region where the Braze account is hosted.
    :type region: str
    :ivar timeout: Maximum timeout duration for API requests.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def export(
        self,
        scope: str,
        canvas_id: str,
        start_date: str,
        end_date: str,
        days: int | None = None,
        include_variant_breakdown: bool = False,
        include_step_breakdown: bool = False,
        include_deleted_step_data: bool = False,
    ) -> BrazeResponse:
        """Exports canvas data based on provided parameters, either analytics data or summary data.

        The method supports filtering based on date range and includes options to
        break down data further for variants, steps, and deleted step data. The export
        is dictated by the scope parameter which can be either 'analytics' or 'summary'.

        :param scope: The scope of data to export, must be 'analytics' or 'summary'.
        :type scope: str
        :param canvas_id: Unique identifier for the canvas to export data for.
        :type canvas_id: str
        :param start_date: Start date for the data export in ISO 8601 format (YYYY-MM-DD).
        :type start_date: str
        :param end_date: End date for the data export in ISO 8601 format (YYYY-MM-DD).
        :type end_date: str
        :param days: Optional parameter specifying the number of days for export.
            Must be between 1 and 14 if provided. Overrides `start_date`.
        :type days: int, optional
        :param include_variant_breakdown: Whether to include breakdown by canvas variants.
        :type include_variant_breakdown: bool, optional
        :param include_step_breakdown: Whether to include breakdown by steps in the canvas.
        :type include_step_breakdown: bool, optional
        :param include_deleted_step_data: Whether to include data for deleted steps in the canvas.
        :type include_deleted_step_data: bool, optional
        :return: Returns a BrazeResponse object containing the exported data.
        :rtype: BrazeResponse
        :raises CanvasExportError: If the scope is not 'analytics' or 'summary'.
        :raises CanvasExportError: If `days` is larger than 14 or less than 1.
        """

        data = {
            RequestFields.Canvas.canvas_id: canvas_id,
            RequestFields.Export.starting_at: start_date,
            RequestFields.Export.ending_at: end_date,
        }

        if days:
            if days > 14:
                raise CanvasExportError(
                    "length of days is greater than max: 14"
                )
            if days < 1:
                raise CanvasExportError("length of days is less than min: 1")

            # Braze takes either `length` or `starting_at`, not both.
            data.pop(RequestFields.Export.starting_at)
            data.update({RequestFields.Export.length: days})

        if include_variant_breakdown:
            data.update({RequestFields.Canvas.include_variant_breakdown: True})

        if include_step_breakdown:
            data.update({RequestFields.Canvas.include_step_breakdown: True})

        if include_deleted_step_data:
            data.update({RequestFields.Canvas.include_deleted_step_data: True})

        if scope.lower() == "analytics":
            return self.api_get("canvas/data_series", data)
        elif scope.lower() == "summary":
            return self.api_get("canvas/data_summary", data)
        else:
            raise CanvasExportError(
                "scope must be either 'analytics' or 'summary'"
            )

    def details(self, canvas_id: str) -> BrazeResponse:
        """Fetches the details of a specific Canvas using its unique identifier.

        This function interacts with the Braze API to retrieve detailed
        information about a Canvas. The provided `canvas_id` is used to
        identify the specific Canvas to fetch details for. The function
        returns a `BrazeResponse` object containing the API response for
        the Canvas details.

        :param canvas_id: The unique identifier of the Canvas to fetch details for.
        :type canvas_id: str
        :return: An object of type `BrazeResponse` which encapsulates the API response.
        :rtype: BrazeResponse
        """

        data = {RequestFields.Canvas.canvas_id: canvas_id}

        return self.api_get("canvas/details", data)

    def list(
        self,
        page: int = 0,
        sort: str = "desc",
        archived=False,
        last_edit: str | None = None,
    ) -> BrazeResponse:
        """Lists canvas data from the Braze API with optional filters for pagination,
        sorting, and other information.

        This function communicates with the Braze API to retrieve a list of canvases
        based on the provided parameters. The response object contains the
        requested data, subject to any applied filters or sorting.

        NOTE: Canvases are returned in groups of 100 sorted by time of creation (oldest to newest by default).

        :param page: The page number to retrieve, used for pagination.
        :param sort: The direction to sort the results. Acceptable values include
            "asc" or "desc".
        :param archived: If True, includes archived canvases in the response.
        :param last_edit: A timestamp filter to include only canvases edited after the
            specified time, formatted as a string.
        :return: A BrazeResponse object containing the list of canvases and any related
            metadata.
        """

        data = {}

        if page:
            data.update({RequestFields.Filter.page: page})

        if sort:
            data.update({RequestFields.Filter.sort_direction: sort})

        if archived:
            data.update({RequestFields.Export.include_archived: True})

        if last_edit:
            data.update({RequestFields.Export.last_edit_time: last_edit})

        return self.api_get("canvas/list", data)


class CustomEvents(ClientCore):
    """Represents custom event management and analytics generation.

    This class facilitates interaction with the Braze API for managing custom events
    and generating their analytics. It provides functionality to fetch event lists
    and query detailed analytics data for specific events. The class inherits from
    `ClientCore`, leveraging its methods for API interactions and authentication.

    :ivar api_key: The API key used for authenticating API requests.
    :type api_key: str
    :ivar region: The geographic region for the target API endpoint (e.g., US, EU).
    :type region: str
    :ivar timeout: Timeout duration for API request connections, in seconds.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def list(self, page: int | None = None) -> BrazeResponse:
        """Fetches a list of events with optional pagination.

        This method interacts with the API endpoint to retrieve a list of events.
        If the `page` parameter is provided, the method will include it in the
        request for paginated results.

        :param page: The page number for paginated results. If None, retrieves
            the first page or un-paginated results.
        :type page: int, optional
        :return: The response object from the API containing the list of events
            and related details.
        :rtype: BrazeResponse
        """

        data = {}

        if page:
            data = {RequestFields.Filter.page: page}

        return self.api_get("events/list", data)

    def analytics(
        self,
        event: str,
        days: int,
        unit: str | None = None,
        end_date: str | None = None,
        app_id: str | None = None,
        segment_id: str | None = None,
    ) -> BrazeResponse:
        """Generates analytics data for a specified custom event over a given time frame.

        This function interacts with the Braze API to retrieve data series for a specified custom event,
        optionally filtered by time unit, end date, associated app, or segment. The function constructs
        a request payload with the provided parameters and fetches the corresponding analytics data.

        :param event: The custom event identifier to retrieve analytics for.
        :type event: str
        :param days: Number of days to include in the data analysis. Represents the duration of
            the data series that will be retrieved.
        :type days: int
        :param unit: Optional time unit to refine the granularity of analytics data (e.g., daily, weekly).
            Defaults to None if not specified.
        :type unit: str, optional
        :param end_date: An optional end date for the data series in string format. If not provided, the
            data will be fetched up to the current date.
        :type end_date: str, optional
        :param app_id: An optional application identifier to filter the analytics data by a specific app.
            Defaults to None if not specified.
        :type app_id: str, optional
        :param segment_id: An optional segment identifier to filter the analytics data by a specific segment.
            Defaults to None if not specified.
        :type segment_id: str, optional
        :return: An instance of BrazeResponse containing the retrieved analytics data.
            This response encapsulates the API's raw response and any metadata.
        :rtype: BrazeResponse
        """

        data = {
            RequestFields.CustomEvent.event: event,
            RequestFields.Export.length: days,
        }

        if unit:
            data.update({RequestFields.Export.unit: unit})

        if end_date:
            data.update({RequestFields.Export.ending_at: end_date})

        if app_id:
            data.update({RequestFields.App.app_id: app_id})

        if segment_id:
            data.update({RequestFields.Segment.segment_id: segment_id})

        return self.api_get("events/data_series", data)


class KPIs(ClientCore):
    """Represents a utility class for fetching KPI-related statistics from the Braze API.

    Provides methods to retrieve various types of key performance indicator data such as daily users,
    active users, and app uninstalls. The class communicates with Braze API endpoints using provided
    parameters like the time range and optional filtering by application ID.

    :ivar api_key: The API key used for authenticating API requests.
    :type api_key: str
    :ivar region: The geographic region for the target API endpoint (e.g., US, EU).
    :type region: str
    :ivar timeout: Timeout duration for API request connections, in seconds.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def daily_users(
        self, days: int, end_date: str | None = None, app_id: str | None = None
    ) -> BrazeResponse:
        """Retrieves daily user statistics for a specified number of days, with optional
        specifications for an ending date and application ID. The method communicates
        with the Braze API and fetches the data series for new users keyed by the provided
        parameters.

        :param days: The number of days for which to retrieve daily user data. Data is
                     computed backwards from the current date or the specified `end_date`.
        :type days: int
        :param end_date: The optional ending date for the data retrieval in the format
                         "YYYY-MM-DD". If not provided, the current date is used.
                         Defaults to None.
        :type end_date: str, optional
        :param app_id: The optional application ID for which the user data is to be
                       fetched. If not provided, the method fetches data without filtering
                       for a specific app. Defaults to None.
        :type app_id: str, optional
        :return: A BrazeResponse object that contains the daily new user data series as
                 retrieved from the Braze platform.
        :rtype: BrazeResponse
        """

        data = {RequestFields.Export.length: days}

        if end_date:
            data.update({RequestFields.Export.ending_at: end_date})

        if app_id:
            data.update({RequestFields.App.app_id: app_id})

        return self.api_get("kpi/new_users/data_series", data)

    def daily_actives(
        self, days: int, end_date: str | None = None, app_id: str | None = None
    ) -> BrazeResponse:
        """Fetches daily active user (DAU) data series from the Braze API.

        This method retrieves the DAU statistics for the specified number of days. Optionally,
        you can specify the end date for the data series, as well as the application ID
        for which the statistics are to be fetched. The response includes detailed
        information regarding daily active users for the requested period.

        :param days: The number of days for which to retrieve DAU statistics.
        :type days: int
        :param end_date: Optional parameter specifying the ending date (in ISO 8601 format)
            for the data series. If not provided, Braze uses the current date as the end date.
        :type end_date: str, optional
        :param app_id: An optional parameter specifying the application ID for which the DAU
            statistics should be fetched. If not provided, DAU data for the default app is retrieved.
        :type app_id: str, optional
        :return: A BrazeResponse object containing the DAU data series for the requested parameters.
        :rtype: BrazeResponse
        """

        data = {RequestFields.Export.length: days}

        if end_date:
            data.update({RequestFields.Export.ending_at: end_date})

        if app_id:
            data.update({RequestFields.App.app_id: app_id})

        return self.api_get("kpi/dau/data_series", data)

    def monthly_actives(
        self, days: int, end_date: str | None = None, app_id: str | None = None
    ) -> BrazeResponse:
        """Fetches a data series of monthly active users (MAU) statistics for the
        specified application and time period.

        This method retrieves monthly active user data based on the provided number of days, an optional end date,
        and an optional application ID. The information is returned as a series of data representing the activity
        of users.

        :param days: The number of days to measure monthly active users, used to define the time span of the data series.
        :type days: int
        :param end_date: The optional ending date for the collected data (format: YYYY-MM-DD).
        :type end_date: str, optional
        :param app_id: The optional application ID for which the metrics will be fetched. If not provided,
        default app ID is used.
        :type app_id: str, optional
        :return: A response containing the data series of monthly active users metrics.
        :rtype: BrazeResponse
        """

        data = {RequestFields.Export.length: days}

        if end_date:
            data.update({RequestFields.Export.ending_at: end_date})

        if app_id:
            data.update({RequestFields.App.app_id: app_id})

        return self.api_get("kpi/mau/data_series", data)

    def app_uninstalls(
        self, days: int, end_date: str | None = None, app_id: str | None = None
    ) -> BrazeResponse:
        """Fetches the uninstallation data series for an application from the Braze API.

        This function retrieves the metrics representing app uninstalls over a specified
        time period. You can specify the number of days, an optional end date to indicate
        the termination of the time range, and an application identifier to filter the
        data for a specific app.

        :param days: The number of days for the data series.
        :param end_date: The optional ending date for the data series in string format.
        :param app_id: The optional application identifier to filter uninstall metrics.
        :return: A BrazeResponse containing uninstall data for the given criteria.
        """

        data = {RequestFields.Export.length: days}

        if end_date:
            data.update({RequestFields.Export.ending_at: end_date})

        if app_id:
            data.update({RequestFields.App.app_id: app_id})

        return self.api_get("kpi/uninstalls/data_series", data)


class Purchases(ClientCore):
    """Provides functionality to interact with the Braze API for purchases data.

    This class is used to retrieve products, revenue, and purchase quantity data
    from the Braze API. It uses inherited methods from ClientCore to perform API
    interactions such as GET requests. The operations are primarily focused on
    fetching time series data for purchases based on various filters and parameters.

    :ivar api_key: API key for authorization with the Braze API.
    :type api_key: str
    :ivar region: The region of the Braze API to target.
    :type region: str
    :ivar timeout: Timeout duration for API requests in seconds.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def list_products(self, page: str | None = None) -> BrazeResponse:
        """Fetches a list of products.

        This method retrieves a list of products from the endpoint 'purchases/product_list'.
        It accepts an optional `page` parameter to specify the page of results to retrieve.

        :param page: Optional; The page number for paginated results.
        :type page: str, optional
        :return: A BrazeResponse object containing the result of the product list request.
        :rtype: BrazeResponse
        """

        data = {}

        if page:
            data = {RequestFields.Filter.page: page}

        return self.api_get("purchases/product_list", data)

    def revenue(
        self,
        days: int,
        end_date: str | None = None,
        unit: str | None = None,
        app_id: str | None = None,
        product: str | None = None,
    ) -> BrazeResponse:
        """Retrieve revenue data over a specified time range and grouping criteria.

        This function fetches the revenue series data for a given number of days,
        with optional parameters for specifying an end date, grouping unit, app ID,
        and product. The results are returned in the form of a BrazeResponse object.

        :param days: The number of days for which revenue data should be retrieved
            (e.g., 7 for the past week). Must be a positive integer.
        :param end_date: (Optional) The end date for the revenue data retrieval,
            specified as a string in YYYY-MM-DD format.
        :param unit: (Optional) The unit for grouping the revenue data, such as
            "daily" or "monthly".
        :param app_id: (Optional) The application ID for which revenue data should
            be retrieved.
        :param product: (Optional) The product identifier to filter revenue data
            by a specific product.
        :return: A BrazeResponse object containing the revenue data for the specified
            parameters.
        """

        data = {RequestFields.Export.length: days}

        if end_date:
            data.update({RequestFields.Export.ending_at: end_date})

        if unit:
            data.update({RequestFields.Export.unit: unit})

        if app_id:
            data.update({RequestFields.App.app_id: app_id})

        if product:
            data.update({RequestFields.Purchase.product: product})

        return self.api_get("purchases/revenue_series", data)

    def quantity(
        self,
        days: int,
        end_date: str | None = None,
        unit: str | None = None,
        app_id: str | None = None,
        product: str | None = None,
    ) -> BrazeResponse:
        """Retrieve a series of purchase quantities within a given time period,
        optionally filtered by date range, unit, app ID, or product.

        :param days: The length of the time period for the data series,
            typically expressed in number of days.
        :param end_date: The end date of the time period for which the
            data series is retrieved, expressed as a string in ISO format. Default is None.
        :param unit: The unit of the purchase for filtering the data.
            Default is None.
        :param app_id: The application ID used to filter the data.
            Default is None.
        :param product: The product identifier for filtering the purchase data.
            Default is None.
        :return: A BrazeResponse object containing the results of the
            purchase quantity data series retrieved through the API.
        """

        data = {RequestFields.Export.length: days}

        if end_date:
            data.update({RequestFields.Export.ending_at: end_date})

        if unit:
            data.update({RequestFields.Export.unit: unit})

        if app_id:
            data.update({RequestFields.App.app_id: app_id})

        if product:
            data.update({RequestFields.Purchase.product: product})

        return self.api_get("purchases/quantity_series", data)


class Segments(ClientCore):
    """Represents the Segments resource for interfacing with the Braze API.

    The Segments class is responsible for performing operations related to Braze
    segments, such as fetching a list of available segments, analyzing segment
    data, and retrieving detailed segment information. It provides methods for
    interacting with the Braze API and formatting the data required for specific
    API endpoints.

    :ivar api_key: The API key used for authentication with the Braze API.
    :type api_key: str
    :ivar region: The region of the Braze instance to connect to.
    :type region: str
    :ivar timeout: The timeout duration for requests made to the Braze API.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def list(self, page: int = 0, sort: str = "desc") -> BrazeResponse:
        """Retrieves a list of segments with optional pagination and sorting parameters.

        The function interacts with an API endpoint to fetch a list of segments. The
        results can be paginated using the `page` parameter and sorted in ascending or
        descending order using the `sort` parameter. The API endpoint accessed is
        'segments/list'.

        :param page: Page number for pagination. Defaults to 0.
        :type page: int
        :param sort: Sorting direction for the results. Accepts 'asc' or 'desc'.
            Defaults to 'desc'.
        :type sort: str
        :return: A BrazeResponse object containing the list of segments retrieved from
            the API.
        :rtype: BrazeResponse
        """

        data = {}

        if page:
            data.update({RequestFields.Filter.page: page})

        if sort:
            data.update({RequestFields.Filter.sort_direction: sort})

        return self.api_get("segments/list", data)

    def analytics(
        self, segment_id: str, days: int, end_date: str | None = None
    ) -> BrazeResponse:
        """Analyzes data related to a specific segment over a specified time period.

        This method queries the Braze API to fetch analytics for a given segment
        ID over a specific number of days, optionally ending on a specified date.
        It raises an exception if the provided number of days is outside the
        permissible range.

        :param segment_id: The unique identifier of the segment for which analytics
            should be fetched.
        :param days: The number of days over which to analyze data for the specified
            segment.
        :param end_date: (Optional) The last date (inclusive) to retrieve analytics
            for. If not provided, the analysis includes the most recent data.
        :return: A response object representing the analytics data for the specified
            segment and time period.
        :raises SegmentExportError: If the number of days is greater than 100 or less
            than 1.
        """

        if days > 100:
            raise SegmentExportError("length of days is greater than max: 100")
        if days < 1:
            raise SegmentExportError("length of days is less than min: 1")

        data = {
            RequestFields.Segment.segment_id: segment_id,
            RequestFields.Export.length: days,
        }

        if end_date:
            data[RequestFields.Export.ending_at] = end_date

        return self.api_get("segments/data_series", data)

    def details(self, segment_id: str) -> BrazeResponse:
        """
        Fetches detailed information for a specific segment by its ID.

        Communicates with the Braze API to retrieve segment details using the
        provided segment ID. The function expects the segment ID as input and
        interacts with the API using a GET request to acquire the relevant
        segment information.

        :param segment_id: The unique identifier of the segment to retrieve details for.
        :type segment_id: str
        :return: A BrazeResponse object containing the details of the requested segment.
        :rtype: BrazeResponse
        """

        data = {RequestFields.Segment.segment_id: segment_id}

        return self.api_get("segments/details", data)


class Sessions(ClientCore):
    """Represents the Sessions API client for retrieving and managing session-related data via Braze.

    The Sessions class provides methods for interacting with application
    session data. It allows querying and filtering sessions based on various
    parameters such as time period, application ID, and specific segments.

    :ivar api_key: The API key used for authenticating requests.
    :type api_key: str
    :ivar region: The region where the requests should be routed.
    :type region: str
    :ivar timeout: The timeout value for API requests.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def app(
        self,
        days: int,
        unit: str | None = None,
        end_date: str | None = None,
        app_id: str | None = None,
        segment_id: str | None = None,
    ) -> BrazeResponse:
        """Retrieves session data based on the given parameters, formatted as a time series.

        This method allows for filter customizations such as specifying a time unit,
        ending date, application ID, or segment ID.

        :param days: The number of days for which the session data is retrieved.
        :type days: int
        :param unit: The unit of time to be used for the data series (e.g.,
            day, week, month). Optional.
        :type unit: str, optional
        :param end_date: The ISO-8601 formatted string representing the end
            date for the data series. Optional.
        :type end_date: str, optional
        :param app_id: The application's unique identifier to filter the
            session data. Optional.
        :type app_id: str, optional
        :param segment_id: The identifier for a specific segment to filter the
            session data. Optional.
        :type segment_id: str, optional
        :return: A BrazeResponse object containing the session data series for
            the given parameters.
        :rtype: BrazeResponse
        """

        data = {RequestFields.Export.length: days}

        if unit:
            data.update({RequestFields.Export.unit: unit})

        if end_date:
            data.update({RequestFields.Export.ending_at: end_date})

        if app_id:
            data.update({RequestFields.App.app_id: app_id})

        if segment_id:
            data.update({RequestFields.Segment.segment_id: segment_id})

        return self.api_get("sessions/data_series", data)


class Users(ClientCore):
    """Handles user-related operations and export functionalities for interacting with the Braze API.

    This class provides methods to export user profiles, individual segments, and global
    control group data. Each method makes API calls to Braze endpoints using the specified
    parameters and optional filters. It is designed for systematic interactions with Braze
    data export services.

    :ivar api_key: API key for authenticating requests to the Braze API.
    :type api_key: str
    :ivar region: The region endpoint for Braze API requests.
    :type region: str
    :ivar timeout: Timeout setting for API requests.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout, **kwargs):
        super().__init__(api_key, region, timeout, **kwargs)

    def profile(
        self,
        external_ids: list[str] | None = None,
        user_aliases: list[dict] | None = None,
        device_id: str | None = None,
        braze_id: str | None = None,
        email_address: str | None = None,
        phone: str | None = None,
        fields_to_export: list[str] | None = None,
    ) -> BrazeResponse:
        """
        Exports user profile data from the Braze system based on specified identifiers
        or filters. At least one identifier (e.g., `external_ids`, `user_aliases`,
        `device_id`, `braze_id`, or `email_address`) must be provided for a request
        to be valid. The method sends a POST request to the Braze API to fetch the
        relevant user profile data.

        :param external_ids: List of external IDs to identify the users.
        :type external_ids: List[str], optional
        :param user_aliases: List of dictionaries containing user alias information.
        :type user_aliases: List[dict], optional
        :param device_id: Device identifier to identify an individual user.
        :type device_id: str, optional
        :param braze_id: Braze-specific identifier for the user.
        :type braze_id: str, optional
        :param email_address: Email address associated with the user profile.
        :type email_address: str, optional
        :param phone: Phone number associated with the user profile.
        :type phone: str, optional
        :param fields_to_export: List of fields to export from the user profile.
        :type fields_to_export: List[str], optional
        :return: A response object encapsulating the results of the API call.
        :rtype: BrazeResponse
        :raises UserExportError: If no identifier is present in the request.
        """

        if any(
            [
                external_ids,
                user_aliases,
                device_id,
                braze_id,
                email_address,
                phone,
            ]
        ):
            data = {}
        else:
            raise MissingIdentifierError(
                "requires one of `external_id`, `email` or `phone`"
            )

        if external_ids:
            data.update({RequestFields.User.external_ids: external_ids})

        if user_aliases:
            data.update({RequestFields.User.user_aliases: user_aliases})

        if device_id:
            data.update({RequestFields.User.device_id: device_id})

        if braze_id:
            data.update({RequestFields.User.braze_id: braze_id})

        if email_address:
            data.update({RequestFields.User.email_address: email_address})

        if phone:
            data.update({RequestFields.User.phone: phone})

        if fields_to_export:
            data.update(
                {RequestFields.Export.fields_to_export: fields_to_export}
            )

        return self.api_post("users/export/ids", data)

    def segment(
        self,
        segment_id: str,
        fields_to_export: list[str],
        callback_endpoint: str | None = None,
        custom_attributes: list[str] | None = None,
        output_format: str | None = None,
    ) -> BrazeResponse:
        """Exports information related to a specified segment's users based on the provided parameters.

        The method allows exporting fields of interest, configuring a callback endpoint,
        including custom attributes, and specifying an output format for the exported data.

        :param segment_id: The unique identifier of the segment whose user data is to be exported.
        :param fields_to_export: A list of user data fields to include in the export. Each field should represent a specific
                                  attribute of the user.
        :param callback_endpoint: A string representing the URL to send the callback notification upon completion of the export.
                                  This parameter is optional.
        :param custom_attributes: A list of custom attribute keys to be included in the export, reflecting additional user data.
                                  This parameter is optional.
        :param output_format: A string specifying the format of the output file. Valid values depend on API documentation. This
                              parameter is optional.
        :return: A BrazeResponse object representing the API's response to the export request.
        """

        data = {
            RequestFields.Segment.segment_id: segment_id,
            RequestFields.Export.fields_to_export: fields_to_export,
        }

        if callback_endpoint:
            data.update(
                {RequestFields.Export.callback_endpoint: callback_endpoint}
            )

        if custom_attributes:
            data.update(
                {
                    RequestFields.Export.custom_attributes_to_export: custom_attributes
                }
            )

        if output_format:
            data.update({RequestFields.Export.output_format: output_format})

        return self.api_post("users/export/segment", data)

    def export_control_group(
        self,
        fields_to_export: list[str],
        callback_endpoint: str | None = None,
        output_format: str | None = None,
    ) -> BrazeResponse:
        """
        Exports data related to the global control group using the provided parameters.
        This method sends a POST request to the specified endpoint with the given fields,
        callback, and output format.

        :param fields_to_export: A list of strings specifying the fields from the global
            control group that need to be exported.
        :type fields_to_export: List[str]
        :param callback_endpoint: The optional URL endpoint to which the export completion
            callback will be sent.
            Defaults to None.
        :type callback_endpoint: str, optional
        :param output_format: The optional parameter that specifies the desired format in
            which the data should be exported (e.g., "csv", "json").
            Defaults to None.
        :type output_format: str, optional
        :return: A BrazeResponse object containing the server's response to the export
            request.
        :rtype: BrazeResponse
        """

        data = {RequestFields.Export.fields_to_export: fields_to_export}

        if callback_endpoint:
            data.update(
                {RequestFields.Export.callback_endpoint: callback_endpoint}
            )

        if output_format:
            data.update({RequestFields.Export.output_format: output_format})

        return self.api_post("users/export/global_control_group", data)
