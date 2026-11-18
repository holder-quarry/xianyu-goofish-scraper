"""Check Xianyu (闲鱼 / Goofish) sellers before you buy: one line per seller.

    python check_sellers.py SELLER [SELLER ...] [--out sellers.csv]

Reads only the seller cards (no items), so it is cheap: $1.00 per 1,000 sellers on Apify's Free plan,
plus $0.005 per run. Set APIFY_TOKEN first (Apify Console > Settings > API & Integrations).
"""
import argparse
import csv
import os
import sys
from decimal import Decimal

from apify_client import ApifyClient

ACTOR = "maksim_lazouski/xianyu-goofish-item-seller-scraper"
COLUMNS = ["seller_id", "name", "location", "followers", "item_count", "review_count", "good_review_percent",
           "shop_level", "credit", "real_name_verified", "real_person_verified", "url"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Chinese text prints on any Windows console, pipe or log file
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Check Xianyu sellers.")
    parser.add_argument("sellers", nargs="+", help="seller links or ids")
    parser.add_argument("--out", help="also write the table to this CSV file")
    parser.add_argument("--max-usd", type=Decimal, default=Decimal("1"),
                        help="the run stops when it has cost this much (default 1)")
    args = parser.parse_args()

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first: Apify Console > Settings > API & Integrations.")

    client = ApifyClient(token)
    run = client.actor(ACTOR).call(
        run_input={"sellers": args.sellers, "maxItemsPerSeller": 0},  # 0 = the seller card only
        max_total_charge_usd=args.max_usd,
    )
    if run is None:
        sys.exit("The run did not start.")
    if run.status != "SUCCEEDED":
        print(f"Warning: the run ended as {run.status}: {run.status_message or ''}", file=sys.stderr)

    sellers = [r for r in client.dataset(run.default_dataset_id).iterate_items() if r.get("type") == "seller"]
    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(sellers)

    for s in sellers:
        verified = "verified" if s.get("real_person_verified") else "not verified"
        print(f"{s.get('name')} | {s.get('location')} | {s.get('followers')} followers | {s.get('item_count')} items | "
              f"{s.get('review_count')} reviews, {s.get('good_review_percent')}% good | {s.get('credit')} | {verified}")
    if args.out:
        print(f"{len(sellers)} sellers written to {args.out}")
    missing = len(args.sellers) - len(sellers)
    if missing > 0:
        print(f"{missing} seller(s) could not be read; the run's FAILED record in Apify says why.")


if __name__ == "__main__":
    main()
