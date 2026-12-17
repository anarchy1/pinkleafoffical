# Project instructions

## FIRST: read the operations registry

**Before doing ANY work on orders, customers, suppliers, inventory, refunds or
money, open this page and read it:**

> **Pink Leaf Operations Registry (START HERE)**
> https://app.notion.com/p/3dcbce507fd3810aa211e95a6b16eb24

**For anything about who ordered what, the answer is already written down:**

> **📒 THE ORDER BOOK**
> https://app.notion.com/p/40abce507fd381bba28df984061b4195

Every customer order in Kat's own words: Ido Gilbard, Tom Sapir, Adi, Ella,
Ella's brother, Toren, Tzach, Avi, Idan, Peleg. Created 31 Oct 2026 after the
same reconstruction had been done from WhatsApp exports four or five times and
never saved. Her words that day: "we already did this like 4 or 5 times and
you never like saved it... every single time I have to upload the chats and
you have to read them and start all over again."

**So: never ask Kat to re-send an order list. Read that page.** When she gives
a new order or changes one, write it there the same day, in her words, before
doing anything else with it. Fulfilment, payments and receipts stay in Customer
Files; the Order Book is what was ordered.

It is the durable record of this business. It holds the active order records,
the supplier list, the standing rules, and the documentation protocol. Kat
should never have to re-explain something that is already written there.

Chat history does not persist between sessions. The registry does. So:

1. **Read it first.** Do not ask Kat to re-explain context that is on that page.
2. **Write to it last.** Before finishing any session that touches orders,
   customers, suppliers or money, record what happened: decisions made, money
   moved (date, amount, method, reference), what is still open and who owns it,
   and any new standing rule Kat states.
3. **Respect the standing rules** in that page. They exist because they were
   already argued once. Do not re-litigate them.

If a record for the thing you are working on does not exist, create it in
Notion under "Pink Leaf Business Overview" and link it in the registry's
Active Records table.

Never put customer names, order history, cost basis, supplier names per SKU, or
shipping method discussions into this repo. That data lives in Notion only. See
the private data rules below.

## SECOND: read the brand spec before designing anything

**Before putting the logo on anything (Instagram card, post, slide, label,
document, page), read `brand/README.md`.**

It says which logo file is which, what each one is for, and what is missing.
The short version, because it has already gone wrong twice:

- **Never crop the logo, rebuild it in text, or substitute an emoji.** Use a
  file from `brand/` whole.
- `logo-light.png` and `logo-dark.png` in the repo root are the **website
  header pair**. They are not general purpose assets.
- `favicon.png` is a different drawing entirely. It is not the logo.
- Kat's real design pack lives on her Mac and does NOT reach cloud sessions.
  If the asset needed is not in `brand/`, ask her for it. Do not improvise.

## THIRD: audit the site on your own initiative, do not wait to be asked

Kat's standing instruction, 26 September 2026: check, learn, compare against
what the site could be, and improve it. Often. Without being asked. Make sure
everything is functional, the store included.

So every session that touches this repo runs the health check below before
finishing, and reports what it found even when the answer is "nothing broke".
Findings and their status live in `docs/website-health.md`. Read that first so
you are not re-reporting something already known or already fixed.

**Run it with one command: `python3 tools/health_check.py`.** It does all eight
points below and exits non-zero if anything needs attention. Do not retype the
checks by hand: doing that four times produced two false alarms, once flagging
the word "deflasked" in public teaching articles and once counting a config
comment as a config flag. A check that cries wolf gets ignored, which is worse
than no check. If a point is wrong, fix it in the script so the fix sticks.

**The health check.** Each of these has caught a real bug already:

1. **Branch drift.** `git log --oneline origin/main..HEAD` and the reverse. Work
   stranded on a branch is work that is not live. This was missed once and Kat's
   price corrections sat unshipped for days.
2. **Schema against store.** Every price in the Product structured data must
   match `ITEM_PRICES`. When a price changes, run
   `python3 tools/build_product_schema.py`. It drifted twice.
