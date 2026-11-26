"""Generate the English MediRadar community-post corpus (synthetic, template-based).

Why: CoViNAR tweets cover India's COVID resources (beds, oxygen, plasma). The v1
model trained only on them labeled every English medicine-availability post NR.
This script produces in-domain English examples under the MediRadar label policy
(see LABEL_POLICY.md) so the model can learn the target task.

Leakage control:
- Every template belongs to exactly one split (train / validation / test).
- The test split uses medicines, cities and pharmacy names that never appear
  in train or validation. Test scores therefore measure generalization to
  unseen phrasings *and* unseen entities, not memorization.

Output: data/mediradar_english_synthetic.csv  (text, label, template_id, split)
"""
from __future__ import annotations

import csv
import hashlib
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "mediradar_english_synthetic.csv"
SEED = 42
VARIANTS_PER_TEMPLATE = 45

# ---------------------------------------------------------------- entity pools
POOLS = {
    "train": {
        "med": ["insulin", "metformin", "Glucophage", "levothyroxine", "Levothyrox", "amoxicillin", "Augmentin",
                "paracetamol", "Doliprane", "ibuprofen", "salbutamol", "Ventolin", "omeprazole", "amlodipine",
                "atorvastatin", "losartan", "prednisolone", "warfarin", "clopidogrel", "enoxaparin", "Lovenox",
                "methotrexate", "carbamazepine", "Depakine", "furosemide", "bisoprolol", "azithromycin",
                "cetirizine", "Novorapid", "Humalog", "Tegretol", "ciprofloxacin", "Zyrtec", "Coversyl"],
        "city": ["Tunis", "Sfax", "Sousse", "Ariana", "Bizerte", "Nabeul", "Monastir", "Gabes", "Kairouan",
                 "Ben Arous", "La Marsa", "Manouba", "Hammamet", "Medenine"],
        "pharm": ["Pharmacie Centrale", "the pharmacy near the hospital", "Pharmacie El Amal", "the night pharmacy",
                  "Pharmacie Ibn Sina", "the pharmacy on Avenue Habib Bourguiba", "my local pharmacy",
                  "Pharmacie Ennour", "the big pharmacy downtown"],
        "area": ["the medina", "the city centre", "the bus station", "the university", "the souk", "the clinic"],
    },
    "test": {
        "med": ["Lantus", "Lasix", "sertraline", "Plavix", "Spasfon", "gliclazide", "Kardegic", "Euthyrox",
                "Seretide", "Xarelto", "Keppra", "Eliquis", "Inexium", "Aerius"],
        "city": ["Mahdia", "Djerba", "Tozeur", "Jendouba", "Kasserine", "Gafsa", "Zaghouan", "Siliana"],
        "pharm": ["Pharmacie Errahma", "the pharmacy next to the mosque", "Pharmacie El Hana",
                  "the pharmacy by the market", "Pharmacie Les Oliviers"],
        "area": ["the port", "the old town", "the train station", "the main square"],
    },
}
COMMON = {
    "rel": ["my mother", "my father", "my son", "my daughter", "my grandmother", "my wife", "my husband",
            "my neighbour", "a friend", "my uncle", "my baby", "my diabetic dad"],
    "dose": ["500 mg", "850 mg", "1000 mg", "100 mcg", "50 mg", "5 mg", "10 mg", "20 mg", "40 mg", "1 g"],
    "n": ["2", "3", "4", "5", "6", "7", "10", "12"],
    "time": ["last week", "two weeks", "the start of the month", "Ramadan", "early October", "a month"],
    "hour": ["noon", "5pm", "this morning", "9am", "lunchtime"],
}

