"""Client settings.

Global settings for the Fuse client.
"""


class Region:
    """
    Braze manages a number of different instances for our dashboard and REST endpoints.
    When your account is provisioned you will log in to one of the following URLs.
    Use the correct REST endpoint based on which instance you are provisioned to.
    """

    def __init__(self):
        self.US01 = "https://rest.iad-01.braze.com"
        self.US02 = "https://rest.iad-02.braze.com"
        self.US03 = "https://rest.iad-03.braze.com"
        self.US04 = "https://rest.iad-04.braze.com"
        self.US05 = "https://rest.iad-05.braze.com"
        self.US06 = "https://rest.iad-06.braze.com"
        self.US08 = "https://rest.iad-08.braze.com"
        self.US10 = "https://rest.us-10.braze.com"
        self.EU01 = "https://rest.fra-01.braze.eu"
        self.EU02 = "https://rest.fra-02.braze.eu"
        self.AU01 = "https://rest.au-01.braze.com"
        self.ID01 = "https://rest.id-01.braze.com"

    def map_region(self, region: str) -> str:
        """Maps a region code (e.g. ``"US-01"``) to its REST endpoint URL.

        :param region: A region code, case-insensitive.
        :return: The REST endpoint URL for the region.
        :raises ValueError: If the region code is not recognised. Falling back
            to a default would send the API key and data to the wrong
            datacenter.
        """

        regions = {
            "US-01": self.US01,
            "US-02": self.US02,
            "US-03": self.US03,
            "US-04": self.US04,
            "US-05": self.US05,
            "US-06": self.US06,
            "US-08": self.US08,
            "US-10": self.US10,
            "EU-01": self.EU01,
            "EU-02": self.EU02,
            "AU-01": self.AU01,
            "ID-01": self.ID01,
        }

        url = regions.get(region.upper()) if isinstance(region, str) else None
        if url is None:
            raise ValueError(
                f"unknown region {region!r}, expected one of: "
                f"{', '.join(regions)}"
            )
        return url