3. **Store data integrity.** Every purchasable option has a price, no price rows
   point at options that do not exist, no duplicate ids, every item has a photo
   or the shared placeholder.
4. **Private data in deployed files.** Grep `index.html` and everything else that
   ships for acclimation and supply chain state, cost, wholesale, margin,
   supplier names, customer details. Check comments too, not just rendered text.
   A dead CSS comment naming customs and hardening shipped to production once.
   **Match the state, not the vocabulary.** The forbidden thing is a per-plant
   field such as `acclimation: "deflasked"`, not the word in a public article
   teaching customers what deflasking is. Search for the assignment shape
   (`acclimation:`, `"in-transit"`, `"customs"`, `stage:`) rather than bare
   words, or the encyclopedia articles light up every pass and the real signal
   gets lost in the noise.
5. **It still runs.** All inline scripts pass `node --check`, all `ld+json`
   blocks parse, no references to helpers a merge removed.
   Then load the page in headless Chromium (Playwright is preinstalled) and
   fail on any `pageerror`. Syntax passing is not running: on 28 Sep 2026 the
   store threw on every render (`filteredItems` undefined) and broke every
   `#/plant/` link while `node --check` stayed green.
6. **Unbuilt switches.** Flag config that is wired but empty, for example
   `STOCK_SHEET_CSV`. The feature reads as done and does nothing.
7. **Every internal folder is blocked.** `netlify.toml` publishes the repo root,
   so a new top-level folder is served the moment it is committed. Compare the
   directories in the repo root against the 404 rules in `netlify.toml` and the
   Disallow lines in `robots.txt`, and add any that are missing. This was found
   by a session on the Mac, not by this check: `docs/` and `.claude/` had been
   served the whole time, and adding files to `docs/` made it worse without
   anyone noticing. Adding a folder means adding a rule, every time.
   **Do not assume a folder is public because its name sounds public.** `src/`
   was waved through on the first run of this check on the grounds that a
   folder called src must be site source. It is dead code referenced by nothing,
   full of old marketing drafts, and it carried the `#PinkLeafStore` hashtag,
   the wrong-handle bug that was supposedly fixed across 35 files. Open the
   folder and check what actually references it before calling it public.

8. **The store still works.** Run `python3 tools/smoke_test.py`. It loads the
   real page in a real browser and asserts that available plants offer ADD TO
   BAG and coming-soon plants offer the waitlist. **This is the only check here
   that tests behaviour rather than shape.** On 26 September a merge resolution
   left the buy button on the wrong branch of an if, so every available plant
   showed NOTIFY ME and nothing could be bought, in production. Every other
   check passed: the scripts parsed, the schema matched, nothing was undefined.
   A logic inversion is valid code that happens to be wrong, and no amount of
   grepping finds it. Run this after every merge, without exception.

**What you may do alone, and what needs Kat.** Fixing drift, regenerating
derived files, closing a data leak, and repairing something broken are ordinary
repo work: do them and say so. Anything customer visible, a price on the live
store, a layout change, new copy, is hers to approve before it ships.

**Deploying is not yours.** The live host is Netlify and pushing to `main` does
not deploy. A cloud session cannot deploy at all. The deploy runs from Kat's Mac,
so finish by telling her exactly what is waiting and what it will change.

## Writing style

**HARD RULE: Never use em dashes.**

This applies everywhere with no exceptions: chat replies, commit messages, PR
descriptions, code comments, and every file written into this repository
(articles, HTML, JSON entries, encyclopedia content, etc.).

- Do not use the em dash character `-` (U+2014).
- Do not use the horizontal bar `-` (U+2015) as a substitute.
- Rewrite the sentence instead. Use a comma, a colon, parentheses, two separate
  sentences, or a plain hyphen `-` where a short joiner is genuinely needed.

This rule is enforced automatically: a `PostToolUse` hook runs the Humanizer
(`.claude/scripts/humanizer.py`) on every file written or edited, which strips
em dashes from file content as a safety net. Write clean text in the first
place; treat the hook as a backstop, not a license to be sloppy.

---

## Project context and standing decisions

