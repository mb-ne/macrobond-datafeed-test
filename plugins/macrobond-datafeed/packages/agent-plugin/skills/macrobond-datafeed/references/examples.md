# Public examples for `macrobond-data-api`

Reviewed against `macrobond/macrobond-api-examples` at commit `5a240e1` (2025-08-19) and `macrobond-data-api` v3.0.4.

- Where the examples are
- Catalogue: Getting series, Metadata and entities, Search, Aligning series, Revisions and vintages,
  In-house series, Database tree, Data feed sync, What no example covers
- Recurring patterns
- Outdated or broken spots

## Where the examples are

- **[macrobond/macrobond-api-examples][repo]** (branch `main`) is the only set of user-facing examples. The library README and the docs site (<https://macrobond.github.io/macrobond-data-api/>) both link to this repo and to nothing else.
- **`macrobond/macrobond-data-api`** has no example folder. `tests/Jupyter/*.ipynb` are internal tests that render `_repr_html_` output against a fake API, so don't send users to them. Some docstrings do contain short inline examples (for `WebClient`, `SubscriptionList`, `get_unified_series` and `metadata_*`), and those appear in the API reference.

Layout of the examples repo. Each notebook has a numeric prefix (`1.x` fetching and metadata, `2.x` search, `3.x` unified series, `4.x` revisions, `5.x` database tree, `6.x` subscriptions):

| Folder | Contents | Who can run it |
|---|---|---|
| `Python Data API - Data+ & Data Feed/` | 11 notebooks | Anyone with API access, through the Web API or the desktop app's COM API. |
| `Python Data API - Data Feed Exclusive/` | 3 notebooks and `subscribing_to_updates.py` | Web API (data feed) accounts only. Uses `WebClient`-only methods. |

The notebooks are committed without saved outputs, so you can't show a user what a cell returns from the repo.

## Catalogue

"Top-level" means `import macrobond_data_api as mda` and calls such as `mda.get_one_series(...)`. These go to whichever client `_get_api()` finds first: a `WebClient` if credentials are stored in the keyring, otherwise a `ComClient` on Windows. "Extras" are packages beyond `macrobond-data-api` itself. Displaying any result object in a notebook needs pandas, because `_repr_html_` uses it.

### Getting series

| Example | What it demonstrates | Client | Extras |
|---|---|---|---|
| [1.2 Fetching a Time Series][n12] | `get_one_series`, `.title`, `.metadata_to_pd_series()`, `.values_to_pd_data_frame()` (`date`/`value` columns), a line chart using `metadata["DisplayUnit"]` | top-level | pandas, matplotlib |
| [1.3 Fetching multiple Time Series][n13] | `get_series` for 24 copper futures, flattened with `json_normalize` and `explode`, then a futures-curve chart. Also `get_many_series([(name, if_modified_since)], include_not_modified=True)` and reading `status_code.name == "NOT_MODIFIED"` | top-level | pandas, matplotlib |

### Metadata and entities

| Example | What it demonstrates | Client | Extras |
|---|---|---|---|
| [1.1 Metadata Navigation][n11] | `get_one_entity`, the convenience properties (`title`, `primary_name` …), `metadata_get_attribute_information("Category")`, `metadata_list_values("Category")`, `metadata_get_value_information(("Source", "src_useia"))`, fetching a Release entity | top-level | pandas (display) |
| [1.4 Release Calendar][n14] | Reads `Release` from each series' metadata, calls `get_entities` on the releases, and builds a watchlist from `NextReleaseEventTime`, `NextReleaseEventReferencePeriod` and `LastReleaseEventTime` | top-level | pandas |

### Search

| Example | What it demonstrates | Client | Extras |
|---|---|---|---|
| [2.1 Basic Search][n21] | `entity_search(entity_types="TimeSeries", must_have_values={"Region": "gb", "category": "inea"})`, `must_have_attributes=["FirstRevisionTimeStamp"]`, `.to_pd_data_frame()` | top-level | pandas |
| [2.2 Filter on a Concept][n22] | Lists Macrobond concepts (`entity_types="RegionKey"`, `RegionKeyType="md"`), then finds the matching series in every country with `must_have_values={"RegionKey": "labor_unemp"}` | top-level | pandas |
| [2.3 Filter with a Keyword][n23] | Free-text `text="Government Securities Auctions"` plus a `Frequency` filter and `include_discontinued=False` | top-level | pandas |
| [2.4 Search with Long Results][n24] | `WebClient().entity_search_multi_filter_long(SearchFilter(...))` (up to 240,000 hits, against 12,000 for `entity_search`), then `mda.get_many_series` over the result | `WebClient` + top-level | pandas |

### Aligning series (unified series)

| Example | What it demonstrates | Client | Extras |
|---|---|---|---|
| [3.1 Aligning multiple Time Series][n31] | `get_unified_series` with `SeriesEntry`, `SeriesFrequency.ANNUAL`, `currency="USD"`, `CalendarMergeMode.AVAILABLE_IN_ALL`, `StartOrEndPoint.data_in_all_series()` and `SeriesMissingValueMethod.NONE`, then an OLS regression | top-level | pandas, statsmodels, scikit-learn |

### Revisions and vintages

| Example | What it demonstrates | Client | Extras |
|---|---|---|---|
| [4.1 Revision History][n41] | `get_revision_info`, `get_observation_history`, `get_nth_release(n, names, include_times_of_change=True)` with `.values_metadata`, `get_vintage_series(time, names)` with `.revision_time_stamp`, `get_all_vintage_series`, and incremental sync with `get_many_series_with_revisions([RevisionHistoryRequest(name, if_modified_since=..., last_revision=...)])`, with the vintages pivoted into a table | top-level | pandas, python-dateutil |
| [4.2 Building Backtesting Dataframe][n42] | For each rebalance date, picks the latest vintage published before that date from `get_all_vintage_series(...).to_pd_data_frame()` | top-level | pandas, python-dateutil |

### In-house series (writing data)

| Example | What it demonstrates | Client | Extras |
|---|---|---|---|
| [1.5 In-house Series][n15] | Smooths a series with numpy, then calls `upload_series(name="ih:mb:com:…", description, category, region, frequency=SeriesFrequency.WEEKLY, values, start_date_or_dates=<tz-aware index>, metadata={"Source": …})`, fetches it back and runs `delete_serie`. **Writes to the company account.** | top-level | pandas, numpy, python-dateutil |

### Database tree

| Example | What it demonstrates | Client | Extras |
|---|---|---|---|
| [5.1 Using the Macrobond Tree Structure][n51] | Low-level session calls: `api.session.series_tree.find_locations(name)` and `get_leaf_series(path)`, where `path` is a `/`-joined list of URL-encoded node titles. The output is flattened with `json_normalize` | `WebClient` | pandas |

### Data feed sync (keeping a local copy up to date)

| Example | What it demonstrates | Client | Extras |
|---|---|---|---|
| [6.1 Update Your Universe][n61] | `api.subscription_list(last_modified, poll_interval=...)` with `.set`, `.poll()`, `.poll_until_no_more_changes()`, `.list`, `.remove` and `.add`, re-fetching changed series with `get_series`. Subscription lists need primary names (`usnaac0169`, not the alias `usgdp`) | `WebClient` | pandas |
| [subscribing_to_updates.py][py61] | The production pattern: `with WebClient() as api`, set the list, then load the initial data with `get_many_series`. A `while True: poll()` loop compares each update time with the stored `last_modified` and saves `subscription_list.last_modified` so polling can resume. `add_and_poll` shows how to extend an existing list | `WebClient` (typed as `WebApi`) | none |

The second half of 1.3 (`get_many_series` with `if_modified_since`) and the last section of 4.1 (`get_many_series_with_revisions`) also show sync without a subscription list.

### What no example covers

No example passes credentials to `WebClient(username, password)` or uses `Scope`, keyring setup (`save_credentials_to_keyring()`), proxies or `ComClient` directly. None uses the data-package methods (`get_data_package_list*`, `DataPackageListPoller`), `upcoming_releases` (web-only; it would replace the manual work in 1.4), `entity_search_multi_filter`, `get_one_nth_release` / `get_one_vintage_series`, or `raise_error` handling. For any of these, use the API reference instead.

## Recurring patterns

**Setup and auth.** No notebook has an auth cell. They `import macrobond_data_api as mda` and rely on credentials already being in the keyring, or on the desktop app being installed (COM fallback on Windows). The web-only notebooks call `WebClient()` with no arguments, which also reads the keyring. They use it either as a context manager (2.4, 5.1, the script) or with `WebClient().open()` without ever closing it (6.1). If credentials are missing, `_get_api()` prints hints to stderr and raises.

**Datetimes are timezone-aware.** Examples pass `datetime(..., tzinfo=tzutc())` or `datetime.now(timezone.utc)`. Uploads need a timezone-aware date index (`index.tz_localize(tzutc())`).

**From result to pandas.** The examples use four approaches:

```python
s = mda.get_one_series("ustrad2120")
df = s.values_to_pd_data_frame()             # columns: date, value
df.index = pd.to_datetime(df["date"])        # 1.5 then drops "date"

mda.entity_search(...).to_pd_data_frame()[["PrimName", "FullDescription", "Frequency"]]
mda.get_unified_series(*names).to_pd_data_frame()   # one "date" column plus one column per series
mda.get_all_vintage_series("gbcpi").to_pd_data_frame()  # "date" plus one column per vintage timestamp
```

For lists of series they flatten `to_dict()` (keys `Name`, `Values`, `Dates`, `metadata.<Attr>`) into long format:

```python
df = pd.json_normalize([x.to_dict() for x in mda.get_series(names)])
long = (df.set_index(["metadata.PrimName"])[["Dates", "Values"]]
          .apply(pd.Series.explode).reset_index())
```

Metadata tables are built with comprehensions such as `x.metadata.get("NextReleaseEventTime")` (1.4).

**Large universes.** `get_many_series([(name, last_modified_or_None), ...])` is a generator that batches requests internally. Prefer it to looping over `get_series` (2.4, 6.1).

**Charting.** The examples use matplotlib (`plt.plot(df["date"], df["value"])`, with `plt.ylabel(s.metadata["DisplayUnit"])`) or `DataFrame.plot()`. None uses plotly or seaborn.

**Errors.** Error handling is omitted in most examples. Where it appears, they check `series.is_error`, `status_code` and `error_message` (`error_text` on `SeriesWithVintages`).

## Outdated or broken spots

Every library call in the examples matches 3.0.4: the function names, keyword arguments, `SearchResultLong.entities`, `VintageSeries.revision_time_stamp`, `Series.values_metadata` and the import paths (`macrobond_data_api.common.types`, `macrobond_data_api.common.enums`, `macrobond_data_api.web`). The problems are in the surrounding code:

- **1.3**: The `get_many_series` request pads `"hg_c1_cl "` to `"hg_c9_cl "` with trailing spaces. Its futures-curve cells hard-code dates from September 2022 and filter with `df2["Dates"] == "2022-09-26T00:00:00"`, which compares timezone-aware `datetime` objects with a string, so the plotted frames are probably empty. Filter with `pd.Timestamp(..., tz="UTC")` instead.
- **2.4**: Builds the DataFrame with `pd.concat` inside a loop, starting from an empty `pd.DataFrame()`. That is quadratic and raises a FutureWarning on pandas 2.1+. Use `pd.DataFrame([s.to_dict() for s in mda.get_many_series(...)])`.
- **5.1**: `import urllib` followed by `urllib.parse.quote` only works if `urllib.parse` has already been imported somewhere else. The path the notebook builds with `treestring()` for `arpric0432` is never used, because `get_leaf_series` is called with a hard-coded US CPI path. Tree paths change over time (the notebook says so itself), so a hard-coded path can break.
- **6.1**: `result != {}` is tested against the iterator from `poll_until_no_more_changes()`, so it is always true. `WebClient().open()` is never closed. The script version is the better reference.
- **4.1**: `if i.status_code:` is always true (`StatusCode` is an `IntEnum` with values 200, 206 and 304), so the "PARTIAL_CONTENT" message prints on every response. The hard-coded 2021 timestamps no longer produce a partial response.
- **3.1**: `StartOrEndPoint(time="2000", mode=None)` works, but `StartOrEndPoint.point_in_time(2000)` is the documented helper. The regression prediction uses hard-coded inputs.
- **1.5**: Uploads to and deletes from the shared company account (`ih:mb:com:`). For experiments, point users to the private account (Macrobond's help pages use `ih:mb:priv:`. The library source only says names "typically start with `ih:mb:`"). The saved kernel is Python 3.9.13, but the library needs 3.10 or later.
- **1.1 / 2.2**: Markdown and code disagree: 1.1's text says `ustrad2129` but the code uses `ustrad2120`, and 2.2's text says `labor_umemp` but the code uses `labor_unemp`. 2.1 uses a lowercase `"category"` key in `must_have_values`. The other examples use `Category`.
- **Desktop app dependency**: Every top-level example falls back to `ComClient`, which needs Windows and the Macrobond desktop app, when the keyring has no web credentials. 2.4, 5.1, 6.1 and the script are web-only and fail without a data feed account.
- I found no Python 2 idioms. The `.format()` strings and `apply(pd.Series.explode)` are old-fashioned but still work.

[repo]: https://github.com/macrobond/macrobond-api-examples
[n11]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/1.1%20-%20Macrobond%20Data%20API%20-%20Metadata%20Navigation.ipynb
[n12]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/1.2%20-%20Macrobond%20Data%20API%20-%20Fetching%20a%20Time%20Series.ipynb
[n13]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/1.3%20-%20Macrobond%20Data%20API%20-%20Fetching%20multiple%20Time%20Series.ipynb
[n14]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/1.4%20-%20Macrobond%20Data%20API%20-%20Entity%20metadata%20-%20Release%20Calendar.ipynb
[n15]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/1.5%20-%20Macrobond%20Data%20API%20-%20In-house%20Series%20-%20Uploading%20and%20Fetching.ipynb
[n21]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/2.1%20-%20Macrobond%20Data%20API%20-%20Basic%20Search.ipynb
[n22]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/2.2%20-%20Macrobond%20Data%20API%20-%20Filter%20on%20a%20Concept.ipynb
[n23]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/2.3%20-%20Macrobond%20Data%20API%20-%20Filter%20with%20a%20Keyword.ipynb
[n24]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%20Feed%20Exclusive/2.4%20-%20Macrobond%20Data%20API%20-%20Search%20with%20Long%20Results.ipynb
[n31]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/3.1%20-%20Macrobond%20Data%20API%20-%20Aligning%20multiple%20Time%20Series.ipynb
[n41]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/4.1%20-%20Macrobond%20Data%20API%20-%20Revision%20History.ipynb
[n42]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%2B%20%26%20Data%20Feed/4.2%20-%20Macrobond%20Data%20API%20-%20Building%20Backtesting%20Dataframe.ipynb
[n51]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%20Feed%20Exclusive/5.1%20-%20Macrobond%20Data%20API%20-%20Using%20the%20Macrobond%20Tree%20Structure.ipynb
[n61]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%20Feed%20Exclusive/6.1%20-%20Macrobond%20Data%20API%20-%20Update%20Your%20Universe.ipynb
[py61]: https://github.com/macrobond/macrobond-api-examples/blob/main/Python%20Data%20API%20-%20Data%20Feed%20Exclusive/subscribing_to_updates.py
