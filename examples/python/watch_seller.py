"""Watch Xianyu (闲鱼 / Goofish) shops: print only what is new, changed or gone since the last run.

    python watch_seller.py SELLER [SELLER ...] --name my-shops [--max-items 1000]

Run it on a schedule, for example once a day from cron or Windows Task Scheduler, always with the same
--name. The first run returns every item; later runs return only:
  new      an item that came onto a seller's list
  changed  a new price or title (the old values are in "previous")
  removed  an item that left a seller's list (free)
Rows that did not change are not stored and not charged. Set --max-items to at least the shop's item count
(max 1000), or removed items past it are not reported. The first run stores every item (about $0.50 per
1,000), so raise --max-usd when you watch many shops.
Set APIFY_TOKEN first (Apify Console > Settings > API & Integrations).
"""
import argparse
import os
import sys
from decimal import Decimal

from apify_client import ApifyClient

ACTOR = "maksim_lazouski/xianyu-goofish-item-seller-scraper"


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Chinese text prints on any Windows console, pipe or log file
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Watch Xianyu shops for changes.")
    parser.add_argument("sellers", nargs="+", help="seller links or ids")
    parser.add_argument("--name", required=True, help="watch list name; use the same one every run")
    parser.add_argument("--max-items", type=int, default=1000, help="items per seller, up to 1000 (default 1000)")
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
        run_input={"sellers": args.sellers, "maxItemsPerSeller": args.max_items, "watchName": args.name},
        max_total_charge_usd=args.max_usd,
    )
    if run is None:
        sys.exit("The run did not start.")
    if run.status != "SUCCEEDED":
        print(f"Warning: the run ended as {run.status}: {run.status_message or ''}", file=sys.stderr)

    counts = {"new": 0, "changed": 0, "removed": 0}
    for row in client.dataset(run.default_dataset_id).iterate_items():
        change = row.get("change")
        if row.get("type") != "listing" or change not in counts:
            continue
        counts[change] += 1
        price = f"{row.get('price')} {row.get('currency') or ''}".strip()
        line = f"{change:8} {row.get('title')} | {price} | {row.get('url')}"
        if change == "changed":
            old = row.get("previous") or {}
            line += " | was " + ", ".join(f"{k} {old.get(k)}" for k in row.get("changed_fields") or [])
        print(line)
    print(f"new {counts['new']}, changed {counts['changed']}, removed {counts['removed']}")


if __name__ == "__main__":
    main()
