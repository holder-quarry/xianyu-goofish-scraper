# Xianyu (闲鱼 / Goofish) scraper: items, seller shops and seller cards

Get data from [Xianyu](https://www.goofish.com) (闲鱼, also called Goofish or Idlefish), China's largest
marketplace for second-hand goods, as JSON or CSV: from Python, from Node.js, or with one HTTP call.
No Xianyu account, no cookies, no proxies of your own.

The scraping runs as a hosted actor on Apify:
**[Xianyu Item & Seller Scraper](https://apify.com/maksim_lazouski/xianyu-goofish-item-seller-scraper)**.
This repo holds ready-to-run examples and real sample output. You need a free Apify account and its API token.

## What you can get

- **Full item rows**: price, original price, shipping fee, full description, every photo, attributes, wants,
  views and saves, listing date, category, and about 20 fields about the seller.
  Sample: [`sample/item.json`](sample/item.json).
- **A seller's shop**: the seller's card and up to 240 items of the shop.
  Sample: [`sample/seller-shop.csv`](sample/seller-shop.csv).
- **Seller cards**: followers, number of items and reviews, share of good reviews, shop level, credit,
  verification. Sample: [`sample/sellers.csv`](sample/sellers.csv).
- **Similar items**: up to 30 items Xianyu shows under an item.
- **Only what changed**: run on a schedule with a watch list name and get only new items, price changes and
  items that are gone.

**Not supported: search by keyword.** Xianyu shows search results only to logged-in users, and the actor never
logs in. Start from item links or seller links you have: from your own browsing, a supplier list, an earlier
export. Every item row carries its seller's id, and a seller's shop gives up to 240 item links.

## Quick start (Python)

Linux or macOS:

```bash
git clone https://github.com/holder-quarry/xianyu-goofish-scraper
cd xianyu-goofish-scraper
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export APIFY_TOKEN=your_token
.venv/bin/python examples/python/export_seller_shop.py "https://www.goofish.com/personal?userId=2214156880408" --out shop.csv
```

Windows PowerShell:

```powershell
git clone https://github.com/holder-quarry/xianyu-goofish-scraper
cd xianyu-goofish-scraper
py -m venv .venv
.venv\Scripts\pip install -r requirements.txt
$env:APIFY_TOKEN = "your_token"
.venv\Scripts\python examples\python\export_seller_shop.py "https://www.goofish.com/personal?userId=2214156880408" --out shop.csv
```

Your token is in Apify Console under **Settings > API & Integrations**. The CSV files are written with a BOM,
so Excel shows the Chinese titles right.

## Examples

| Script | What it does |
|---|---|
| [`export_seller_shop.py`](examples/python/export_seller_shop.py) | Seller links to a CSV of their shops: title, price, wants, link, photo |
| [`check_sellers.py`](examples/python/check_sellers.py) | Seller links to one line per seller: followers, items, reviews, good-review share, credit, verification. Reads only the seller cards, so it is cheap |
| [`item_details.py`](examples/python/item_details.py) | Item links to full item rows (JSON lines); add `--similar` to get similar items too |
| [`watch_seller.py`](examples/python/watch_seller.py) | Run it daily: prints only the new, changed and removed items of the shops you watch |
| [`export-seller-shop.mjs`](examples/node/export-seller-shop.mjs) | The shop export in Node.js (`npm install`, then `node examples/node/export-seller-shop.mjs SELLER`) |

Every script stops the run when it has cost $1 (in Python `--max-usd` changes that), so a typo cannot run up
a bill.

### One HTTP call

```bash
curl -X POST "https://api.apify.com/v2/acts/maksim_lazouski~xianyu-goofish-item-seller-scraper/run-sync-get-dataset-items" \
  -H "Authorization: Bearer YOUR_APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"sellers": ["https://www.goofish.com/personal?userId=2214156880408"], "maxItemsPerSeller": 60}'
```

Windows PowerShell (`curl.exe`, not PowerShell's own `curl`):

```powershell
'{"sellers": ["https://www.goofish.com/personal?userId=2214156880408"], "maxItemsPerSeller": 60}' | Set-Content -Encoding ascii body.json
curl.exe -X POST "https://api.apify.com/v2/acts/maksim_lazouski~xianyu-goofish-item-seller-scraper/run-sync-get-dataset-items" -H "Authorization: Bearer YOUR_APIFY_TOKEN" -H "Content-Type: application/json" -d "@body.json"
```

It waits for the run and returns the rows; use it for runs that end within 5 minutes.

## Input

| Field | What it is |
|---|---|
| `items` | Item links (`https://www.goofish.com/item?id=...`) or ids |
| `sellers` | Seller links (`https://www.goofish.com/personal?userId=...`) or ids |
| `maxItemsPerSeller` | Items per seller, 0 to 240 (default 60). 0 returns only the seller's card |
| `includeSimilar` | Also return the similar items under each item you give |
| `scrapeDetails` | Open every listed item (of a shop, and every similar item) for its full row. Those rows then cost as full items |
| `watchName` | For runs on a schedule: return only what is new, changed or gone since the last run with this name |

The [actor page](https://apify.com/maksim_lazouski/xianyu-goofish-item-seller-scraper) lists every field of
the input and the output.

## Cost

You pay per row the actor stores. Prices per 1,000 rows on Apify's Free plan (paid plans pay less):
a full item row $3.00, a seller card $1.00, a listed item (a shop's list or similar items) $0.50. A run also
costs $0.005 to start (from 19 November 2026). One seller with 240 listed items costs about $0.12. Items that could not be read are not
charged. Apify's free plan comes with $5 of usage a month. Current prices are on the actor page.

## Limits

- No search by keyword (see above).
- Up to 240 items per seller, in the order the seller's page shows them.
- A deleted item cannot be read. It is listed in the run's `FAILED` record and not charged.
- Text comes as Xianyu gives it: in Chinese, prices in CNY. Photos are links to Xianyu's own image files,
  many of them in HEIC format.

## Data and law

The actor reads only what Xianyu shows publicly, without logging in. Many sellers on Xianyu are private
persons, and the rows hold their public profile: a name, a city, a self-description. That is personal data.
Collect it only if the law that applies to you allows your purpose, keep no more than you need, and do not use
it to contact or profile people. You are responsible for how you use the data; if you are not sure, ask a lawyer.

## 中文说明

本仓库是 **闲鱼（Goofish）商品与卖家采集** 的 Python / Node.js 示例代码。采集在 Apify 上运行
（[Xianyu Item & Seller Scraper](https://apify.com/maksim_lazouski/xianyu-goofish-item-seller-scraper)），
无需闲鱼账号、无需 Cookie、无需自备代理，需要一个免费的 Apify 账号和 API Token。

- 商品详情：价格、原价、运费、完整描述、全部图片、属性、想要/浏览/收藏数、发布时间、类目和卖家信息。
- 卖家主页：卖家资料卡和店铺内最多 240 件商品；卖家资料卡：粉丝、商品数、评价数、好评率、信用、实名认证。
- 定时监控：每次只返回新上架、价格变化和已下架的商品。
- 不支持关键词搜索：闲鱼只向登录用户显示搜索结果，只能从商品链接或卖家链接开始。
- 按条计费（按 Apify Free 套餐计价，付费套餐更低）：商品详情每千条 $3.00，卖家资料卡每千条 $1.00，
  店铺商品列表每千条 $0.50，每次运行另收 $0.005 启动费。

## More scrapers by the same author

- [1688 Product Scraper](https://apify.com/maksim_lazouski/1688-product-scraper): wholesale offers from 1688.com
  by keyword or link: prices by quantity, MOQ, suppliers.
- [1688 Image Search](https://apify.com/maksim_lazouski/1688-image-search): find 1688 suppliers by a product photo.
  Examples for both: [holder-quarry/1688-scraper](https://github.com/holder-quarry/1688-scraper).
- [Mercari Japan Scraper](https://apify.com/maksim_lazouski/mercari-japan-scraper): Mercari (メルカリ) sold prices
  and listings in English.

Questions, a missing field, something wrong: open an issue here or on the
[actor's Issues tab](https://apify.com/maksim_lazouski/xianyu-goofish-item-seller-scraper/issues).

The example code is under the MIT License. This project is not affiliated with Xianyu, Goofish or Alibaba.