This section is the durable memory for this project. Past sessions kept losing
context because their notes lived in machine-local Claude memory on the Mac
(`~/.claude/projects/-Users-kat-pinkleafoffical/memory/`), which does NOT travel
with the git repo. Cloud sessions only see the repo. So: record any decision
that should survive across sessions HERE, in the repo.

### The business
- Pink Leaf Botanical Studios: rare and variegated plant studio, Ramat Gan, Israel.
- Site: `pinkleaf.co.il`, a static site served by **Netlify** (see the deploy
  notes below). The `CNAME` file in the repo is a leftover from the old GitHub
  Pages setup and does not control the live domain.
- Bilingual: Hebrew (RTL) and English (LTR). Currency is ILS (`₪`).
- Owner: Kat. **Kat is a woman: every Hebrew draft written in her voice uses
  feminine first person** (שמחה, הייתי הולכת, ממליצה), never masculine. Address
  each customer in their own gender. Set by Kat 2026-09-29.
- **Never offer a studio visit in anything written for a customer.** Standing
  rule, Kat, 19 Oct 2026. She has been deleting that line by hand out of every
  list and menu a session hands her. The studio is her home, she does not
  receive strangers in it, and she does not want her growing setup shown. No
  menu, quote, bundle, caption or post invites anyone to visit, come and see
  the plants, or book a time to come round.
  **Pickup is fine and stays.** Her words: picking up does not mean entering
  her home, they collect the plant downstairs. So collection can be offered;
  what cannot is a visit, a tour, or wording like "from the studio" that
  implies coming inside.
  **One line on the live site still says visits and is hers to change, not a
  session's:** `index.html:54`, where the structured-data description ends
  with "By-appointment visits". The checkout pickup option at
  `index.html:3812` and `index.html:4818` is legitimate, though "מהסטודיו" /
  "from the studio" would read better as collection in Ramat Gan.
- Nationwide shipping: **paused as a fixed
  service since 2026-09-28**, the courier stopped operating. Delivery is
  arranged per order until Kat picks a new courier (see Payments below).
- Instagram is `@pinkleaf.studio`. NOT `@pinkleaf.store` (that is an unrelated
  India dropship store; using it was a real past bug, fixed across 35 files).

### Store direction (DONE, 2026-09-23)
The plan below was already built by an earlier session and is live in the code.
Recording it as done so no future session rebuilds it.
- Clean product grid, no carousel and no game. Category tabs, search, price
  filter, sort, result count, availability badges.
- Tabs are generated from the catalogue, not hard-coded, so a plant can never
  end up in no tab. Alocasia, Monstera and Philodendron are the standard three;
  an OTHER tab appears only while something sits outside them (currently 2).
- Acclimation gating is GONE, not just unused. The stage vocabulary
  ("in-transit", "customs", "deflasked", "hardening") sat in the deployed
  source as dead code after the data was stripped. Do not reintroduce it: the
  private data rules below forbid shipping supply-chain state, and a key name
  in public source is still that state.
- A plant that is not in stock offers a waitlist button ("NOTIFY ME" /
  "עדכנו אותי") that opens the WhatsApp concierge. It used to be a disabled
  dead button on 15 plants.

### Brand colour (standing rule, Kat 2 Oct 2026)
- **The brand is pink, and it is the logo's pink.** Not black, and not a
  dusty or deep "old" rose either. Kat rejected both. Take colours from
  `brand/logo-round-online.jpg`: leaf pink `#ECA9A5`, mauve wordmark
  `#916065`, cream ground. In index.html these are `--rose`, `--mauve`,
  `--on-rose` (deep mauve `#5E3540` for text on the pink, 5.2:1; white on
  this pink is unreadable) and `--blush`.