# ---------------------------------------------------------------- templates
# Label policy (summary): NEED = the poster (or someone) cannot obtain a medicine /
# reports it missing or out of stock. Available = medicine reported obtainable,
# including low stock and restocks. NR = no availability information (price,
# dosage, side effects, logistics, greetings, news).
TEMPLATES = {
    "NEED": [
        "Can't find {med} anywhere in {city}. Checked {n} pharmacies already.",
        "Does anyone know where I can get {med} in {city}? {rel} needs it urgently.",
        "{med} is out of stock in every pharmacy I visited in {city}.",
        "Looking for {med} {dose}, all pharmacies in {city} say there's a shortage.",
        "Urgent: need {med} for {rel}. None available in {city}.",
        "Week {n} without {med}. The pharmacist says no delivery is expected soon.",
        "Shortage of {med} again in {city}?? This is getting ridiculous",
        "Anyone have a lead on {med}? We've run out and can't refill it.",
        "No {med} at {pharm} in {city}, they told me the supplier hasn't delivered.",
        "Pharmacies in {city} have been out of {med} for {n} days now",
        "Help! {rel} is diabetic and we cannot find {med} anywhere",
        "Where can I buy {med} in {city}? Every place says it's unavailable",
        "{med} still unavailable in {city}. Is it in stock somewhere?",
        "I need {med} asap, tried {pharm} and two others, nothing",
        "They keep telling me {med} will arrive next week but it never does. Still missing in {city}",
        "Running low on {med} at home and no pharmacy in {city} has it",
        "Is there any pharmacy in {city} that still has {med}? Mine ran out",
        "Searching for {med} {dose}, not found in {city} or nearby",
        "{city}: {med} missing from all pharmacies around {area}",
        "Requesting help to locate {med} for {rel}, prescription in hand but no stock",
        "We are struggling to get {med}. Out of stock at every pharmacy we called",
        "Day {n} of searching for {med} in {city}. Nothing.",
        "Wasn't able to find {med} today either",
        "My pharmacy said {med} hasn't been available since {time}",
        "Can someone check if {med} is in stock in {city}? I couldn't find any",
        "Still can't get {med}. {rel} only has {n} days of doses left",
        "Out of {med} everywhere in {city}, who has some?",
        "Does anyone have spare {med}? Pharmacies in {city} are empty",
        "Haven't been able to get hold of {med} since {time}",
        "The pharmacist in {city} said there is a national shortage of {med}",
        "Went to {pharm} for {med} {dose}, sold out. Where else can I try?",
        "{rel} missed doses because {med} is impossible to find in {city}",
        "No luck finding {med} near {area}, any ideas?",
        "Is {med} discontinued? Not a single box in {city}",
        "Desperately looking for {med}, will drive anywhere around {city}",
        "Every pharmacy in {city} tells me the same thing: no {med}",
        "Ran out of {med} yesterday and {pharm} can't order it",
        "please help, need {med} {dose} for {rel}, can't find it",
    ],
    "Available": [
        "Found {med} at {pharm} in {city} today!",
        "{med} is back in stock at {pharm}, {city}.",
        "Good news: {pharm} in {city} received {med} this morning.",
        "Just bought {med} {dose} in {city}, they have plenty.",
        "For anyone looking: {med} available at {pharm} near {area}.",
        "Finally got {med} for {rel} after weeks of searching. {pharm}, {city}.",
        "{pharm} ({city}) has {med} in stock right now",
        "Restock alert: {med} arrived at pharmacies in {city}",
        "Got my {med} refill without any problem in {city}",
        "Update: {med} is no longer out of stock in {city}, picked it up today",
        "They still had a few boxes of {med} at {pharm}",
        "Only {n} boxes of {med} left at {pharm} in {city}, hurry",
        "{med} available again in {city}",
        "If you need {med}, {pharm} in {city} just got a delivery",
        "Confirming {med} is available at {pharm}, saw it on the shelf",
        "I was able to get {med} {dose} at {pharm} this afternoon",
        "No problem finding {med} in {city} this week",
        "Picked up {med} for {rel} at {pharm}, they had it",
        "{city} update: {med} in stock at most pharmacies",
        "The pharmacist told me they received a new batch of {med}",
        "The shortage of {med} seems over, found it easily in {city}",
        "Stock of {med} replenished at {pharm}",
        "{med} spotted at {pharm} near {area}, still on the shelf at {hour}",
        "Managed to get {med} today at {pharm}",
        "{pharm} has {med} {dose} and they are not limiting quantities",
        "Called {pharm} in {city}: they do have {med} in stock",
        "Supply of {med} is fine at {pharm}, they said deliveries are regular",
        "{med} {dose} available at {pharm}, bought two boxes",
        "Happy to report {pharm} in {city} has {med} again",
        "Low stock but available: {med} at {pharm}, {n} packs left",
        "{rel} got {med} today, {pharm} had it ready",
        "Heads up, {med} arrived at {pharm} near {area}",
        "Plenty of {med} at {pharm} in {city} as of {hour}",
        "{med} finally in pharmacies in {city}, I got mine",
        "{pharm} restocked {med}, just picked up a box",
        "You can find {med} at {pharm}, they have several boxes",
    ],
    "NR": [
        "How much does {med} cost in {city}?",
        "What's the usual dose of {med} for adults?",
        "Does {med} cause drowsiness?",
        "Can I take {med} with {med2}?",
        "Is {med} the same as {med2}?",
        "Reading about the side effects of {med}, has anyone experienced nausea?",
        "Should {med} be taken before or after meals?",
        "Good morning everyone from {city}!",
        "Thanks to the community for the help last week.",
        "Is {pharm} open on Sunday?",
        "Ministry announces new reimbursement rules for {med}",
        "How do I store {med}? Fridge or room temperature?",
        "My doctor switched me from {med} to {med2}, is that normal?",
        "What is {med} used for?",
        "Does CNAM reimburse {med}?",
        "The price of {med} went up again in {city}",
        "Anyone know a good pharmacy in {city} with friendly staff?",
        "Forgot to take my {med} yesterday, what should I do?",
        "Reminder: always check the expiry date on your {med}",
        "Is there a generic version of {med}?",
        "Can children take {med}?",
        "{pharm} in {city} offers free blood pressure checks this weekend",
        "The weather in {city} is crazy today",
        "How long does {med} take to work?",
        "{med} vs {med2} for blood pressure, thoughts?",
        "What's the difference between {dose} and the stronger dose of {med}?",
        "Is it safe to use {med} a month after the expiry date?",
        "I lost my prescription for {med}, can the doctor resend it?",
        "What are the opening hours of {pharm} in {city}?",
        "{rel} is allergic to {med}, what should the doctor know?",
        "Can I drink coffee while on {med}?",
        "New study published about {med} and heart health",
        "Does anyone know a good cardiologist in {city}?",
        "How do I use the {med} inhaler correctly?",
        "Is {med} safe during pregnancy?",
        "Welcome to all the new members from {city}",
    ],
}

