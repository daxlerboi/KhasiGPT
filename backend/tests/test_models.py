import unittest

from backend.app.models import _fallback_models, resolved_default_model


class ModelCatalogueTests(unittest.TestCase):
    def test_fallback_catalogue_has_provider_and_id(self):
        models = _fallback_models()
        self.assertTrue(models)
        self.assertTrue(all(item["id"] and item["provider"] and item["label"] for item in models))

    def test_default_model_prefers_configured_default(self):
        models = [{"id": "custom/model", "provider": "custom", "label": "model"}]
        self.assertEqual(resolved_default_model(models), "custom/model")

    def test_default_model_uses_preferred_model_when_configured_default_missing(self):
        models = [
            {"id": "other/model", "provider": "other", "label": "model"},
            {"id": "nvidia/nemotron-3.5-lightning-30b-a3b", "provider": "nvidia", "label": "nemotron"},
        ]
        self.assertEqual(resolved_default_model(models), "nvidia/nemotron-3.5-lightning-30b-a3b")

    def test_empty_catalogue_uses_configured_default(self):
        self.assertEqual(resolved_default_model([]), "nvidia/nemotron-3.5-lightning-30b-a3b")


if __name__ == "__main__":
    unittest.main()
