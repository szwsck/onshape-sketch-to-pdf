import os
import sys
import requests

access_key = os.environ.get("ONSHAPE_ACCESS_KEY")
secret_key = os.environ.get("ONSHAPE_SECRET_KEY")

if not access_key or not secret_key:
    print("WARNING: OnShape API credentials not found.", file=sys.stderr)
    print("Please set ONSHAPE_ACCESS_KEY and ONSHAPE_SECRET_KEY environment variables.", file=sys.stderr)
    sys.exit(1)

AUTH = access_key, secret_key


def _log_failed_request(response: requests.Response):
    print(f"Request to {response.request.url} failed", file=sys.stderr)
    print(f"Request headers: {response.request.headers}", file=sys.stderr)
    print(f"Request body: {response.request.body}", file=sys.stderr)
    print(f"Response headers: {response.headers}", file=sys.stderr)
    print(f"Response code: {response.status_code}", file=sys.stderr)
    print(f"Response body: {response.text}", file=sys.stderr)


def _get_json(path: str) -> dict:
    response = requests.get(f"https://cad.onshape.com/api/v12{path}", auth=AUTH)
    if response.status_code not in range(200, 300):
        _log_failed_request(response)
        sys.exit(1)
    else:
        return response.json()


def _get_blob(path: str) -> bytes:
    response = requests.get(f"https://cad.onshape.com/api/v12{path}", auth=AUTH)
    if response.status_code not in range(200, 300):
        _log_failed_request(response)
        raise Exception
    else:
        return response.content


def _post(path: str, payload: dict) -> dict:
    response = requests.post(f"https://cad.onshape.com/api/v12{path}", json=payload, auth=AUTH)
    if response.status_code not in range(200, 300):
        _log_failed_request(response)
        raise Exception
    else:
        return response.json()


def _delete(path: str):
    response = requests.delete(f"https://cad.onshape.com/api/v12{path}", auth=AUTH)
    if response.status_code not in range(200, 300):
        _log_failed_request(response)
        raise Exception
