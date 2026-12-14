# /// script
# requires-python = ">=3.10"
# dependencies = ["requests>=2.32.5", "keyring>=25.6.0", "ijson>=3.3.0"]
# ///
# Looks up Macrobond data through the Web API and prints JSON. Credentials come from
# MACROBOND_CLIENT_ID and MACROBOND_CLIENT_SECRET, else from the keyring. The access token
# (never the secret) is cached in the user's cache folder until it expires, so runs reuse one
# login. ../sdk/ holds macrobond-data-api 3.0.4 unmodified from its PyPI wheel; the dependencies
# above are its own. The token cache reaches into the SDK's private _AuthClient, so check it
# when replacing sdk/macrobond_data_api with a newer wheel's.

import argparse
import csv
import hashlib
import json
import os
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sdk"))

from macrobond_data_api.web import AuthInvalidCredentialsException, AuthTooManyRequestsException, WebClient
from macrobond_data_api.web.web_client import KeyringException

SEARCH_FIELDS = ("PrimName", "FullDescription", "Frequency", "Region", "Source", "DisplayUnit")
CACHE_FILE = (
    Path(os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    / "macrobond"
    / "token.json"
)


def fail(message, code=1):
    print(json.dumps({"error": message}))
    sys.exit(code)


def client():
    client_id, secret = os.environ.get("MACROBOND_CLIENT_ID"), os.environ.get("MACROBOND_CLIENT_SECRET")
    return WebClient(client_id, secret) if client_id and secret else WebClient()


def cached_token(web_client):
    auth = web_client._WebClient__session._auth_client
    key = hashlib.sha256(f"{auth._username}:{auth.scope}:{auth.authorization_url}".encode()).hexdigest()
    return auth._cache._get(), key


def load_token(web_client):
    try:
        item, key = cached_token(web_client)
        saved = json.loads(CACHE_FILE.read_text()).get(key, {})
        item.access_token, item.expires_at = saved.get("access_token"), saved.get("expires_at")
    except (AttributeError, OSError, ValueError):
        pass


def save_token(web_client):
    try:
        item, key = cached_token(web_client)
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(CACHE_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump({key: {"access_token": item.access_token, "expires_at": item.expires_at}}, f)
    except (AttributeError, OSError):
        pass


def search(api, args):
    filters = {}
    for pair in args.filter:
        attribute, _, value = pair.partition("=")
        filters.setdefault(attribute, []).append(value)
    filters = {k: v[0] if len(v) == 1 else v for k, v in filters.items()}
    result = api.entity_search(text=args.text, must_have_values=filters, include_discontinued=args.discontinued)
    hits = [{k: e[k] for k in SEARCH_FIELDS if k in e} for e in result.entities[: args.limit]]
    return {"count": len(result.entities), "truncated": result.is_truncated, "entities": hits}


def series(api, args):
    found, errors, rows = [], {}, []
    for s in api.get_series(args.names, raise_error=False):
        if s.is_error:
            errors[s.name] = s.error_message
            continue
        observations = [(d.date().isoformat(), v) for d, v in zip(s.dates, s.values)]
        rows += [(s.name, d, v) for d, v in observations]
        found.append(
            {
                "name": s.name,
                "description": s.metadata.get("FullDescription"),
                "frequency": s.metadata.get("Frequency"),
                "unit": s.metadata.get("DisplayUnit"),
                "observations": len(observations),
                "first": observations[0][0] if observations else None,
                "last": observations[-1][0] if observations else None,
                "tail": observations[-args.tail :] if args.tail else [],
            }
        )
    result = {"series": found, "errors": errors}
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            csv.writer(f).writerows([("name", "date", "value"), *rows])
        result["csv"] = str(Path(args.csv).resolve())
    return result


def entity(api, args):
    entities = api.get_entities(args.names, raise_error=False)
    return {e.name: ({"error": e.error_message} if e.is_error else dict(e.metadata)) for e in entities}


def values(api, args):
    items = list(api.metadata_list_values(args.attribute))
    return {
        "count": len(items),
        "values": [{"value": i.value, "description": i.description} for i in items[: args.limit]],
    }


def run(api, args):
    runpy.run_path(args.file, init_globals={"api": api}, run_name="__main__")


def parse(argv):
    parser = argparse.ArgumentParser(prog="macrobond.py")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("search", help="search for series")
    p.add_argument("text", nargs="?")
    p.add_argument("--filter", action="append", default=[], metavar="ATTRIBUTE=VALUE")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--discontinued", action="store_true")
    p.set_defaults(handler=search)
    p = commands.add_parser("series", help="fetch series values")
    p.add_argument("names", nargs="+")
    p.add_argument("--tail", type=int, default=12)
    p.add_argument("--csv")
    p.set_defaults(handler=series)
    p = commands.add_parser("entity", help="fetch metadata only")
    p.add_argument("names", nargs="+")
    p.set_defaults(handler=entity)
    p = commands.add_parser("values", help="list the valid values of a metadata attribute")
    p.add_argument("attribute")
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(handler=values)
    p = commands.add_parser("run", help="run a Python file with an open WebApi as `api`")
    p.add_argument("file")
    p.set_defaults(handler=run)
    commands.add_parser("logout", help="delete the cached access token")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse(argv)
    if args.command == "logout":
        CACHE_FILE.unlink(missing_ok=True)
        print(json.dumps({"logged_out": True}))
        return
    try:
        web_client = client()
    except KeyringException:
        fail(
            "No Macrobond credentials. Ask the user to run this in their own terminal, which prompts "
            "for the client id and secret: python -c \"from macrobond_data_api.util import "
            "save_credentials_to_keyring; save_credentials_to_keyring()\""
        )
    load_token(web_client)
    try:
        with web_client as api:
            try:
                result = args.handler(api, args)
            finally:
                save_token(web_client)
    except AuthInvalidCredentialsException:
        fail("Invalid client credentials: wrong id or secret, or the account has no Web API licence.")
    except AuthTooManyRequestsException as e:
        fail(f"Too many logins. Wait {e.retry_after} seconds before the next call.")
    if result is not None:
        print(json.dumps(result, default=str, ensure_ascii=False))


if __name__ == "__main__":
    main()
