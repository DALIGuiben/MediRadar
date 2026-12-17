from uuid import uuid4
import unittest

from app.services.pharmacy_finder import distance_km, optimize_cover


class PharmacyFinderPolicyTest(unittest.TestCase):
    def test_haversine_returns_straight_line_kilometers(self):
        self.assertAlmostEqual(distance_km(36.8, 10.18, 36.8, 10.18), 0)
        self.assertAlmostEqual(distance_km(0, 0, 0, 1), 111.2, delta=0.5)

    def test_set_cover_minimizes_stops_then_distance(self):
        med_a, med_b, med_c = (uuid4() for _ in range(3))
        rows = [
            {"distance_km": 12, "medications": [
                {"medicine_id": str(med_a), "status": "available"},
                {"medicine_id": str(med_b), "status": "available"},
            ]},
            {"distance_km": 2, "medications": [{"medicine_id": str(med_a), "status": "available"}]},
            {"distance_km": 3, "medications": [
                {"medicine_id": str(med_b), "status": "low_stock"},
                {"medicine_id": str(med_c), "status": "available"},
            ]},
        ]
        result = optimize_cover(rows, [med_a, med_b, med_c])
        self.assertEqual(result["pharmacy_indexes"], [1, 2])
        self.assertTrue(result["complete"])
        self.assertEqual(result["uncovered_medication_ids"], [])

    def test_stale_and_unknown_stock_do_not_count_as_coverage(self):
        med = uuid4()
        result = optimize_cover([
            {"distance_km": 1, "medications": [{"medicine_id": str(med), "status": "stale"}]},
            {"distance_km": None, "medications": [{"medicine_id": str(med), "status": "unknown"}]},
        ], [med])
        self.assertEqual(result["pharmacy_indexes"], [])
        self.assertEqual(result["uncovered_medication_ids"], [str(med)])


if __name__ == "__main__":
    unittest.main()
