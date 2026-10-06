import unittest

import pandas as pd

from data.split_dvf import FEATURES, split_dvf


class SplitDVFTests(unittest.TestCase):
    def sample(self):
        return pd.DataFrame([
            dict(id_mutation=f"sale-{year}", date_mutation=f"{year}-12-31",
                 surface_reelle_bati=80, nombre_pieces_principales=4,
                 code_commune="78646", type_local="Maison",
                 has_dependency=False, valeur_fonciere=300000.0)
            for year in [2022, 2023, 2024, 2025]
        ])

    def test_partition_dates_counts_and_source_preservation(self):
        raw = self.sample()
        before = raw.copy(deep=True)
        parts = split_dvf(raw)
        self.assertEqual([len(p) for p in parts.values()], [2, 1, 1])
        self.assertLess(parts["train"].date_mutation.max(), parts["validation"].date_mutation.min())
        self.assertLess(parts["validation"].date_mutation.max(), parts["holdout"].date_mutation.min())
        pd.testing.assert_frame_equal(raw, before)

    def test_extreme_prices_retained_and_flags_not_features(self):
        raw = self.sample()
        raw.loc[0, "valeur_fonciere"] = 0.15
        raw.loc[3, "valeur_fonciere"] = 467200000
        parts = split_dvf(raw)
        self.assertEqual(parts["train"].iloc[0].valeur_fonciere, 0.15)
        self.assertTrue(parts["holdout"].iloc[0].price_review_flag)
        self.assertNotIn("price_review_flag", FEATURES)
        self.assertNotIn("valeur_fonciere", FEATURES)

    def test_invalid_candidates_rejected(self):
        for column, value in [("date_mutation", "2026-01-01"),
                              ("valeur_fonciere", float("inf")),
                              ("surface_reelle_bati", 0), ("code_commune", "75001"),
                              ("id_mutation", "sale-2023"), ("type_local", None)]:
            with self.subTest(column=column):
                raw = self.sample()
                raw.loc[0, column] = value
                with self.assertRaises(ValueError):
                    split_dvf(raw)

    def test_empty_partition_rejected(self):
        with self.assertRaises(ValueError):
            split_dvf(self.sample().iloc[:3])


if __name__ == "__main__":
    unittest.main()
