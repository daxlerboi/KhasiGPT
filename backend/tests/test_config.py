import os
import unittest
from unittest.mock import patch

from backend.app import config


class RuntimeConfigTests(unittest.TestCase):
    def test_paths_resolve_to_absolute_runtime_locations(self):
        self.assertTrue(config.APP_DIR.is_absolute())
        self.assertTrue(config.ROOT.is_absolute())
        self.assertTrue(config.WEB_DIR.is_absolute())
        self.assertTrue(config.DB_PATH.is_absolute())

    def test_nvidia_key_is_trimmed_and_read_dynamically(self):
        with patch.dict(os.environ, {"NVIDIA_API_KEY": "  test-secret  "}):
            self.assertEqual(config.get_nvidia_api_key(), "test-secret")

    def test_model_allowlist_ignores_empty_entries(self):
        with patch.dict(os.environ, {"AVAILABLE_MODELS": " model/a, ,model/b "}):
            self.assertEqual(config.get_available_models(), ["model/a", "model/b"])

    def test_numeric_settings_keep_existing_defaults(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(config.get_temperature(), 0.3)
            self.assertEqual(config.get_max_output_tokens(), 1800)

    def test_numeric_settings_read_environment(self):
        with patch.dict(os.environ, {"TEMPERATURE": "0.65", "MAX_OUTPUT_TOKENS": "2400"}):
            self.assertEqual(config.get_temperature(), 0.65)
            self.assertEqual(config.get_max_output_tokens(), 2400)


if __name__ == "__main__":
    unittest.main()
