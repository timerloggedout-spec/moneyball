# QUE #5987 — live-feed validator inventory

Audit date: 2026-12-03  
Published baseline: `main` in `timerloggedout-spec/moneyball`  
Repair candidate: `chatgpt/wager-feeds-5987`

## Published baseline

The published feeds contain 30 card IDs and 693 pool rows.

### Card-reference inventory

| Pool wallet | Card ID | Moniker | Result |
|---|---|---|---|
| `pool:actuary-moneyball` | `actuary-moneyball` | Actuary · MoneyBall | Resolves |
| `pool:codehound` | `codehound` | `codeHound` | Resolves |
| `pool:devinforge` | `devinforge` | `devinForge` | Resolves |
| `pool:heyvern` | `heyvern` | `heyVern` | Resolves |

The remaining 689 pools have no `card_id` and no grandfathered card moniker. These are generic pools with no established card relationship. They are valid under the repaired validator semantics.

The published validator's old predicate, `p.get("card_id") not in card_ids`, treats each absent ID as `None` and emits 689 false-positive `unknown card None` errors. The repair checks only non-null explicit IDs and separately requires a resolvable ID for grandfathered rows carrying a card moniker.

**Actual unresolved card references: 0.**  
**Grandfathered card rows missing IDs: 0.**  
**Pools missing styles or receipts: 0.**

## Published freshness inventory

| Feed | Published `generated_at` | Result against 48-hour gate |
|---|---|---|
| `book-feed.json` | Missing | Failure |
| `pools-feed.json` | Missing | Failure |
| `wallets-feed.json` | Missing | Failure |
| `settlement-report.json` | Missing | Failure |
| `cards-feed.json` | `2026-12-02T12:58:30Z` | Within window on audit date |
| `proposals-feed.json` | `2026-12-02T12:58:30Z` | Within window on audit date |

Cards and proposals reach the 48-hour age boundary at `2026-12-04T12:58:30Z`; their source generators must refresh them before that boundary.

## Other validator surfaces

A structural pass over the published JSON found:
- Book schema, subject uniqueness, position references, expectation prior/posterior values, and B5 numeric-probability scan: clean.
- Cards schema, card-ID uniqueness, receipt-backed stats, honest null states, moniker graduation receipts, and receipt presence: clean.
- Proposals schema, chain validity, proof obligations, state/exit requirements, and probability-shaped-field scan: clean.
- Pools schema, styles, receipts, and explicit card references: clean.

## Repair candidate

The `chatgpt/wager-feeds-5987` Moneyball branch contains:
- The null-safe card-reference validator.
- Regenerated pools data: 693 rows from 717 ledger events, head sequence 717.
- Four resolved grandfathered card references and zero invalid explicit references.
- Timezone-aware `generated_at` stamps on book, pools, wallets, and settlement outputs.

The paired `chatgpt/wager-feeds-5987` monorepo branch stamps the canonical source book feed and synchronizes the dashboard pools mirror and fixture.

This inventory is a source-level/static audit. The Python validator and pytest suites remain pending execution; this document does not represent a successful runtime validator run.
