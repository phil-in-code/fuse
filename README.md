# Fuse 🔥

---

## Overview

A full-featured SDK and Utilities package for the Braze RESTful API.

## Supported API-Endpoint Groups

- Email Lists and Addresses
- Export
  - Campaigns
  - Canvas
  - Custom Events
  - KPIs
  - Purchases
  - Segments
  - Sessions
  - User Data
- Messages
- Subscription Groups
- Templates (Reporting Only)
- User Data

## Usage

### Basic

```python
from fuse import BrazeClient

braze = BrazeClient(
    "API_KEY HERE",
    region="EU-02",
    timeout=50,
)

res = braze.user.track_email_alias(
    "phil.davies@independent.co.uk", "facebook", "third-party"
)

print("Resquest was valid: " + str(res.is_ok()))
print("HTTP response code: " + str(res.status_code()))
print(res.body())
```

### Utilities Package

```python
from fuse.utils.moment import (
    iso8601_timestamp,
    iso8601_date,
    iso8601_timestamp_from_epoch,
)

timestamp = iso8601_timestamp()
date = iso8601_date("20230622")
epoch = iso8601_timestamp_from_epoch(1687441037)

print(timestamp)
print(date)
print(epoch)
```

### Documentation

The `BrazeClient` has in-built helper functions for displaying (official) Braze documentation:

```python
from fuse import BrazeClient

braze = BrazeClient(
    "API_KEY HERE",
    region="EU-02",
    timeout=50,
)

braze.documentation.export_users()
```
