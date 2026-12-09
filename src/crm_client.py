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
