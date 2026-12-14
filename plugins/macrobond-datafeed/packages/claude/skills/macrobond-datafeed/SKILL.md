---
name: macrobond-datafeed
description: Writes and runs Python code that gets Macrobond data with the public macrobond-data-api package. Use when the user wants a Python script, notebook or pandas code that searches, downloads, aligns, revises or keeps in sync Macrobond series; wants Macrobond series or values looked up with their own Web API (data feed) credentials; or asks how to use macrobond_data_api or WebClient.
license: Proprietary - Macrobond Financial AB (see LICENCE)
compatibility: Needs Python 3.10 or later, network access to the Macrobond Web API and the user's Web API credentials. Looking up data runs a script, so it needs a local shell.
metadata:
  author: Macrobond Financial AB
  version: 0.1.0
  copyright: Copyright 2026 Macrobond Financial AB. All rights reserved.
---

# Macrobond Data Feed

How Macrobond's Python SDK, `macrobond-data-api` (PyPI, 3.0.x, Python 3.10 or later), works
and how to call the Macrobond API correctly through it. Write the code the user asks for;
where they give no instructions, follow ordinary Python best practice. When the user wants
data or an answer rather than code, see [Looking up data](#looking-up-data).

[references/library.md](references/library.md) holds every signature, return type and
exception, checked against the v3.0.4 source. The library's docs site and Macrobond's help
pages are older in places; when they differ, library.md is right.
[references/examples.md](references/examples.md) lists Macrobond's public example notebooks
by task. [sdk/macrobond_data_api/](sdk/macrobond_data_api/) is the SDK
itself, version 3.0.4 unmodified: read it when you need the exact code behind a call, such as
a default, an argument's type or which exception it raises. Web calls are in `web/`, result
types in `common/types/`.

## Install

Code the user keeps installs the SDK from PyPI; never import it from this skill's folder.

```console
python -m pip install macrobond-data-api          # pandas is optional: add it for to_pd_* methods
python -m pip install "macrobond-data-api[extra]" # pandas, matplotlib, statsmodels, scikit-learn
```

## Auth and clients

- **`WebClient`** calls the Macrobond Web API with OAuth client credentials (a client id and
  secret). It needs a Web API (data feed) licence. Use it as a context manager:
  `with WebClient() as api:`; every method below is on `api`.
- **Credentials** live in the OS keyring by default. Store them once with
  `python -c "from macrobond_data_api.util import save_credentials_to_keyring; save_credentials_to_keyring()"`,
  then `WebClient()` reads them. Where there is no keyring (headless Linux, CI), pass them:
  `WebClient(client_id, client_secret)`. The library reads no environment variables itself.
- **Secrets stay out of the conversation.** Never ask the user to paste a client secret into
  the chat, never write one into code or files, and never read or print a token. The user
  stores credentials by running the keyring command above in their own terminal; it prompts
  for the secret.
- **Top-level functions** (`import macrobond_data_api as mda; mda.get_one_series(...)`) pick
  a client once per process: `WebClient` if the keyring has credentials, otherwise
  `ComClient`, which talks to the Macrobond desktop app on Windows (Data+ users). To be
  sure of the Web API, use `WebClient` directly.
- "invalid client credentials" usually means the account has no Web API licence.
- Open one `WebClient` per process and reuse it; repeated logins raise
  `AuthTooManyRequestsException`.
- Scopes are optional. Pass them as strings (`"macrobond_web_api.read_mb"`); `Scope` enum
  members are sent as `"Scope.READ_MB"` and fail.

## Looking up data

When the user wants data rather than code ("find US GDP", "what was Swedish CPI last
month?"), run the bundled script [scripts/macrobond.py](scripts/macrobond.py) instead of writing
new code. Run it with `uv run <this skill's folder>/scripts/macrobond.py <command>`. It uses the
bundled SDK; uv installs the SDK's dependencies (`requests`, `keyring`, `ijson`) on first use.
Without uv, `python -m pip install requests keyring ijson` and run it with `python`. Each command prints
one JSON object; a failure prints `{"error": "..."}` and exits with 1.

| To | Command |
|---|---|
| Search | `search "gross domestic product" --filter Region=us --filter Frequency=quarterly` (`--limit 20`, `--discontinued`) |
| Fetch values | `series usgdp secpi` prints description, frequency, unit, first and last date and the last 12 observations (`--tail N`); `--csv out.csv` writes every observation as name, date, value |
| Fetch metadata only | `entity usgdp` |
| List valid filter values | `values Region` |
| Anything else | Write a Python file that uses `api`, an open `WebApi`, and run `run that_file.py`; it can import `macrobond_data_api` (the bundled copy) |
| Forget the cached token | `logout` |

- Search when the user names a concept rather than a series. Repeat `--filter` for several
  values of one attribute.
- For long series, use `--csv` and work from the file rather than printing every value.
- **Login and token.** The script reads `MACROBOND_CLIENT_ID` and `MACROBOND_CLIENT_SECRET` if
  both are set, otherwise the keyring. It caches the access token, never the secret, in
  `macrobond/token.json` under `%LOCALAPPDATA%` (elsewhere `$XDG_CACHE_HOME` or `~/.cache`),
  readable by the user only, and reuses it until it expires. Every command, `run` included,
  therefore shares one login. Without the cache each run would log in again, and frequent
  logins fail with `AuthTooManyRequestsException`. The cache holds one account; switching
  accounts logs in again.
- If it reports missing credentials, ask the user to store them as in
  [Auth and clients](#auth-and-clients). If it reports too many logins, wait the number of
  seconds it gives.

## Which call for what

| To | Call | library.md section |
|---|---|---|
| Fetch one or a few series | `get_one_series(name)`, `get_series([names])` | Series and entities |
| Fetch many series | `get_many_series([names])`, a generator, 200 per request | Series and entities |
| Fetch metadata only | `get_one_entity(name)`, `get_entities([names])` | Series and entities |
| Align series to one frequency, calendar or currency | `get_unified_series(*names_or_SeriesEntry, ...)` | Series and entities |
| Search | `entity_search(text=..., must_have_values={...})`; `entity_search_multi_filter`; web-only `entity_search_multi_filter_long` for over 12,000 hits | Search |
| Look up valid metadata values | `metadata_list_values(attr)`, `metadata_get_attribute_information(...)` | Metadata |
| Revisions and vintages | `get_revision_info`, `get_vintage_series`, `get_nth_release`, `get_all_vintage_series`, `get_observation_history` | Revisions and vintages |
| Keep a local copy in sync | `get_many_series` with `if_modified_since`, `get_many_series_with_revisions`; web-only `get_data_package_list_chunked`, `subscription_list` | Data feed and sync |
| Upcoming releases | web-only `upcoming_releases(release_names)` | Releases |
| Upload or delete in-house series | `upload_series(...)`, `delete_serie(name)` | In-house series |
| Browse the database tree | `api.session.series_tree` | Low-level session |

## Behaviour to know

- `get_series` and `get_entities` take a list. A bare string is split into one-letter
  names. `get_revision_info`, `get_observation_history` and the `metadata_*` functions take
  varargs instead.
- The time or `nth` argument comes first: `get_one_vintage_series(time, name)`,
  `get_nth_release(nth, names)`.
- `get_series` sends every name in one GET URL (2,000-character limit). `get_many_series`
  posts in batches, skips unchanged series and raises no per-series errors: check
  `s.is_error` on each item and match results by `s.name`.
- Failed names raise `GetEntitiesError` unless `raise_error=False`; then check
  `.is_error` and `.error_message`.
- `Series` has `values`, `dates` and `values_to_pd_data_frame()` (columns `date`, `value`),
  and no `to_pd_series()`. Missing values are `None`; observation dates are naive
  midnight datetimes.
- `UnifiedSeriesList.is_error` is inverted; use `get_errors()`.
- `get_unified_series` defaults `weekdays` to the full week on `WebClient` and to Monday to
  Friday in the top-level function.
- Datetimes passed to the API (vintage times, `if_modified_since`, upload dates) should be
  timezone-aware.
- The server allows about 100 requests per 10 seconds and returns HTTP 429 with
  `Retry-After` beyond that. The library retries only a 401.
- `DataPackageListPoller` is unfinished; loop over `get_data_package_list_chunked` instead.
- In-house names start with `ih:mb:priv:` for the user's own account and `ih:mb:com:` for
  the company account.
