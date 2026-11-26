"""Get full Xianyu (闲鱼 / Goofish) item rows: price, description, photos, wants, views, seller.

    python item_details.py ITEM [ITEM ...] [--similar] [--out items.jsonl]

ITEM is an item link such as https://www.goofish.com/item?id=865667935044, or just the id.
Add --similar to also ask for the similar items under each item. Since 23 November 2026 Xianyu shows them
only to logged-in users, so for now the run leaves them out (and charges nothing for them).
Set APIFY_TOKEN first (Apify Console > Settings > API & Integrations).
"""
import argparse
import json
import os
import sys
from decimal import Decimal

from apify_client import ApifyClient

ACTOR = "maksim_lazouski/xianyu-goofish-item-seller-scraper"


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Chinese text prints on any Windows console, pipe or log file
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Get full Xianyu item rows.")
    parser.add_argument("items", nargs="+", help="item links or ids")
    parser.add_argument("--similar", action="store_true", help="also ask for the similar items of each item (paused, see above)")
    parser.add_argument("--out", default="items.jsonl", help="JSON lines file to write (default items.jsonl)")
    parser.add_argument("--max-usd", type=Decimal, default=Decimal("1"),
                        help="the run stops when it has cost this much (default 1)")
    args = parser.parse_args()

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first: Apify Console > Settings > API & Integrations.")

    client = ApifyClient(token)
    run = client.actor(ACTOR).call(
        run_input={"items": args.items, "includeSimilar": args.similar},
        max_total_charge_usd=args.max_usd,
    )
    if run is None:
        sys.exit("The run did not start.")
    if run.status != "SUCCEEDED":
        print(f"Warning: the run ended as {run.status}: {run.status_message or ''}", file=sys.stderr)

    rows = list(client.dataset(run.default_dataset_id).iterate_items())
    with open(args.out, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    for row in rows:
        if row.get("type") == "item":
            print(f"{row.get('item_id')}: {row.get('title')} | {row.get('price')} {row.get('currency')} | "
                  f"{row.get('want_count')} wants, {row.get('view_count')} views | {row.get('status')} | "
                  f"seller {row.get('seller_name')}")
    print(f"{len(rows)} rows written to {args.out}")


if __name__ == "__main__":
    main()
