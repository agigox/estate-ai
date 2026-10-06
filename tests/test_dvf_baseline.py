import unittest

import numpy as np
import pandas as pd

from notebooks.dvf_baseline import error_metrics, fit_baselines, predict_baselines


class DVFBaselineTests(unittest.TestCase):
    def training(self):
        return pd.DataFrame({"code_commune": ["78646"] * 20 + ["78001"],
                             "type_local": ["Maison"] * 20 + ["Appartement"],
                             "valeur_fonciere": [100.] * 19 + [467200000., 50.]})

    def test_training_medians_resist_one_extreme_price(self):
        model = fit_baselines(self.training())
        self.assertEqual(model["global"], 100.)
        self.assertEqual(model["local"], {("78646", "Maison"): 100.})

    def test_unknown_and_small_groups_fall_back(self):
        model = fit_baselines(self.training())
        x = pd.DataFrame({"code_commune": ["78646", "78001", "unknown"],
                          "type_local": ["Maison", "Appartement", "unknown"]})
        actual = predict_baselines(model, x)["commune_type_median"]
        np.testing.assert_array_equal(actual, [100., 50., 100.])

    def test_predictions_ignore_evaluation_labels(self):
        model = fit_baselines(self.training())
        x = self.training().copy()
        before = predict_baselines(model, x)
        x["valeur_fonciere"] = 1e12
        after = predict_baselines(model, x)
        for name in before:
            np.testing.assert_array_equal(before[name], after[name])

    def test_hand_calculated_errors(self):
        scores = error_metrics([10, 20, 30], [10, 10, 10])
        self.assertEqual(scores["mae_eur"], 10.)
        self.assertEqual(scores["median_absolute_error_eur"], 10.)
        self.assertEqual(scores["n"], 3)

    def test_invalid_inputs_fail(self):
        with self.assertRaises(ValueError):
            error_metrics([1, 2], [1])
        with self.assertRaises(ValueError):
            fit_baselines(self.training().iloc[:0])


if __name__ == "__main__":
    unittest.main()
