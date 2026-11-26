"""Import one RxNorm Current Prescribable Content release into MediRadar."""

from __future__ import annotations

import argparse
import asyncio
from collections import defaultdict
from datetime import date
from pathlib import Path
import sys
from typing import Iterator

# Running a file under ``scripts/`` puts that directory, rather than the
# backend project root, on sys.path. Add the root so ``app`` imports resolve
# consistently for direct CLI runs and ``uv run``.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

CONCEPT_TYPES = {"SCD", "SBD", "SCDC", "SBDC", "IN", "PIN", "MIN", "BN", "DF", "DFG"}
PRODUCT_TYPES = {"SCD", "SBD"}
COMPONENT_TYPES = {"SCDC", "SBDC"}
INGREDIENT_TYPES = {"IN", "PIN", "MIN"}
BATCH_SIZE = 1_000


def find_rrf(root: Path, filename: str) -> Path:
    matches = list(root.rglob(filename))
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected exactly one {filename} below {root}; found {len(matches)}.")
    return matches[0]


def fields(line: str, expected: int, path: Path, line_number: int) -> list[str]:
    values = line.rstrip("\r\n").split("|")
    # RRF rows have a final delimiter, so split() yields one trailing empty field.
    if len(values) != expected + 1 or values[-1] != "":
        raise ValueError(f"Malformed RRF row at {path}:{line_number}: expected {expected} fields.")
    return values[:-1]


def has_cpc_flag(value: str) -> bool:
    return "4096" in value.split()


def read_concepts(path: Path, release: str) -> tuple[dict[str, dict], int]:
    concepts: dict[str, dict] = {}
    skipped = 0
    with path.open("r", encoding="utf-8", newline="") as stream:
        for line_number, line in enumerate(stream, 1):
            row = fields(line, 18, path, line_number)
            rxcui, language, preferred, sab, tty, name, suppress, cvf = (
                row[0], row[1], row[6], row[11], row[12], row[14], row[16], row[17]
            )
            if sab != "RXNORM" or tty not in CONCEPT_TYPES or language != "ENG" or not has_cpc_flag(cvf) or suppress in {"Y", "O"}:
                skipped += 1
                continue
            rank = (preferred == "Y", suppress == "N", bool(name))
            old = concepts.get(rxcui)
            if old is None or rank > old["_rank"]:
                concepts[rxcui] = {
                    "rxcui": rxcui,
                    "name": name,
                    "term_type": tty,
                    "source": sab,
                    "release": release,
                    "strength": None,
                    "selectable": tty in PRODUCT_TYPES,
                    "_rank": rank,
                }
    for record in concepts.values():
        record.pop("_rank")
    return concepts, skipped


def read_strengths(path: Path, concepts: dict[str, dict]) -> int:
    strengths: dict[str, set[str]] = defaultdict(set)
    skipped = 0
    with path.open("r", encoding="utf-8", newline="") as stream:
        for line_number, line in enumerate(stream, 1):
            row = fields(line, 13, path, line_number)
            rxcui, attribute, sab, value, suppress, cvf = row[0], row[8], row[9], row[10], row[11], row[12]
            if rxcui not in concepts or attribute != "RXN_STRENGTH" or sab != "RXNORM" or not has_cpc_flag(cvf) or suppress in {"Y", "O"}:
                skipped += 1
                continue
            if value.strip():
                strengths[rxcui].add(value.strip())
    for rxcui, values in strengths.items():
        concepts[rxcui]["strength"] = "; ".join(sorted(values))
    return skipped


async def execute_batches(session, model, records: Iterator[dict], conflict_columns: list[str], update_columns: list[str] | None = None) -> int:
    batch: list[dict] = []
    count = 0
    for record in records:
        batch.append(record)
        if len(batch) >= BATCH_SIZE:
            await upsert_batch(session, model, batch, conflict_columns, update_columns)
            count += len(batch)
            batch.clear()
    if batch:
        await upsert_batch(session, model, batch, conflict_columns, update_columns)
        count += len(batch)
    return count


async def upsert_batch(session, model, batch: list[dict], conflict_columns: list[str], update_columns: list[str] | None) -> None:
    from sqlalchemy.dialects.postgresql import insert as pg_insert

    statement = pg_insert(model).values(batch)
    if update_columns is None:
        statement = statement.on_conflict_do_nothing(index_elements=conflict_columns)
    else:
        statement = statement.on_conflict_do_update(
            index_elements=conflict_columns,
            set_={column: getattr(statement.excluded, column) for column in update_columns},
        )
    await session.execute(statement)


