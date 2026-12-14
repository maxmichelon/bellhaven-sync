"""Tiny read-only client for the Bellhaven CRM API.

Only GET requests live here on purpose: Phase 0 must not write to the CRM.
"""
import os

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://analyst-assessment-production.up.railway.app/api/v1"


def _headers():
    token = os.getenv("CRM_TOKEN")
    if not token:
        raise RuntimeError("CRM_TOKEN is missing. Copy .env.example to .env and fill it in.")
    return {"Authorization": f"Bearer {token}"}


def get(path, params=None):
    """GET one endpoint and return the parsed JSON."""
    response = requests.get(BASE_URL + path, headers=_headers(), params=params, timeout=30)
    response.raise_for_status()
    return response.json()


class CRMClient:
    """The client the executor uses. Writes are OFF unless allow_writes=True is passed explicitly.

    Phase 2 never turns writes on: the executor runs in dry-run and only calls get().
    """

    def __init__(self, allow_writes=False):
        self.allow_writes = allow_writes

    def get(self, path, params=None):
        return get(path, params)

    def _write(self, method, path, body):
        if not self.allow_writes:
            raise RuntimeError(f"Refusing {method} {path}: writes are disabled (allow_writes=False).")
        response = requests.request(method, BASE_URL + path, headers=_headers(), json=body, timeout=30)
        if response.status_code >= 400:
            raise RuntimeError(f"{method} {path} -> HTTP {response.status_code}: {response.text}")
        return response.json()

    def post(self, path, body):
        return self._write("POST", path, body)

    def patch(self, path, body):
        return self._write("PATCH", path, body)


def get_all(path, page_size=100):
    """Page through a list endpoint until a page comes back empty or we reach the total.

    The API returns {"data": [...], "page": n, "page_size": n, "total": n}.
    """
    records = []
    page = 1
    while True:
        body = get(path, params={"page": page, "page_size": page_size})
        batch = body.get("data", [])
        records.extend(batch)
        if not batch or len(records) >= body.get("total", 0):
            break
        page += 1
    return records
