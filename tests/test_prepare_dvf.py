import unittest

import pandas as pd

from data.prepare_dvf import prepare_dvf


class PrepareDVFTests(unittest.TestCase):
    def row(self, **overrides):
        row = dict(id_mutation="sale-1", date_mutation="2025-01-02",
                   code_departement="78", code_commune="78646",
                   nature_mutation="Vente", type_local="Maison", nombre_lots="0",
                   valeur_fonciere="300000", surface_reelle_bati="80",
                   nombre_pieces_principales="4")
        return row | overrides

    def test_valid_sale_and_source_preserved(self):
        raw = pd.DataFrame([self.row()])
        before = raw.copy(deep=True)
        result, report = prepare_dvf(raw)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0].code_commune, "78646")
        self.assertEqual(report["first_reason_counts"], {"retained": 1})
        pd.testing.assert_frame_equal(raw, before)

    def test_dependency_does_not_hide_multirow_sale(self):
        raw = pd.DataFrame([self.row(), self.row(type_local="Dépendance")])
        result, report = prepare_dvf(raw)
        self.assertTrue(result.empty)
        self.assertEqual(report["first_reason_counts"], {"multirow_transaction": 2})

    def test_identical_rows_are_not_silently_collapsed(self):
        result, _ = prepare_dvf(pd.DataFrame([self.row(), self.row()]))
        self.assertTrue(result.empty)

    def test_invalid_inputs_are_excluded(self):
        changes = [dict(valeur_fonciere="nan"), dict(valeur_fonciere="inf"),
                   dict(surface_reelle_bati="0"), dict(nombre_pieces_principales="-1"),
                   dict(nombre_lots="2"), dict(date_mutation="bad"),
                   dict(code_commune=""), dict(code_departement="75"),
                   dict(nature_mutation="Echange"), dict(id_mutation=None)]
        for change in changes:
            with self.subTest(change=change):
                result, report = prepare_dvf(pd.DataFrame([self.row(**change)]))
                self.assertTrue(result.empty)
                self.assertEqual(sum(report["first_reason_counts"].values()), 1)

    def test_extreme_positive_price_not_silently_removed(self):
        result, _ = prepare_dvf(pd.DataFrame([self.row(valeur_fonciere="100")]))
        self.assertEqual(len(result), 1)

    def test_missing_schema_fails(self):
        with self.assertRaises(ValueError):
            prepare_dvf(pd.DataFrame([{"id_mutation": "x"}]))


if __name__ == "__main__":
    unittest.main()
