""" Client settings.

Global settings for the Fuse client.
"""


class Region:
    """
    Braze manages a number of different instances for our dashboard and REST endpoints.
    When your account is provisioned you will log in to one of the following URLs.
    Use the correct REST endpoint based on which instance you are provisioned to.
    """
    def __init__(self):
        self.US01 = 'https://rest.iad-01.braze.com'
        self.US02 = 'https://rest.iad-02.braze.com'
        self.US03 = 'https://rest.iad-03.braze.com'
        self.US04 = 'https://rest.iad-04.braze.com'
        self.US05 = 'https://rest.iad-05.braze.com'
        self.US06 = 'https://rest.iad-06.braze.com'
        self.US08 = 'https://rest.iad-08.braze.com'
        self.US10 = 'https://rest.us-10.braze.comm'
        self.EU01 = 'https://rest.fra-01.braze.eu'
        self.EU02 = 'https://rest.fra-02.braze.eu'
        self.AU01 = 'https://rest.au-01.braze.com'
        self.ID01 = 'https://rest.id-01.braze.com'

    def map_region(self, region: str) -> str:
        """ Maps a given region code to a corresponding attribute value from the object.

        If no match is found, defaults to selecting the value tied to the attribute `EU02` (datacenter).

        :param region: A string representing the region code.
        :return: The value of the attribute that corresponds to the given region code.
        """

        if region.upper() == 'US-01':
            select = self.US01
        elif region.upper() == 'US-02':
            select = self.US02
        elif region.upper() == 'US-03':
            select = self.US03
        elif region.upper() == 'US-04':
            select = self.US04
        elif region.upper() == 'US-05':
            select = self.US05
        elif region.upper() == 'US-06':
            select = self.US06
        elif region.upper() == 'US-08':
            select = self.US08
        elif region.upper() == 'US-10':
            select = self.US10
        elif region.upper() == 'EU-01':
            select = self.EU01
        elif region.upper() == 'EU-02':
            select = self.EU02
        elif region.upper() == 'AU-01':
            select = self.AU01
        elif region.upper() == 'ID-01':
            select = self.ID01
        else:
            select = self.EU02

        return select
