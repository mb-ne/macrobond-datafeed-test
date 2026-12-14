# Macrobond Data Feed (test build)

A test build of the **Macrobond Data Feed** plugin, built from commit `4020bf62`.
It is not a release; the version stays `0.0.0`.

The plugin holds only a skill, with no MCP service. It helps the assistant write Python code that gets
Macrobond data with the public [`macrobond-data-api`](https://pypi.org/project/macrobond-data-api/) package,
and looks up data by running a bundled script. Both run on your machine with your own Macrobond Web API
credentials.

## Install in Claude Code

```text
claude plugin marketplace add mb-ne/macrobond-datafeed-test
claude plugin install macrobond-datafeed@macrobond-datafeed-test
```

Other clients: the packages are in [`plugins/macrobond-datafeed/packages`](plugins/macrobond-datafeed/packages),
and each client's marketplace file lists only this plugin.

## Credentials

Store your Web API client id and secret once, in your own terminal:

```console
python -m pip install macrobond-data-api
python -c "from macrobond_data_api.util import save_credentials_to_keyring; save_credentials_to_keyring()"
```

Looking up data needs a local shell. The plugin bundles the SDK; [uv](https://docs.astral.sh/uv/) installs its dependencies on first use, or run `python -m pip install requests keyring ijson`.

## Licence

See [LICENCE](LICENCE).
