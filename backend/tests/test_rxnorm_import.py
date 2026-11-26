import tempfile
import unittest
from pathlib import Path

from scripts.import_rxnorm import fields, has_cpc_flag, read_concepts, read_strengths


class RxNormImportTests(unittest.TestCase):
    def test_rrf_fields_require_the_trailing_delimiter(self):
        self.assertEqual(fields("a|b|\n", 2, Path("fixture"), 1), ["a", "b"])
        with self.assertRaises(ValueError):
            fields("a|b\n", 2, Path("fixture"), 1)

    def test_cpc_flag_is_matched_as_a_complete_value(self):
        self.assertTrue(has_cpc_flag("4096"))
        self.assertTrue(has_cpc_flag("1024 4096"))
        self.assertFalse(has_cpc_flag("40960"))

    def test_concepts_keep_product_selectability_and_rxnorm_strength(self):
        # RXNCONSO's 18 columns: RXCUI, ..., LAT, ..., TS, ..., ISPREF, ...,
        # SAB, TTY, CODE, STR, ..., SUPPRESS, CVF.
        rows = [
            "123|ENG|x|x|x|x|Y|x|x|x|x|RXNORM|SCD|x|Example 10 MG tablet|x|N|4096|",
            "456|ENG|x|x|x|x|Y|x|x|x|x|RXNORM|SCDC|Example component|x|x|N|4096|",
            "789|ENG|x|x|x|x|Y|x|x|x|x|RXNORM|SBD|Suppressed product|x|x|Y|4096|",
        ]
        # RXNSAT's 13 columns: RXCUI, ..., ATN, SAB, ATV, SUPPRESS, CVF.
        sat_rows = [
            "123|x|x|x|x|x|x|x|RXN_STRENGTH|RXNORM|10 MG|N|4096|",
            "456|x|x|x|x|x|x|x|RXN_STRENGTH|RXNORM|10 MG|N|4096|",
        ]
        with tempfile.TemporaryDirectory() as directory:
            conso = Path(directory) / "RXNCONSO.RRF"
            sat = Path(directory) / "RXNSAT.RRF"
            conso.write_text("\n".join(rows) + "\n", encoding="utf-8")
            sat.write_text("\n".join(sat_rows) + "\n", encoding="utf-8")
            concepts, skipped = read_concepts(conso, "2026-11-02")
            skipped_strengths = read_strengths(sat, concepts)

        self.assertEqual(skipped, 1)
        self.assertEqual(skipped_strengths, 0)
        self.assertTrue(concepts["123"]["selectable"])
        self.assertFalse(concepts["456"]["selectable"])
        self.assertEqual(concepts["123"]["strength"], "10 MG")
        self.assertEqual(concepts["456"]["strength"], "10 MG")


if __name__ == "__main__":
    unittest.main()
