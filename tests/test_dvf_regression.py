import unittest

import numpy as np
import pandas as pd
import sklearn
from threadpoolctl import threadpool_limits

from notebooks.dvf_regression import FEATURES, build_model, verify_frozen_configuration


class DVFRegressionTests(unittest.TestCase):
    def test_frozen_configuration_rejects_changes(self):
        model = build_model()
        reference = {"features": list(FEATURES), "sklearn_version": sklearn.__version__,
                     "parameters": model.named_steps["regression"].get_params()}
        verify_frozen_configuration(model, reference)
        model.set_params(regression__max_iter=200)
        with self.assertRaises(ValueError):
            verify_frozen_configuration(model, reference)

    def sample(self):
        return pd.DataFrame({"surface_reelle_bati": list(range(20, 100)),
                             "nombre_pieces_principales": [3] * 80,
                             "code_commune": ["78646"] * 80,
                             "type_local": ["Maison"] * 80,
                             "has_dependency": [False, True] * 40})

    def test_unknown_category_and_training_only_vocabulary(self):
        train = self.sample()
        model = build_model()
        with threadpool_limits(limits=2):
            model.fit(train, train.surface_reelle_bati * 3000)
            new = train.iloc[:2].copy()
            new["code_commune"] = "78001"
            predictions = model.predict(new)
        self.assertEqual(predictions.shape, (2,))
        self.assertTrue(np.isfinite(predictions).all())
        encoder = model.named_steps["preprocessing"].named_transformers_["categories"]
        self.assertEqual(encoder.categories_[0].tolist(), ["78646"])

    def test_target_fields_are_dropped(self):
        train = self.sample()
        model = build_model()
        with threadpool_limits(limits=2):
            model.fit(train, train.surface_reelle_bati * 3000)
            before = model.predict(train)
            train["valeur_fonciere"] = 1e12
            train["price_review_flag"] = True
            np.testing.assert_array_equal(before, model.predict(train))
        self.assertNotIn("valeur_fonciere", FEATURES)
        self.assertFalse(model.named_steps["regression"].early_stopping)


if __name__ == "__main__":
    unittest.main()
