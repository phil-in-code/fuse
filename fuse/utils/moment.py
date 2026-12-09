"""Utilities: date and time.

Utils for working with date and time values.
"""

from datetime import UTC, datetime, timedelta


def iso8601_timestamp() -> str:
    """Generates an ISO 8601 formatted timestamp.

    This function generates the current datetime in ISO 8601 format, including
    timezone information. The microseconds part is excluded to ensure compatibility
    and standardized formatting (in Braze).

    :return: The current datetime formatted as an ISO 8601 string with timezone
        information and no microseconds.
    :rtype: str
    """

    return datetime.now().astimezone().replace(microsecond=0).isoformat()


def iso8601_date(date: str, fmt="%Y%m%d") -> str:
    """Converts a date string from a specified format to its ISO 8601 string
    representation.

    This function takes a date string and parses it using the provided format. The
    parsed date is then returned in ISO 8601 format.

    :param date: The date string to be converted.
    :param fmt: The format of the input date string. Defaults to '%Y%m%d'.
    :return: The ISO 8601 string representation of the input date.
    """

    # Only the calendar date is used, so a naive datetime is fine here.
    dt = datetime.strptime(date, fmt).date()  # noqa: DTZ007

    return dt.isoformat()


def iso8601_date_days_ago(date: str, fmt="%Y%m%d") -> str:
    """Converts a date string of a given format to an ISO 8601 formatted date string
    representing the date one day prior.

    This function takes a string representation of a date and a specified format
    and calculates the date one day before the input date. It then returns the
    resulting date as a string in ISO 8601 format.

    :param date: The date input as a string in the format specified by `fmt`.
    :param fmt: An optional string representing the format of the input date.
    :return: A string representing the ISO 8601 formatted date of one day prior.
    """

    # Only the calendar date is used, so a naive datetime is fine here.
    dt = datetime.strptime(date, fmt).date()  # noqa: DTZ007
    dt = dt - timedelta(days=1)

    return dt.isoformat()


def iso8601_timestamp_days_ago(days_ago: int) -> str:
    """Generate an ISO 8601 formatted timestamp for a specified number of days ago.

    This function calculates the date and time a certain number of days
    in the past from the current moment and returns it as a string in
    ISO 8601 format. The timestamp is timezone-aware, with the local
    timezone applied.

    :param days_ago: Number of days to subtract from the current date
                     to calculate the desired timestamp.
    :type days_ago: int
    :return: An ISO 8601 formatted timestamp string representing the
             calculated date and time a specified number of days ago.
    :rtype: str
    """

    return (
        (datetime.now(UTC) - timedelta(days=days_ago))
        .astimezone()
        .replace(microsecond=0)
        .isoformat()
    )


def iso8601_timestamp_from_epoch(dt: int | str) -> str:
    """Converts a Unix epoch time to an ISO 8601 formatted timestamp.

    This function takes a Unix epoch time (expressed as the number of seconds since
    January 1, 1970) and converts it to a string representation in ISO 8601 format.
    The resulting string includes timezone information and excludes microseconds.

    :param dt: A Unix epoch time in seconds, as an integer or numeric string.
    :type dt: int | str
    :return: An ISO 8601 formatted timestamp string corresponding to the input epoch time.
    :rtype: str
    """

    return (
        datetime.fromtimestamp(int(dt))
        .astimezone()
        .replace(microsecond=0)
        .isoformat()
    )
