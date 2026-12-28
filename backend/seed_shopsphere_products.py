#!/usr/bin/env python3

import getpass
import json
import sys
import os

from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE_URL = os.getenv(
    "SHOPSPHERE_API_URL",
    "http://127.0.0.1:8000/api/v1"
).rstrip("/")

PRODUCTS = [
    {
        "name": "Wireless Bluetooth Headphones",
        "description": "Over-ear wireless headphones with cushioned ear cups and clear everyday audio.",
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=800&q=85",
        "price": "2499.00",
        "stock": 25,
    },
    {
        "name": "Wireless Optical Mouse",
        "description": "Ergonomic wireless mouse for work, study, and everyday browsing.",
        "image_url": "https://images.unsplash.com/photo-1527814050087-3793815479db?auto=format&fit=crop&w=800&q=85",
        "price": "699.00",
        "stock": 40,
    },
    {
        "name": "Mechanical Gaming Keyboard",
        "description": "Compact mechanical keyboard with tactile keys for typing and gaming.",
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=800&q=85",
        "price": "3299.00",
        "stock": 18,
    },
    {
        "name": "Smart Fitness Watch",
        "description": "Smart watch with activity tracking, notifications, and a bright display.",
        "image_url": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=800&q=85",
        "price": "2199.00",
        "stock": 22,
    },
    {
        "name": "Portable Bluetooth Speaker",
        "description": "Portable Bluetooth speaker for music at home or on the go.",
        "image_url": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=800&q=85",
        "price": "1599.00",
        "stock": 16,
    },
    {
        "name": "USB-C Multiport Hub",
        "description": "Multiport USB-C hub for connecting essential accessories to compatible laptops.",
        "image_url": "https://images.unsplash.com/photo-1625842268584-8f3296236761?auto=format&fit=crop&w=800&q=85",
        "price": "1299.00",
        "stock": 30,
    },
    {
        "name": "1080p Web Camera",
        "description": "Full HD webcam for video calls, online classes, and remote meetings.",
        "image_url": "https://images.unsplash.com/photo-1587825140708-dfaf72ae4b04?auto=format&fit=crop&w=800&q=85",
        "price": "1899.00",
        "stock": 14,
    },
    {
        "name": "Laptop Stand",
        "description": "Adjustable desk stand designed to raise a laptop for a more comfortable workspace.",
        "image_url": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?auto=format&fit=crop&w=800&q=85",
        "price": "999.00",
        "stock": 28,
    },
    {
        "name": "Gaming Controller",
        "description": "Comfortable game controller for supported PC and compatible gaming devices.",
        "image_url": "https://images.unsplash.com/photo-1592840496694-26d035b52b48?auto=format&fit=crop&w=800&q=85",
        "price": "1799.00",
        "stock": 12,
    },
    {
        "name": "Fast Charge Power Bank",
        "description": "Portable power bank for charging compatible phones and accessories while travelling.",
        "image_url": "https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?auto=format&fit=crop&w=800&q=85",
        "price": "1499.00",
        "stock": 20,
    },
    {
        "name": "Smartphone Tripod",
        "description": "Lightweight adjustable tripod for smartphone photography and video recording.",
        "image_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=800&q=85",
        "price": "799.00",
        "stock": 17,
    },
    {
        "name": "Laptop Backpack",
        "description": "Everyday backpack with a padded laptop compartment and organised storage.",
        "image_url": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=800&q=85",
        "price": "1999.00",
        "stock": 15,
    },
]


def api_request(path, method="GET", payload=None, token=None):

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
        with urlopen(request, timeout=20) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else None

    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {error.code}: {detail}")

    except URLError as error:
        raise RuntimeError(f"Backend connection failed: {error.reason}")


def update_or_create(product, existing, token):

    name = product["name"]
    current = existing.get(name.casefold())

    if current:

        # Preserve existing images and update only missing image URLs.
        if current.get("image_url"):
            return f"SKIPPED: {name} (image already exists)"

        api_request(
            f"/products/{current['id']}",
            method="PUT",
            payload={"image_url": product["image_url"]},
            token=token,
        )

        return f"UPDATED: {name}"

    # Create new products with their image URLs.
    api_request(
        "/products/",
        method="POST",
        payload=product,
        token=token,
    )

    return f"CREATED: {name}"


def main():

    print("\n===== ShopSphere Catalogue Seeder =====\n")
    print(f"Backend API: {BASE_URL}")

    email = input("Account email: ").strip()
    password = getpass.getpass("Account password: ")

    if not email or not password:
        print("Email and password are required.")
        return 1

    try:

        print("\nAuthenticating...")

        login = api_request(
            "/auth/login",
            method="POST",
            payload={
                "email": email,
                "password": password,
            },
        )

        token = login.get("access_token")

        if not token:
            print("Login failed: access token missing.")
            return 1

        print("Login successful.")

        # Retrieve existing products to prevent duplicates.
        existing_products = api_request(
            "/products/?skip=0&limit=100"
        )

        existing = {
            product["name"].strip().casefold(): product
            for product in existing_products
        }

        print("\nProcessing catalogue using 4 workers...\n")

        success = 0
        failed = 0

        # Run independent product operations concurrently.
        with ThreadPoolExecutor(max_workers=4) as executor:

            futures = [
                executor.submit(
                    update_or_create,
                    product,
                    existing,
                    token,
                )
                for product in PRODUCTS
            ]

            for future in futures:
                try:
                    print(future.result())
                    success += 1

                except Exception as error:
                    print(f"FAILED: {error}")
                    failed += 1

        print("\n===== SUMMARY =====")
        print(f"Successful: {success}")
        print(f"Failed: {failed}")
        print("===================")

        return 1 if failed else 0

    except Exception as error:
        print(f"\nERROR: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