EMOJI = ["", "", "", " 🙏", " 😞", " 🙌", " 👍", " !!", " ...", " #Tunisia", " pls"]


def noisy(text: str, rng: random.Random) -> str:
    """Social-media style variation: casing, punctuation, typos, emoji."""
    if rng.random() < 0.25:
        text = text.lower()
    if rng.random() < 0.3:
        text = text.rstrip(".!?")
    if rng.random() < 0.15 and len(text) > 20:  # one adjacent-character swap typo
        i = rng.randrange(5, len(text) - 2)
        if text[i].isalpha() and text[i + 1].isalpha():
            text = text[:i] + text[i + 1] + text[i] + text[i + 2:]
    text += rng.choice(EMOJI) if rng.random() < 0.35 else ""
    return text


def template_split(label: str, idx: int) -> str:
    """Deterministic ~70/15/15 split by template, stratified by label."""
    bucket = int(hashlib.sha256(f"{label}:{idx}:{SEED}".encode()).hexdigest(), 16) % 20
    return "train" if bucket < 14 else "validation" if bucket < 17 else "test"


def fill(template: str, pool: dict, rng: random.Random) -> str:
    med, med2 = rng.sample(pool["med"], 2)
    slots = {"med": med, "med2": med2, "city": rng.choice(pool["city"]), "pharm": rng.choice(pool["pharm"]),
             "area": rng.choice(pool["area"]), **{k: rng.choice(v) for k, v in COMMON.items()}}
    text = template.format(**slots)
    return text[0].upper() + text[1:]


def main():
    rng = random.Random(SEED)
    rows, seen = [], set()
    for label, templates in TEMPLATES.items():
        for idx, template in enumerate(templates):
            split = template_split(label, idx)
            pool = POOLS["test" if split == "test" else "train"]
            for _ in range(VARIANTS_PER_TEMPLATE):
                text = noisy(fill(template, pool, rng), rng)
                if text.casefold() in seen:
                    continue
                seen.add(text.casefold())
                rows.append({"text": text, "label": label, "template_id": f"{label}-{idx:02d}", "split": split})
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "label", "template_id", "split"])
        writer.writeheader()
        writer.writerows(rows)
    summary = {}
    for r in rows:
        summary.setdefault(r["split"], {}).setdefault(r["label"], 0)
        summary[r["split"]][r["label"]] += 1
    print(f"wrote {len(rows)} rows to {OUT.name}")
    for split in ("train", "validation", "test"):
        print(f"  {split:<10} {summary.get(split)}")


if __name__ == "__main__":
    main()
