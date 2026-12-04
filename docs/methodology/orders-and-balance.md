# Battle order cost and the oil / paper balance estimate

Status: implemented in the back end (`wartrack/stages/money.py`, `wartrack/export.py`, `wartrack/stages/common.py`) and shown on the Oil & Paper page.
Everything here is either a **definition**, an **assumption** (A) or a **result** (R) of the rules below. Facts that were confirmed in the game are marked *confirmed*; the rest are inferred.

## 1. Symbols

| Symbol | Meaning |
|---|---|
| `b0` | oil or paper balance typed in Settings (the baseline) |
| `t0` | time of that reading (`asof`) |
| `t` | time of the estimate |
| `D` | the country's average development (from `country.getCountryById`) |
| `g` | government factor (section 2) |
| `C_order` | paper charged for one battle order |
| `T` | paper taken by money transfers sent after `t0` |
| `B`, `S` | oil or paper bought and sold by the government accounts after `t0` |
| `U_oil` | oil used by bunkers, bases, pacification centers and headquarters after `t0` |
| `U_paper` | recurring paper (alliance, sworn enemy, defensive pacts) taken at 00:00 UTC after `t0` |
| `L` | one-off law costs after `t0` (pacts, sworn enemy changes) |
| `H` | oil or paper held back by open sell orders |

## 2. Cost of one battle order

Definition:

```
C_order = floor( 20 * max(1, floor(D / 5)) * g )
```

- `20` is the High priority base in paper. **Assumption A1:** every order is High priority, because the API gives no priority. This makes the paper estimate high when an order was set at Medium or Low (for example an order set at Medium on 2 Dec was over-charged by 1,105 paper).
- `floor(D / 5)` is the development step. Example (*confirmed* against the game): Ireland has `D = 442.15`, so `floor(88.43) = 88` and a Republic's High order costs `20 * 88 * 1.25 = 2,200`.
- `g` depends on the government type (from the game wiki, partly confirmed):

| Government | `g` |
|---|---|
| Republic | 1.25 |
| Federation | 0.5 when the order is for an ally's or defensive-pact country's battle, else 1 |
| Homeland Front | 0 when defending its own (core) region, or retaking one of its own held by someone else; 2 when attacking elsewhere; else 1 |
| Others | 1 |

- A region is the country's **own** when the country is its core (original) country, not merely its current holder.
- *Confirmed by the owner:* updating an order costs nothing extra; resistance and tournament orders cost the same as a battle order.

## 3. Which orders are charged

An order is charged once (id `order:<country>:<battle>:<side>`) when it is first seen **after** the country's reading `t0`. "First seen" is the time a refresh or the 15-minute check first found it, not the time it was set.

- **A2:** an order is seen when it is still active at a check. An order set and removed between two checks is not seen.
- Since 4 Dec 2026 the orders in **every** active battle are read, not only the alliance's. Orders found in other countries' battles the first time that stage ran are **not charged**: their set time is unknown and they may predate the reading.

## 4. The balance estimate

For each item (oil and paper) with a reading `b0` at `t0`:

```
paper(t) = b0 - T + (B - S) - U_paper - L - sum(C_order) - H_paper
oil(t)   = b0 + (B - S) - U_oil - H_oil
```

- Transfers: paper per transfer is `money * r`, where `r = 0.5` inside the alliance and `1.0` to a country outside it (`agreements.json: paper_ratio`).
- Upkeep is added up as a step function: each reading of the hourly oil use (or daily paper use) holds until the next reading.
- Open sell orders: the game takes the amount out of the account when the order is placed (*inferred*), so `H` is held back only when the order was entered **after** `t0`. A balance read after the order already has it taken out. Sales filled after the order was entered are not taken off again.

**Intuition:** the estimate is the owner's last reading, moved by every flow the tracker can see. Anything it cannot see (orders set and removed between checks, an order's real priority, unrecorded in-game actions) is the error.

## 5. How far to trust it

Each new reading stores the estimate made just before it, so the real error is measured (the "estimate against reading" table on the Oil & Paper page). Known limits: priority (A1), unseen short-lived orders (A2), oil upkeep runs about 0-3% low in earlier checks (*inferred*).

## 6. Northern Ireland employee tax (comparison)

Billed tax is `wages * employee_tax_rate`, summed over the hours tracked. The game reports its own region figure per hour (`region.income.employeeIncomeTax`), which for a region held by another country is what the holder keeps after the share handed to the original country (10%; `conqueredRegionCoreTaxPercent`). Scaled to 100% it is `figure / (1 - 0.10)`. On 4 Dec 2026 the game's figure was 35.673 an hour (39.64 scaled) against 41.97 from our wages; the tax per worker agrees within about 2%, and the gap is mostly 57 more workers tracked than the game counts (inferred). Billing stays on wages × rate; the game's figure is shown for comparison.
