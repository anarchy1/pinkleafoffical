# Pink Leaf Studio

Kat's own plant and order app. Built 19 December 2026 to replace the manager
app that was locked inside ChatGPT's hosting.

Her words, 19 Dec: *"my app that we created with ChatGPT is held by ChatGPT. We
would have to pull it out because I really would need it."* And later the same
day: *"honestly, I need the application so I can document plants myself."*

## What it is

One HTML file, no build step, no framework, no server, no account.

- **The records live on her device**, in IndexedDB, with the photos as blobs
  beside them. Nothing is uploaded. There is nobody's sign-in between her and
  her own plant book.
- **It installs to the home screen** (manifest plus service worker) and opens
  with no signal.
- **Backup is one zip** she keeps herself: `records.json` plus `photos/`.
  Import takes that zip back, and also takes the export from the old
  ChatGPT-hosted app, and a bare `records.json`.

## Why it is served and not 404d

`netlify.toml` publishes the repo root, so by the rules in CLAUDE.md every new
top-level folder needs a rule. This one is **public on purpose**: a 404 rule
would stop her opening it. It is safe to serve because the folder holds the app
shell and nothing else. No plant, customer, price or photo is in here. Those
only ever exist on her phone.

It is kept out of search three ways: `Disallow: /studio/` in all three
robots.txt groups, an `X-Robots-Tag: noindex, nofollow` header on `/studio/*`
in `netlify.toml`, and a `robots` meta tag in the page.

`studio` is therefore in `PUBLIC_DIRS` in `tools/health_check.py`, with the
reason written next to it.

## The data shape

Deliberately identical to the old app's, so an export from it imports with
nothing lost:

```
Plants   [{id,name,he,price,extra,status,stock,notes,photo,
           units:[{id,num,pics:[photoId],price,sold,pub,order}]}]
Orders   [{id,date,name,phone,lines:[{id,unit,name,price,qty,pre}],
           payment,payBy,refund,shipping,method,status,tracking,
           address,message,notes,returned,problem}]
Expenses [{id,name,amount,date,notes}]
Notes    [{id,name,type,status,date,notes}]
```

The one change: `pics` holds a bare photo id, not `/api?photo=<id>`. Import
rewrites the old form automatically.

Plant statuses: Needs review, Private, Available, Pre-order, Sold.
Delivery statuses: Preparing, Shipped, Delivered, Delivery issue, Cancelled.

A plant reaches the customer catalogue only when all four are true: the variety
is Available, the individual plant is approved (`pub`), it has a photo, and it
has a price. Adding a new angle to an approved plant sends it back to private,
so a photo never reaches a customer without being looked at first.

## Photos

Resized to 1800px on the long edge at quality 0.9, which is exactly what the old
app did, so photos already in her records and photos added here match. The
canvas asks for `display-p3` where the browser supports it: her photos are wide
gamut and the pinks are the whole reason anyone buys these plants. Imported
photos are stored as the original bytes and never recompressed.

## Files

| File | What it is |
| --- | --- |
| `index.html` | The whole app |
| `sw.js` | Service worker. Bump `SHELL` when a shell file changes or phones serve the old one |
| `manifest.webmanifest` | Home screen name, colours, icons |
| `icon-192.png`, `icon-512.png`, `logo.png` | Resized from `brand/logo-round-online.jpg`, whole and uncropped, per `brand/README.md` |

## Tests

`/tmp` work is not kept, so the harness is not in the repo. What it covered on
19 Dec 2026, in headless Chromium, 28 checks, all passing: clean boot with no JS
error, import of a stored zip and of a deflate zip, Hebrew names surviving the
round trip, `/api?photo=` rewriting, photos decoding from IndexedDB, adding a
plant with a photo, the 1800px cap, survival across a reload, order totals and
the summary text, backup download, wipe, restore from that backup, the print
catalogue, and search.

Re-test in a real browser after changing storage, import or the photo pipeline.
`node --check` does not catch a logic inversion, and this app has no server to
notice one.

## Not built yet

- A private per-link catalogue she can send a customer. Today she prints to PDF
  and sends that, which is what the two catalogue PDFs already are.
- App store builds. Her words, 19 Dec: *"we will have to have it in Samsung
  Store and an Apple Store."* That is after the birth.
