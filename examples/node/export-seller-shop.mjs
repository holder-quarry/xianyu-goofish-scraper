// Export the items of Xianyu (闲鱼 / Goofish) seller shops to a CSV file.
//
//   node examples/node/export-seller-shop.mjs SELLER [SELLER ...]
//
// SELLER is a seller link such as https://www.goofish.com/personal?userId=2214156880408, or just the id.
// Set APIFY_TOKEN first (Apify Console > Settings > API & Integrations). Writes shop.csv.
import { writeFileSync } from 'node:fs';
import { ApifyClient } from 'apify-client';

const ACTOR = 'maksim_lazouski/xianyu-goofish-item-seller-scraper';
// CSV column -> field of a listed-item row
const COLUMNS = {
    seller_id: 'source_seller_id', seller_name: 'source_seller_name', item_id: 'item_id', title: 'title',
    price: 'price', currency: 'currency', want_count: 'want_count', url: 'url', image: 'image',
};

const sellers = process.argv.slice(2);
if (sellers.length === 0) {
    console.error('Give one or more seller links or ids.');
    process.exit(1);
}
if (!process.env.APIFY_TOKEN) {
    console.error('Set APIFY_TOKEN first: Apify Console > Settings > API & Integrations.');
    process.exit(1);
}

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor(ACTOR).call(
    { sellers, maxItemsPerSeller: 60 },
    { maxTotalChargeUsd: 1 }, // the run stops when it has cost $1
);
if (run.status !== 'SUCCEEDED') console.error(`Warning: the run ended as ${run.status}: ${run.statusMessage ?? ''}`);
const { items } = await client.dataset(run.defaultDatasetId).listItems();

const cell = (value) => {
    const text = value === undefined || value === null ? '' : String(value);
    return /[",\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
};
const listings = items.filter((row) => row.type === 'listing');
const lines = [
    Object.keys(COLUMNS).join(','),
    ...listings.map((row) => Object.values(COLUMNS).map((field) => cell(row[field])).join(',')),
];
// The BOM makes Excel show the Chinese titles right.
writeFileSync('shop.csv', `﻿${lines.join('\n')}\n`);

for (const s of items.filter((row) => row.type === 'seller')) {
    console.log(`${s.name} (${s.seller_id}): ${s.item_count} items, ${s.followers} followers, ${s.good_review_percent}% good reviews`);
}
console.log(`${listings.length} items written to shop.csv`);