def relationship_records(path: Path, concepts: dict[str, dict], product_ingredients: dict[str, set[str]],
                         product_components: dict[str, set[str]], component_ingredients: dict[str, set[str]],
                         product_forms: dict[str, set[str]], release: str) -> Iterator[dict]:
    concept_types = {rxcui: concept["term_type"] for rxcui, concept in concepts.items()}
    with path.open("r", encoding="utf-8", newline="") as stream:
        for line_number, line in enumerate(stream, 1):
            row = fields(line, 16, path, line_number)
            rxcui1, rel, rxcui2, rela, sab, suppress, cvf = row[0], row[3], row[4], row[7], row[10], row[14], row[15]
            if sab != "RXNORM" or not has_cpc_flag(cvf) or suppress in {"Y", "O"} or not rxcui1 or not rxcui2:
                continue
            if rxcui1 not in concept_types or rxcui2 not in concept_types:
                continue
            type1, type2 = concept_types[rxcui1], concept_types[rxcui2]
            relation = rela or rel
            if relation in {"has_ingredient", "has_precise_ingredient", "has_ingredients"} and type2 in PRODUCT_TYPES and type1 in INGREDIENT_TYPES:
                product_ingredients[rxcui2].add(rxcui1)
            elif rela == "consists_of" and type1 in COMPONENT_TYPES and type2 in PRODUCT_TYPES:
                product_components[rxcui2].add(rxcui1)
            elif rela == "ingredient_of" and type1 in COMPONENT_TYPES and type2 in INGREDIENT_TYPES:
                component_ingredients[rxcui1].add(rxcui2)
            elif rela == "has_dose_form" and type1 in {"DF", "DFG"} and type2 in PRODUCT_TYPES:
                product_forms[rxcui2].add(rxcui1)
            yield {
                "rxcui1": rxcui1,
                "rxcui2": rxcui2,
                "rel": rel,
                "rela": rela,
                "source": sab,
                "release": release,
            }


async def import_dataset(directory: Path, release: str) -> dict[str, int]:
    from app.db.session import SessionFactory
    from app.models.doctor import Medicine, RxNormConcept, RxNormRelationship

    conso = find_rrf(directory, "RXNCONSO.RRF")
    rel = find_rrf(directory, "RXNREL.RRF")
    sat = find_rrf(directory, "RXNSAT.RRF")
    concepts, skipped_atoms = read_concepts(conso, release)
    skipped_attributes = read_strengths(sat, concepts)
    if not concepts:
        raise ValueError("No active English RxNorm Current Prescribable Content concepts were found.")

    product_ingredients: dict[str, set[str]] = defaultdict(set)
    product_components: dict[str, set[str]] = defaultdict(set)
    component_ingredients: dict[str, set[str]] = defaultdict(set)
    product_forms: dict[str, set[str]] = defaultdict(set)
    relations_imported = 0

    async with SessionFactory() as session:
        async with session.begin():
            await execute_batches(
                session, RxNormConcept, iter(concepts.values()), ["rxcui"],
                ["name", "term_type", "source", "release", "strength", "selectable"],
            )
            relations_imported = await execute_batches(
                session,
                RxNormRelationship,
                relationship_records(rel, concepts, product_ingredients, product_components, component_ingredients, product_forms, release),
                ["rxcui1", "rxcui2", "rel", "rela", "source", "release"],
            )

            medicine_rows = []
            for rxcui, concept in concepts.items():
                if concept["term_type"] not in PRODUCT_TYPES:
                    continue
                component_ids = product_components.get(rxcui, set())
                ingredients = set(product_ingredients.get(rxcui, set()))
                for component_id in component_ids:
                    ingredients.update(component_ingredients.get(component_id, set()))
                ingredient_names = sorted({concepts[item]["name"] for item in ingredients if item in concepts})
                form_names = sorted({concepts[item]["name"] for item in product_forms.get(rxcui, set()) if item in concepts})
                strength_values = sorted({concepts[item]["strength"] for item in component_ids if item in concepts and concepts[item]["strength"]})
                if concept["strength"]:
                    strength_values.append(concept["strength"])
                medicine_rows.append({
                    "code": f"rxnorm-{rxcui}",
                    "name": concept["name"],
                    "active_ingredient": ", ".join(ingredient_names),
                    "dosage": "; ".join(dict.fromkeys(strength_values)),
                    "form": ", ".join(form_names),
                    "therapeutic_class": "",
                    "rxnorm_rxcui": rxcui,
                    "rxnorm_tty": concept["term_type"],
                    "rxnorm_source": concept["source"],
                    "rxnorm_release": release,
                })
            medicine_count = await execute_batches(
                session, Medicine, iter(medicine_rows), ["rxnorm_rxcui"],
                ["name", "active_ingredient", "dosage", "form", "therapeutic_class", "rxnorm_tty", "rxnorm_source", "rxnorm_release"],
            )

    return {
        "concepts": len(concepts),
        "products": medicine_count,
        "relationships": relations_imported,
        "skipped_conso_rows": skipped_atoms,
        "skipped_sat_rows": skipped_attributes,
        "failed": 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Extracted RxNorm Current Prescribable Content directory")
    parser.add_argument("--release", required=True, help="Release date as YYYY-MM-DD (for example 2026-11-02)")
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error(f"Dataset directory does not exist: {args.directory}")
    try:
        date.fromisoformat(args.release)
    except ValueError:
        parser.error("--release must be a valid YYYY-MM-DD date.")

    try:
        counts = asyncio.run(import_dataset(args.directory, args.release))
    except Exception as exc:
        print(f"RxNorm import failed: {exc}", file=sys.stderr)
        print("imported=0 skipped=0 failed=1", file=sys.stderr)
        return 1
    print(
        "RxNorm import completed: "
        f"concepts_upserted={counts['concepts']} "
        f"products_upserted={counts['products']} "
        f"relationships_upserted={counts['relationships']} "
        f"skipped_conso_rows={counts['skipped_conso_rows']} "
        f"skipped_sat_rows={counts['skipped_sat_rows']} failed={counts['failed']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