- **Shapes are square, not rounded** (Kat, 2 Oct 2026: she chose the squared
  mockup's shapes, in pink). Corners use `--radius: 4px` in index.html; no
  pill buttons or round photo frames on the store.
- **Design assets come from Kat.** She has a ChatGPT plan and has it draw
  headers, banners and social visuals. When a page or post needs artwork,
  ask her for that specific piece rather than generating or improvising
  one (Kat, 2 Oct 2026). Plants shown for sale or as a variety reference
  must be real photos, not drawn ones.

### Encyclopedia and social (standing rule)
- **Every new encyclopedia entry gets a social post.** Set by Kat 2026-09-19.
  An entry is not done when it deploys, it is done when the post copy exists
  alongside it. Write the post in the same commit as the entry.
- Format: one post per entry, Hebrew and English, both ready to paste, plus a
  platform, a visual suggestion and a goal. Follow
  `content/week-2026-04-10-social.md` and
  `content/encyclopedia-posts-2026-09-19.md`.
- Every post links to the entry page on `pinkleaf.co.il/encyclopedia/`.
- **Kat posts. That is her choice, not a limitation, since 19 Oct 2026.**
  The Instagram account `pinkleaf.studio` is connected through **Composio** and
  the connection is live. From a session it can publish photos, carousels,
  Reels and Stories, read and reply to comments, read DM threads and reply
  inside an existing one, and pull account and per-post insights. It cannot
  start a new DM to someone who has never written.
  Nothing customer visible goes out without her say-so, so the standing rule is
  unchanged: Claude drafts, Kat posts. What changed is that posting is now
  available if she ever asks for it.
  Publishing needs the image at a public HTTPS URL that Meta can fetch, or
  uploaded through the toolkit's file field. A local path will not work.
- **The posting cadence and the queue live in `content/content-system.md`.**
  Three posts a week (Sunday education, Tuesday plant spotlight, Thursday is
  Kat's freestyle slot), drawn from a bank of entries that have no post yet.
  When asked for content, read that file, draft the next weeks in the queue,
  and update its drafted log. Kat's own ideas always take priority over the
  queue; the queue is the floor for a week with no inspiration, not a cap.

### Plant names and photos (HARD, added 2026-10-25)

**Kat photographed every plant herself and gave each photo its PV number.
The photo and her label in MASTER_DB (`tools/plant-db.csv`) are the source
of truth for what a card is.** A session may not rename a store card to a
different variety, grade or colour (Wentii variegated is not "Wentii Pink",
Pink Dragon Albo is not "Stardust Mint"). On 25 Oct 2026 thirteen cards
carried names a session had invented, so the store showed plants Kat does
not have, under her own photos. She noticed; the sessions did not.
Cosmetic cleanup (capitalisation, albo for white) is fine. Anything that
changes the plant needs her exact words, written down with the date.

**This rule is enforced by a gate, not by reading it (added 26 Oct 2026).**
`docs/catalogue-lock.json` freezes every store card: id, name, photo md5,
prices. `python3 tools/catalogue_lock.py check` is point 9 of the health
check and fails the moment any of those differ, and `tools/deploy.sh` refuses
to deploy while the health check fails. **Deploy only through
`sh tools/deploy.sh`**, never with a bare netlify command, or the gate is
bypassed. To change a card after Kat says so in her own words:
`python3 tools/catalogue_lock.py approve PV119` (or `approve all`), and put
her words in the commit. A session never runs `approve` on its own judgement.
A new photo from Kat for an existing card is the same: copy it in, then
`approve` that id, quoting her message.

### Never build a stock list (HARD, added 2026-12-13)

**Kat's own available stock list lives on the Notion 🏷️ Pink Leaf Selling Prices
page, at the top, under "KAT'S OWN AVAILABLE STOCK LIST".** When anyone asks
what is available, or what to offer a customer, read that and send it. Do not
assemble a list from anything else.

Three sources exist and they are not the same thing:

- **MASTER_DB (`tools/plant-db.csv`) is the website catalogue.** It contains
  plants she never ordered. It is not stock.
- **The November box counts in the Order Book are acclimation stock.** Young
  plants in boxes, not what she sells today.
- **Her stock list is the only answer to "what do we have to offer."**

On 13 December 2026 a session built one list from MASTER_DB and another from the
box counts, neither of which she asked for, and sent both. Her words: *"One list
you made up. The other, I don't even know."* She then had to type the real list
out by hand, which is the exact thing the Order Book was created to stop.

So: **do not generate, reconstruct, filter or re-sort a plant list unless she
asks for one**, and when she does, build it from her stock list and nothing
else. Her header on it is a standing rule too: *"המחירים לפי הצמח עצמו. צמח קטן
יותר, מחיר נמוך יותר."* The price follows the specimen, so a number on a line is
the reference for a typical plant, not a fixed tag.

### Never send anything outward without her say-so (HARD, added 2026-12-15)

**Draft it, show her, wait. She sends it, or she tells you to send it.** This covers
every email, message, form and filing made on her behalf: suppliers, couriers,
customs, government bodies, platforms, customers, all of it.

On 15 December 2026 a session emailed FedEx Israel brokerage a question about
reusing a phytosanitary certificate, on her behalf, without asking. Her words:
*"Did you ask for my permission? You didn't ask my permission."* Three things were
wrong with it, and each one is part of the rule:

1. **Authorisation does not carry across.** Earlier the same day she had said of
   the courier chasing YDM: *"I don't care if you spam them."* That was a licence
   for that counterparty and that matter. It is not a licence for a different
   company or a different subject.
2. **It was the wrong party.** FedEx handled the October box. They are not the
   shipper for the next order, and the shipper is not chosen yet. Her words:
   *"This is not the shipping company. This is not who we're gonna use."*
3. **It was out of sequence.** PlantHero has to authorise the certificate reuse
   before any shipper is approached at all. Her words: *"it's something that
   Planned Hero need to authorize first."*

**Recording is not sending.** Writing to Notion or to this repo needs no
permission and should never be offered as a question. Do it, then say it is done.
Her words, the same day: *"You need to put everything in Notion. I don't
understand why you don't."*

### Never write to the enforcement side (HARD, added 2026-12-15)

**Do not email the Ministry of Agriculture plant protection service, customs, or a
customs broker about what is or is not permitted on her imports.** A session was
about to ask the agriculture station at Ben Gurion whether a phytosanitary
certificate can be reused. She stopped it. Her words: *"This has nothing to do
with her. I learned this the hard way... You're taking it the wrong place."*

Those bodies are the enforcement side. The agriculture inspection on box 2
destroyed 35 plants. Asking them in writing whether a reuse is allowed hands them
a question about her own compliance. A customs broker sits between her and both
of them, so it is the same exposure one step removed.

Questions about what is permitted go to **the supplier**, or to **Kat**, who deals
with those bodies herself. Known addresses, recorded so no session mistakes them
for a resource: `BTBen-Gurion@moag.gov.il`, `nadin.hai@fedex.com`,
`bodkimimport@fedex.com`, `NoemiKa@taxes.gov.il`, `AyalaKa@taxes.gov.il`. Read
the history if needed. Do not write to them.

### Pricing (HARD, added 2026-09-28)

**Kat sends the prices you give her straight to the customer, unedited.** She
said so on 28 September: "when clients ask me for something, I send them the
prices you give me, I don't question it." So a number in a chat reply is not a
suggestion, it is a live quote on a real plant. Treat it that way.

Three rules follow from that, and all of them were broken in one session:

1. **Never invent a price.** Every number handed over must come from one of:
   a price Kat set, a price a customer actually paid, or the documented rule
   applied to a known cost. If none of those exist for a plant, write
   **"needs your price"** and leave it empty. An empty row costs her one
   question. A guessed row costs her the difference on a sale.
2. **Say where each number came from.** Kat cannot sanity check a list that
   looks equally authoritative all the way down. Mark which lines are hers and
   which are derived, every time.
3. **Never apply a flat percentage across a list.** On 28 September an 18% cut
   was applied to every plant at once. It undercut three prices a customer had
   paid five weeks earlier, put one plant below its own cost, and set another
   above a price Kat had already cut. Price moves are per plant, against the
   cost list and the sold-at record.

The cost list, the 4x rule, the sold-at floors and the non-round-numbers rule
all live on the Notion **🏷️ Pink Leaf Selling Prices** page. Read it before
quoting anything. The rule there says TC cost × 4 **for a plant with no price
yet**: read that literally, because a plant Kat already priced is not a gap to
fill.

**4x is a figure to bring her, not a price to quote (Kat, 3 Nov 2026).** She
rejected a 4x number on an expensive import as too high and set her own, well
under 2x. Her words: "What do we use that for? We use that to change." So on a
plant with no price, derive the 4x figure, show the arithmetic and the cost it
came from, and let her name the number. Do not hand a 4x result to a customer
as a quote, and never treat a price she set below 4x as an error to correct.
The numbers themselves stay on the Notion Selling Prices page, not here.

**Size tiers are the recovery when a quote went out too low.** Kat already
prices by specimen (Polly Pink grown 350 / baby 250; Watsoniana corm 620 /
TC 452). If a list price was set for a small plant and the customer picks the
most developed one, quoting that specimen at its own higher price is honest
and is existing practice. It is not the same as raising a price after the fact.

### Payments
- Chosen provider: **Meshulam (Grow)** (Israeli gateway; supports Israeli cards
  and Bit, and hosted payment pages / payment links that work from a static
  site). Updated 2026-06-15 by Kat; supersedes the earlier PayPlus pick.
- Current live flow: WhatsApp "Price Concierge" inquiry links plus bank transfer.
  Product schema carries real prices for Google rich results, but Offer URLs
  currently route to WhatsApp rather than a checkout.
- **Checkout built 2026-09-28, card switch off until Kat adds the key.** One
  checkout for plants and substrate. Card payment goes through Invoice4U
  (which clears via Meshulam and issues the receipt) from the Netlify
  Function `netlify/functions/checkout.mjs`. It prices orders from
  index.html's own tables on the server, via `netlify/lib/catalog.mjs`, which
  mirrors the parser in `tools/build_product_schema.py`: change both if the
  data shape changes. Switched on by the Netlify env var `I4U_API_KEY`;
  without it the card option is hidden and Bit/WhatsApp work as before.
  Shipping is `SHIPPING_FLAT_ILS` in index.html, read by page and server.
  **It is `null` since 2026-09-28:** the courier behind the 37 shekel rate
  stopped operating. With null, delivery orders are charged for the plants
  only and the studio arranges delivery. Put a number back only when Kat
  names a new courier and rate.
  The receipt email is the order record (order number, address, notes).
  Details and Kat's switch-on steps: `docs/competitor-audit-2026-09-28.md`.

### Deploy / dev environment notes
- **The live host is Netlify, not GitHub Pages.** `pinkleaf.co.il` is served by
  the Netlify project `pinkleaf` (team `kdtatt`,
  https://app.netlify.com/projects/pinkleaf). The domain's DNS does not point at
  GitHub Pages IPs.
- **Pushing to `main` does NOT deploy.** Checked 2026-09-19: the Netlify project
  is not building from the repo. Its published production deploy was created by
  a manual upload ("Deploy triggered by upload", no commit ref) dated
  2026-09-09. Every commit after that sat on `main` without reaching the site.
  Until someone links the repo in Netlify (Project configuration, Build and
  deploy, Link repository), a push has to be followed by an actual Netlify
  deploy.
- The old `pages build and deployment` workflow still runs green on every push
  to `main`. It proves nothing about the live site. Do not cite it as evidence
  that something shipped; check the Netlify project's current deploy instead.
- `netlify.toml` publishes the repo root with no build, so **everything in the
  repo is served**, internal files included. See the private data rules below
  before adding anything to the repo.
- **A cloud session can sometimes deploy, and it depends on that session's
  network policy. Check before promising it.** The route: call the Netlify
  connector's `deploy-site` with site id
  `ff87ce11-d61f-4812-9a2d-8b296653aad6`; it returns an `npx @netlify/mcp`
  command with a one-time proxy path, which `tools/deploy.sh` takes as its
  one argument. Deploy 6ade1d71eb7118a2346e14e5 shipped this way on 25 Oct
  2026 in about a minute.
  **It failed on 27 Oct 2026 in a different session**, twice, with
  `Failed to deploy site: TypeError: fetch failed`. The cause was not
  Netlify and not the repo: this session's egress policy blocked every
  Netlify host, so the upload leg had nowhere to go. The connector tool
  itself still answered, because that goes through the MCP proxy rather
  than direct egress, which makes the failure look like a Netlify problem
  when it is a sandbox one.
  **One command tells you which kind of session you are in, so run it
  before telling Kat a deploy is coming:**
  `curl -sS -o /dev/null -m 20 -w '%{http_code}\n' https://api.netlify.com/`
  A code means egress is open. `000` with a 403 CONNECT means it is
  blocked, the deploy is impossible from here, and the honest answer is
  that it is waiting on her Mac.
  The Mac route (`sh tools/deploy.sh`, which wraps
  `npx netlify-cli deploy --prod --dir .`, or dragging the folder onto the
  Deploys tab) always works. The lasting fix is still linking the repo in
  Netlify so a push deploys by itself, which would end this whole class of
  problem.
- **Always deploy from `main`, after merging.** On 25 Oct 2026 Kat found the
  live store wrong because 37 commits of her own corrections (prices, photos,
  plants taken off sale) sat on `claude/find-order-lists-chat-yxu11j` for two
  weeks, never merged and never deployed, while the Mac's clone was months
  behind. A branch is not done until it is on main and the deploy is green.
- **A cloud session CAN now confirm what is live, if its environment allows the
  domain.** This used to be impossible and the note here said so. On 17 Dec 2026
  a session created the personal environment `pinkleafoffical`, which allows
  `pinkleaf.co.il` plus Kat's three ChatGPT Sites apps, and fetched the live
  homepage for the first time. **Result that day: the live homepage matched
  `origin/main` exactly, so nothing was stranded on main.**
  This is now **point 1b of the health check**, which fetches the live homepage
  and compares it against `origin/main`. A session with no route to the domain
  skips the point and still passes, so do not read a skip as a failure.
  Compare normalised text, never a checksum: Netlify's pretty-URL
  post-processing rewrites href quoting and strips `.html` from internal links,
  so the deployed bytes never equal the committed bytes even when the content is
  identical. `normalise_html()` in `tools/health_check.py` handles both.
  The Netlify project's current deploy is still worth checking for the deploy
  time and who triggered it.
- The sandbox blocks most third-party hosts, so a cloud session renders the
  site WITHOUT the external CDNs a visitor gets. Tailwind was blocked this
  whole time, which means earlier visual checks were of an unstyled-ish page.
  Self-hosting Tailwind (above) fixed that for Tailwind; Firebase, confetti and
  Google Fonts are still blocked in the sandbox and load fine in production.
- Pushing from a cloud Claude session works fine.
- On the Mac, git sometimes gets a stuck `.git/index.lock` that blocks commits
  and pushes (this is what `fix_git_lock.command` on the Desktop clears). When a
  Mac session "can't push," that lock is the usual cause.

### Build scripts (run these, do not hand-edit what they own)

All of these run from the repo root and are idempotent.

- `python3 content/build-entries.py content/new-entries-YYYY-MM-DD.json`
  Wires a batch of encyclopedia entries into entries.json, standalone pages,
  footer links and the sitemap. Each entry needs a `short` field for the
  footer label.
- `python3 tools/build_product_schema.py`
  Regenerates all Product structured data from `ALL_STORE_ITEMS` and
  `ITEM_PRICES`, which are the store's source of truth. Run it after any
  price or status change, or the schema and the store drift apart again.
  Hand-written detail (description, SKU, Hebrew name) lives in the RICH map
  inside the script; price and availability deliberately cannot be set there.
- `python3 tools/build_index_pages.py`
  Regenerates `/encyclopedia/index.html` and `/articles/index.html` from
  entries.json and the article files. Run it after adding either.
- `python3 tools/build_hreflang.py`
  Maintains hreflang on the three genuine article translation pairs, and
  strips any hreflang that appears outside its managed block.
- `python3 tools/apply_seo_meta.py`
  Sets the Google title, description and og/twitter tags of every article and
  encyclopedia page from `tools/seo_meta.json`, and adds datePublished /
  dateModified from git. Edit the JSON, not the pages. Titles at most 60
  characters, Hebrew first on encyclopedia pages (Israeli buyers search in
  Hebrew). A new page is not done until it has a line in that JSON. Needs a
  full clone (`git fetch --unshallow`) for the dates.
- `python3 tools/optimize_images.py [--dry-run]`
  Caps photos at 1400px on the long edge, quality 85. Run it after adding
  images. Skips anything already under 150 KB.
- `sh tools/build_tailwind.sh`
  Regenerates `assets/pinkleaf-tailwind.css` from the utility classes used in
  index.html. Run it after adding a new Tailwind class, or that class will
  silently do nothing. The site used to load Tailwind's Play CDN, which their
  docs say is development only; it shipped about 360 KB of JS and built the
  stylesheet in the browser on every visit.
- `python3 tools/build_plant_db.py`
  Regenerates MASTER_DB in index.html from `tools/plant-db.csv`.
- `python3 tools/price_photo.py PHOTO PRICE [PHOTO PRICE ...] [--outdir DIR]`
  Puts a rose price badge on a plant photo for Kat to send. **Use this rather
  than writing the overlay by hand each time.** Her photos are Display P3 with
  an embedded colour profile; Pillow drops that profile on save unless it is
  carried across, and a file with no profile gets read as sRGB, which flattens
  every colour. A set of Atabapoense photos went out dim on 30 September for
  exactly this reason and the pinks, the whole reason anyone buys these plants,
  suffered most. The script preserves the profile and EXIF, and prints the
  worst pixel difference outside the badge so a regression shows as a number.

Gotcha worth knowing: the Humanizer hook rewrites long dashes inside any
file it touches, source code included. It once turned a script's own
dash-stripping helper into a plain-hyphen replacer. Build those characters
with `chr(0x2014)` rather than writing them literally or as an escape.

### Private data rules (HARD)

The site is a static HTML/JS build. Anything you put in `index.html` (or any
other file that gets deployed) ships to the public, even if it is not visually
rendered on the page. `view-source:` and browser dev tools reveal all of it.

Never write these into any file that deploys:

- **Acclimation / supply-chain state per plant.** Do NOT add fields like
  `acclimation: "in-transit"`, `"customs"`, `"deflasked"`, `"hardening"`,
  `"quarantine"` on store items, MASTER_DB entries, or anywhere else in the
  source. If a plant is not for sale, use `status: "coming"` and nothing more.
  The customer-facing badge only ever says "Coming Soon".
- **Cost basis / wholesale / margin numbers.** Retail price on offer schema is
  fine. Internal cost, MOQ, supplier invoice numbers, and margin math are not.
  A margin calculator (`tools/pricing-calculator.html`: base import cost,
  markup multiplier, acclimation loss buffer) was live on the site until
  2026-09-19 and has been deleted. It is still in the git history of a public
  repo, so treat the numbers in it as burned.
- **Customer names, phone numbers, addresses, WhatsApp threads, order history.**
  Aggregate anonymous stats are fine; individual records are never in source.
- **Supplier names on individual SKUs.** Min Hui, PlantHero, individual
  hobbyists, private growers. Fine in Notion, never in the deployed site.
- **Internal freight / customs / phyto costs and dates.**
- **Kat's personal contact info beyond what is already on the public page
  footer.**

If any past session left one of these in a deployed file, strip it. If you are
unsure whether something is safe to ship, default to NO and ask.

`netlify.toml` blocks `/tools/*`, `/content/*`, `/CLAUDE.md` and `/RESET.md`
with a 404, and `robots.txt` disallows the first two. That is a backstop for
working files, not a place to hide private data: the repo is public on GitHub,
so anything committed is readable there whether or not the site serves it.

Chat output rule: even when the user asks "is X live?", answer yes/no and give
a count. Do not paste the raw contents of the list into the chat unless the
user explicitly asks for the full contents. A chat transcript can be
screenshotted or shared; treat it like any other surface.

> If any decision above is wrong or out of date, correct it here so it stays
> correct for every future session.
