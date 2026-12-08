# Examples

Runnable scripts showing how to use Fuse. Each one is a small command-line
tool: run it with `--help` to see its commands.

## Setup

Install Fuse (see the [main README](../README.md#installation)), then set:

```sh
export BRAZE_API_KEY="your-rest-api-key"
export BRAZE_REGION="US-01"   # your Braze instance; defaults to EU-02
```

The API key needs permission for the endpoints each script calls.

> [!WARNING]
> Several examples change real data: they update or delete profiles, send
> messages or unsubscribe addresses, and Braze counts data points for
> attribute updates. Use a test workspace.

## Scripts

| Script | Shows | Commands |
| --- | --- | --- |
| [`quickstart.py`](quickstart.py) | Creating a client, calling an endpoint, reading the response | (none) |
| [`user_data.py`](user_data.py) | Tracking attributes, events and purchases; nested custom attributes; batches; aliases; deleting profiles | `track`, `nested`, `batch`, `alias`, `delete` |
| [`send.py`](send.py) | Triggering campaigns and Canvases, with trigger properties and send IDs | `campaign`, `canvas` |
| [`export_users.py`](export_users.py) | Fetching profiles; exporting a segment | `profile`, `segment` |
| [`analytics.py`](analytics.py) | Paging through campaigns; campaign, segment, KPI and revenue data | `campaigns`, `campaign`, `segments`, `kpis`, `revenue` |
| [`email_lists.py`](email_lists.py) | Hard bounces, unsubscribes and subscription groups | `hard-bounces`, `unsubscribes`, `subscription`, `unsubscribe` |
| [`error_handling.py`](error_handling.py) | Validation errors, failed and rejected requests, timeouts, retries and sessions | `validation`, `request`, `config` |

`_common.py` holds the helpers the scripts share: creating a client from the
environment, and printing a response.

## Running

```sh
python examples/quickstart.py
python examples/user_data.py track --external-id user-123
python examples/send.py campaign --campaign-id YOUR_ID --external-id user-123 --property offer=spring
python examples/analytics.py kpis --days 30

# Needs no API key: shows the requests Fuse rejects before sending.
python examples/error_handling.py validation
```
