# MediRadar community-post label policy (English, v2)

One label per post, judged from the text alone.

| Label | Use when the post… | Examples |
|---|---|---|
| `NEED` | says a medicine cannot be obtained: out of stock, shortage, asking where to find it after failing, running out with no refill | "Can't find insulin anywhere in Sfax" · "Third pharmacy with no Keppra" |
| `Available` | says a medicine can be obtained: found, bought, back in stock, restocked, **low stock but still on the shelf** | "Ventolin back in stock at my pharmacy" · "Only 2 boxes left at Pharmacie Centrale" |
| `NR` | has no availability information: price, dosage, side effects, interactions, reimbursement, opening hours, greetings, news | "How much does Doliprane cost?" · "Is Plavix safe before dental work?" |

Rules for hard cases:
- Negated shortage ("no shortage anymore", "no problem finding it") → `Available`.
- A past search that ended in success ("finally got it after weeks") → `Available`.
- A price question about a missing medicine → `NEED` only if the post also says it cannot be found.
- Form mapping: `not_found` → `NEED`; `available` and `low_stock` → `Available`; `other` → usually `NR`, judged from the text.
