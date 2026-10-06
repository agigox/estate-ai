import unittest

from data.export_web_communes import commune_catalog


class CommuneCatalogTests(unittest.TestCase):
    def test_only_supported_public_names_are_exported(self):
        support = {"78646|Appartement": {"n": 30, "both_dependency_states": True},
                   "78001|Maison": {"n": 10, "both_dependency_states": True},
                   "78002|Maison": {"n": 30, "both_dependency_states": False}}
        rows = [{"code_commune": "78646", "nom_commune": "Versailles", "address": "private"},
                {"code_commune": "78001", "nom_commune": "Excluded"}]
        self.assertEqual(commune_catalog(support, rows), [{"code": "78646", "name": "Versailles"}])

    def test_missing_or_conflicting_names_fail(self):
        support = {"78646|Appartement": {"n": 30, "both_dependency_states": True}}
        with self.assertRaises(ValueError):
            commune_catalog(support, [])
        with self.assertRaises(ValueError):
            commune_catalog(support, [{"code_commune": "78646", "nom_commune": name}
                                     for name in ["Versailles", "Different"]])
