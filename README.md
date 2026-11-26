# Xianyu (闲鱼 / Goofish) scraper: seller shops, sold items, reviews and items

Get data from [Xianyu](https://www.goofish.com) (闲鱼, also called Goofish or Idlefish), China's largest
marketplace for second-hand goods, as JSON or CSV: from Python, from Node.js, or with one HTTP call.
No Xianyu account, no cookies, no proxies of your own.

The scraping runs as a hosted actor on Apify:
**[Xianyu Goofish Seller Shop Scraper](https://apify.com/maksim_lazouski/xianyu-goofish-item-seller-scraper)**.
This repo holds ready-to-run examples and sample output. You need a free Apify account and its API token.

## What you can get

- **A seller's shop**: the seller's card and up to 1,000 items of the shop (the most Xianyu shows), with
  price in CNY and USD, wants, photo and link. Sample: [`sample/seller-shop.csv`](sample/seller-shop.csv).
- **What a seller sold**: up to 1,000 items of the seller's sold tab (已售出), with the price each was listed at.
- **Seller reviews**: up to 2,000 per seller, newest first: rating, text, date, the buyer's region, photos and
  follow-ups. Only the bad ones, only those with photos, or only since a date.
- **Seller cards**: followers, number of items and reviews, share of good reviews, credit levels, Zhima
  verification, the shop's groups. Sample: [`sample/sellers.csv`](sample/sellers.csv).
- **Full item rows**: price, original price, shipping fee, condition, full description, every photo,
  attributes, wants, views and saves, listing date, category, and about 20 fields about the seller.
  Sample: [`sample/item.json`](sample/item.json).
- **Item comments (留言)**: the questions buyers ask under an item, with the seller's answers.
- **Filters on a shop**: price from and to, free shipping only, posted in the last N days, condition
  (全新, 几乎全新 …). Items a filter leaves out are not charged. One group of a shop (a brand, say) instead of all of it.
- **Only what changed**: run on a schedule with a watch list name and get only new items, price changes and
  items that are gone.

**Not supported: search by keyword.** Xianyu shows search results only to logged-in users, and the actor never
logs in. Start from item links or seller links you have: from your own browsing, a supplier list, an earlier
export, or another scraper's search results. **Item links go into `sellers` too**: the actor finds each item's
seller and reads that seller's shop.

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
| [`export_seller_shop.py`](examples/python/export_seller_shop.py) | Seller links (or item links) to a CSV of their shops: title, price in CNY and USD, wants, link, photo |
| [`check_sellers.py`](examples/python/check_sellers.py) | Seller links to one line per seller: followers, items, reviews, good-review share, credit, verification. Reads only the seller cards, so it is cheap |
| [`item_details.py`](examples/python/item_details.py) | Item links to full item rows (JSON lines) |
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

More inputs, as JSON:

| What | Input |
|---|---|
| What a seller sold | `{"sellers": ["2214156880408"], "maxItemsPerSeller": 0, "maxSoldPerSeller": 100}` |
| A seller's bad reviews of the last year | `{"sellers": ["2214156880408"], "maxItemsPerSeller": 0, "maxReviewsPerSeller": 200, "reviewTab": "bad", "reviewsSince": "365"}` |
| Items with their comments | `{"items": ["https://www.goofish.com/item?id=865667935044"], "maxCommentsPerItem": 50}` |
| A shop's items between 100 and 500 yuan, free shipping | `{"sellers": ["2214156880408"], "minPrice": 100, "maxPrice": 500, "freeShippingOnly": true}` |

## Input

| Field | What it is |
|---|---|
| `items` | Item links (`https://www.goofish.com/item?id=...`) or ids |
| `sellers` | Seller links (`https://www.goofish.com/personal?userId=...`) or ids; item links work too (the item's seller) |
| `maxItemsPerSeller` | Items per seller, 0 to 1,000 (default 60). 0 returns only the seller's card |
| `maxSoldPerSeller` | Items of the seller's sold tab, 0 to 1,000 (default 0) |
| `maxReviewsPerSeller` | Reviews per seller, 0 to 2,000 (default 0); `reviewTab`, `reviewsSince`, `includeFoldedReviews` narrow them |
| `maxCommentsPerItem` | Comments under each item read in full, 0 to 200 (default 0) |
| `minPrice`, `maxPrice`, `freeShippingOnly` | Filters on a shop's listed items (yuan) |
| `postedWithinDays`, `minCondition` | Filters that need each item's page: the actor opens listed items until enough are kept, so they are slower |
| `sellerGroup` | Read only one group of each shop: its name (a brand such as 佳能), its id, or `on_sale` / `sold` |
| `scrapeDetails` | Open every listed item of a shop for its full row. Those rows then cost as full items |
| `watchName` | For runs on a schedule: return only what is new, changed or gone since the last run with this name |

The [actor page](https://apify.com/maksim_lazouski/xianyu-goofish-item-seller-scraper) lists every field of
the input and the output.

## Cost

You pay per row the actor stores. Prices per 1,000 rows on Apify's Free plan (paid plans pay less):
a listed item of a shop or sold tab $0.50, a seller card $1.00, a full item row $3.00. A run also costs
$0.005 to start. A 60-item shop costs about $0.04, a 1,000-item shop about $0.51. Reviews and comments are
free until their price starts in December 2026. Items that could not be read, and items a filter leaves out,
are not charged. Apify's free plan comes with $5 of usage a month. Current prices are on the actor page.

## Limits

- No search by keyword (see above).
- Up to 1,000 items per seller and per sold tab, in the order the seller's page shows them.
- Similar items are paused: since 23 November 2026 Xianyu shows them only to logged-in users.
- The filters on days since posting and condition open each item's page, which is slower than reading a
  shop's list; a run with hundreds of such items takes tens of minutes.
- A deleted item cannot be read. It is listed in the run's `FAILED` record and not charged.
- Text comes as Xianyu gives it: in Chinese. English next to the Chinese opens in December 2026.
  Photos are links to Xianyu's own image files, many of them in HEIC format.

## Data and law

The actor reads only what Xianyu shows publicly, without logging in. Many sellers on Xianyu are private
persons, and the rows hold their public profile: a name, a city, a self-description, and reviews they got.
That is personal data. Collect it only if the law that applies to you allows your purpose, keep no more than
you need, and do not use it to contact or profile people. You are responsible for how you use the data; if you
are not sure, ask a lawyer.

## 中文说明

本仓库是 **闲鱼（Goofish）卖家店铺采集** 的 Python / Node.js 示例代码。采集在 Apify 上运行
（[Xianyu Goofish Seller Shop Scraper](https://apify.com/maksim_lazouski/xianyu-goofish-item-seller-scraper)），
无需闲鱼账号、无需 Cookie、无需自备代理，需要一个免费的 Apify 账号和 API Token。

- 卖家主页：卖家资料卡和店铺内最多 1000 件商品（人民币和美元价格、想要数、图片、链接）。
- 卖家已售商品：「已售出」中最多 1000 件，含售出时的标价。
- 卖家评价：每个卖家最多 2000 条，从新到旧；可只看差评、有图评价或某日期之后的评价。
- 卖家资料卡：粉丝、商品数、评价数、好评率、信用等级、芝麻认证、店铺分组。
- 商品详情：价格、原价、运费、成色、完整描述、全部图片、属性、想要/浏览/收藏数、发布时间、类目和卖家信息。
- 商品留言：买家在商品下的提问和卖家的回复。
- 店铺筛选：价格区间、仅包邮、最近 N 天发布、成色；被筛掉的商品不收费。也可只读店铺的一个分组（如品牌）。
- 定时监控：每次只返回新上架、价格变化和已下架的商品。
- 不支持关键词搜索：闲鱼只向登录用户显示搜索结果。可以从商品链接或卖家链接开始；商品链接也可以放进 `sellers`，
  会读取该商品卖家的店铺。
- 按条计费（按 Apify Free 套餐计价，付费套餐更低）：店铺商品列表每千条 $0.50，卖家资料卡每千条 $1.00，
  商品详情每千条 $3.00，每次运行另收 $0.005 启动费。评价和留言在 2026 年 12 月开始收费之前免费。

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
