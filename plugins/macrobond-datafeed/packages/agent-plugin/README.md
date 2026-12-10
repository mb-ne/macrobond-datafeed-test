# Macrobond Data Feed for Agent Plugins

Writes and runs Python code that gets Macrobond data with the public
[`macrobond-data-api`](https://pypi.org/project/macrobond-data-api/) package. Use this
package in clients that support the Agent Plugins 1.0 format.

This package holds only the Macrobond Data Feed skill. It connects to no MCP service: the
code runs on your machine and signs in with your own Macrobond API account.

## Requirements

- Python 3.10 or later
- A Macrobond Data+ or Data Feed account with API credentials

## Install

### VS Code

Run **Chat: Install Plugin From Source** and select this directory. For a local
checkout, you can also add its absolute path to `chat.pluginLocations`.

## Look up data

Ask for data directly, for example "find quarterly US GDP", and the agent runs the skill's
bundled script instead of writing code. This needs a local shell and either
[uv](https://docs.astral.sh/uv/) or `macrobond-data-api` installed. The script caches the
access token, never the secret, so repeated questions share one sign-in.

## Run the code it writes

```console
python -m pip install macrobond-data-api pandas
python -c "from macrobond_data_api.util import *; save_credentials_to_keyring()"
```

The second command asks for your API client id and secret once and stores them in the
system keyring.
