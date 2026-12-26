#!/usr/bin/env python3
"""Seed a small ShopSphere catalogue through the existing FastAPI endpoints.

Run from anywhere with Python 3.10+ while the backend and PostgreSQL are running:
    python seed_shopsphere_products.py

The script asks for an existing ShopSphere account and password. It does not
store credentials, bypass the API, or create duplicate products by name.
"""

from __future__ import annotations

import getpass
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:8000/api/v1"

PRODUCTS = [
    {
        "name": "Wireless Bluetooth Headphones",
        "description": "Over-ear wireless headphones with cushioned ear cups and clear everyday audio.",
        "price": "2499.00",
        "stock": 25,
    },
    {
        "name": "Wireless Optical Mouse",
        "description": "Ergonomic wireless mouse for work, study, and everyday browsing.",
        "price": "699.00",
        "stock": 40,
    },
    {
        "name": "Mechanical Gaming Keyboard",
        "description": "Compact mechanical keyboard with tactile keys for typing and gaming.",
        "price": "3299.00",
        "stock": 18,
    },
    {
        "name": "Smart Fitness Watch",
        "description": "Smart watch with activity tracking, notifications, and a bright display.",
        "price": "2199.00",
        "stock": 22,
    },
    {
        "name": "Portable Bluetooth Speaker",
        "description": "Portable Bluetooth speaker for music at home or on the go.",
        "price": "1599.00",
        "stock": 16,
    },
    {
        "name": "USB-C Multiport Hub",
        "description": "Multiport USB-C hub for connecting essential accessories to compatible laptops.",
        "price": "1299.00",
        "stock": 30,
    },
    {
        "name": "1080p Web Camera",
        "description": "Full HD webcam for video calls, online classes, and remote meetings.",
        "price": "1899.00",
        "stock": 14,
    },
    {
        "name": "Laptop Stand",
        "description": "Adjustable desk stand designed to raise a laptop for a more comfortable workspace.",
        "price": "999.00",
        "stock": 28,
    },
    {
        "name": "Gaming Controller",
        "description": "Comfortable game controller for supported PC and compatible gaming devices.",
        "price": "1799.00",
        "stock": 12,
    },
    {
        "name": "Fast Charge Power Bank",
        "description": "Portable power bank for charging compatible phones and accessories while travelling.",
        "price": "1499.00",
        "stock": 20,
    },
    {
        "name": "Smartphone Tripod",
        "description": "Lightweight adjustable tripod for smartphone photography and video recording.",
        "price": "799.00",
        "stock": 17,
    },
    {
        "name": "Laptop Backpack",
        "description": "Everyday backpack with a padded laptop compartment and organised storage.",
        "price": "1999.00",
        "stock": 15,
    },
]


def request_json(path: str, *, method: str = "GET", payload=None, token=None):
    headers = {"Accept": "application/json"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(
        f"{BASE_URL}{path}",
        data=data,
        headers=headers,
        method=method,
    )

    try:
        with urlopen(request, timeout=10) as response:
            raw = response.read().decode("utf-8")
            return response.status, json.loads(raw) if raw else None
    except HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(raw)
        except json.JSONDecodeError:
            detail = raw
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(
            f"Cannot reach {BASE_URL}. Check that Docker/PostgreSQL and FastAPI are running. ({exc.reason})"
        ) from exc


def main() -> int:
    print("ShopSphere catalogue seeder")
    print(f"API: {BASE_URL}")
    print("Use an existing ShopSphere account that can create products.\n")

    email = input("Account email: ").strip()
    password = getpass.getpass("Account password: ")
    if not email or not password:
        print("Email and password are required.", file=sys.stderr)
        return 1

    try:
        status, login = request_json(
            "/auth/login",
            method="POST",
            payload={"email": email, "password": password},
        )
        token = login.get("access_token") if isinstance(login, dict) else None
        if status != 200 or not token:
            print("Login response did not contain an access token.", file=sys.stderr)
            return 1

        _, existing = request_json("/products/?skip=0&limit=100")
        existing_names = {
            str(product.get("name", "")).strip().casefold()
            for product in existing
            if isinstance(product, dict)
        }

        created = 0
        skipped = 0
        failed = 0

        for product in PRODUCTS:
            if product["name"].casefold() in existing_names:
                print(f"SKIP   {product['name']} (already exists)")
                skipped += 1
                continue

            try:
                _, result = request_json(
                    "/products/",
                    method="POST",
                    payload=product,
                    token=token,
                )
                print(
                    f"ADDED  {result.get('name', product['name'])} "
                    f"| ₹{product['price']} | stock {product['stock']}"
                )
                created += 1
            except RuntimeError as exc:
                print(f"FAILED {product['name']}: {exc}", file=sys.stderr)
                failed += 1

        print("\nSeeding summary")
        print(f"Created: {created}")
        print(f"Skipped: {skipped}")
        print(f"Failed:  {failed}")
        print("Refresh the ShopSphere homepage to see the catalogue.")
        return 1 if failed else 0

    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
