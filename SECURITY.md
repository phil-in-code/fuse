# Security Policy

Fuse handles Braze REST API keys and sends user data, including personal data, to Braze. This page
covers how to report a vulnerability in Fuse and how to use it safely.

## Supported versions

Fuse is published to [PyPI](https://pypi.org/project/braze-fuse/) as `braze-fuse`. Security
fixes go to `main` and are released as a new patch version (see [CHANGELOG.md](CHANGELOG.md)), so upgrade to the
latest release.

| Version | Supported |
| --- | --- |
| The latest release (`v*` tag) and `main` | ✅ |
| Older releases and commits | ❌ |

## Reporting a vulnerability

**Don't open a public issue or pull request.** Contact the maintainer,
[phil-in-code](https://github.com/phil-in-code), privately on GitHub.

Include:

- what the problem is and what an attacker could do with it;
- the Fuse version or commit, Python version and `requests`/`urllib3` versions;
- steps or code to reproduce it, using placeholder API keys and test data;
- any fix or mitigation you suggest.

Never send real API keys, user IDs, email addresses or other customer data in a report. Rotate any
key you think may have been exposed.

The maintainer will acknowledge your report, investigate, and keep you updated. Once a fix is
merged, you'll be credited in its pull request unless you'd rather not be.

## Scope

In scope: problems in this SDK, for example:

- an API key exposed in logs, exceptions, reprs or error messages;
- requests sent to a host other than the configured Braze instance, or over plain HTTP;
- TLS certificate verification disabled or bypassed by Fuse;
- request data that can alter the endpoint path or inject headers;
- retries that can repeat a non-idempotent request, such as sending a message twice;
- a vulnerability in a dependency that Fuse's use of it makes exploitable.

Out of scope:

- **Vulnerabilities in Braze itself.** Report them to Braze at `security@braze.com` or through
  its [HackerOne programme](https://hackerone.com/braze_inc).
- Problems caused by the application using Fuse, such as committing its API key or logging
  exported user data.
- A `requests.Session` passed in through `session=` with unsafe settings, such as
  `verify=False`.

## Using Fuse safely

- **Keep API keys out of code.** Load them from the environment or a secrets manager, as the
  [examples](examples) do with `BRAZE_API_KEY`, and never commit them.
- **Give each key only the permissions it needs.** Braze REST API keys are scoped to endpoints:
  a key for exports doesn't need `users.delete` or messaging permissions.
- **Restrict keys by IP** with Braze's IP allowlisting where your infrastructure allows it.
- **Treat responses as personal data.** User exports and many other responses contain names,
  email addresses and phone numbers; don't log them or write them anywhere less protected than
  their source.
- **Keep the default session**, or make sure your own `session=` keeps TLS verification on. Fuse
  sends every request over HTTPS to the Braze instance for the `region` you choose and refuses
  an unknown region rather than guessing.
- **Keep `requests` and `urllib3` up to date** to pick up their security fixes.
