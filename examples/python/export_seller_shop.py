"""Export the items of Xianyu (闲鱼 / Goofish) seller shops to a CSV file.

    python export_seller_shop.py SELLER [SELLER ...] [--max-items 60] [--out shop.csv]

SELLER is a seller link such as https://www.goofish.com/personal?userId=2214156880408, or just the id.
Set APIFY_TOKEN first (Apify Console > Settings > API & Integrations).
"""
import argparse
import csv
import os
import sys
from decimal import Decimal

from apify_client import ApifyClient

ACTOR = "maksim_lazouski/xianyu-goofish-item-seller-scraper"
COLUMNS = ["seller_id", "seller_name", "item_id", "title", "price", "currency", "price_usd", "want_count", "url", "image"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Chinese text prints on any Windows console, pipe or log file
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Export Xianyu seller shops to CSV.")
    parser.add_argument("sellers", nargs="+", help="seller links or ids")
    parser.add_argument("--max-items", type=int, default=60, help="items per seller, 0 to 1000 (default 60)")
    parser.add_argument("--out", default="shop.csv", help="CSV file to write (default shop.csv)")
    parser.add_argument("--max-usd", type=Decimal, default=Decimal("1"),
                        help="the run stops when it has cost this much (default 1)")
    args = parser.parse_args()
    if not 0 <= args.max_items <= 1000:
        parser.error("--max-items must be between 0 and 1000")

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first: Apify Console > Settings > API & Integrations.")

    client = ApifyClient(token)
    run = client.actor(ACTOR).call(
        run_input={"sellers": args.sellers, "maxItemsPerSeller": args.max_items},
        max_total_charge_usd=args.max_usd,
    )
    if run is None:
        sys.exit("The run did not start.")
    if run.status != "SUCCEEDED":
        print(f"Warning: the run ended as {run.status}: {run.status_message or ''}", file=sys.stderr)

    sellers, items = [], []
    for row in client.dataset(run.default_dataset_id).iterate_items():
        if row.get("type") == "seller":
            sellers.append(row)
        elif row.get("type") == "listing":
            items.append(row)

    # utf-8-sig so that Excel shows the Chinese titles right
    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for item in items:
            writer.writerow({
                "seller_id": item.get("source_seller_id"),
                "seller_name": item.get("source_seller_name"),
                **{k: item.get(k) for k in COLUMNS[2:]},
            })

    for s in sellers:
        print(f"{s.get('name')} ({s.get('seller_id')}): {s.get('item_count')} items, {s.get('followers')} followers, "
              f"{s.get('good_review_percent')}% good reviews, {s.get('credit')}")
    print(f"{len(items)} items written to {args.out}")


if __name__ == "__main__":
    main()
