# Macrobond Data Feed for Codex

Writes and runs Python code that gets Macrobond data with the public
[`macrobond-data-api`](https://pypi.org/project/macrobond-data-api/) package. Use this
package in ChatGPT and Codex.

This package holds only the Macrobond Data Feed skill. It connects to no MCP service: the
code runs on your machine and signs in with your own Macrobond API account.

## Requirements

- Python 3.10 or later
- A Macrobond Data+ or Data Feed account with API credentials

## Install

In the ChatGPT desktop app, open **Settings** and select **Plugins**. Select **Add**,
then **Add a marketplace**, and enter `https://github.com/macrobond-platform/macrobond-plugins`
as the **Source**. Then open **Plugins** in the sidebar, select the **Personal** tab, and
select **+** next to **Macrobond Data Feed**. Use it in **Work** or **Codex**.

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
