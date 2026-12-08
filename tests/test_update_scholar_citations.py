import importlib.util
import os
import tempfile
import unittest
from unittest.mock import patch

import yaml


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULE_PATH = os.path.join(ROOT, "bin", "update_scholar_citations.py")


def load_module():
    spec = importlib.util.spec_from_file_location("update_scholar_citations", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class TestUpdateScholarCitations(unittest.TestCase):
    def test_creates_output_when_no_existing_file(self):
        module = load_module()
        author_data = {
            "publications": [
                {
                    "pub_id": "pub-1",
                    "bib": {"title": "Sample paper", "pub_year": "2026"},
                    "num_citations": 7,
                }
            ]
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, "citations.yml")

            with patch.object(module, "OUTPUT_FILE", output_file), patch.object(
                module, "SCHOLAR_USER_ID", "abc123"
            ), patch.object(module.scholarly, "set_timeout"), patch.object(
                module.scholarly, "set_retries"
            ), patch.object(module.scholarly, "search_author_id", return_value={"id": "abc123"}), patch.object(
                module.scholarly, "fill", return_value=author_data
            ):
                module.get_scholar_citations()

            self.assertTrue(os.path.exists(output_file))
            with open(output_file, "r", encoding="utf-8") as handle:
                data = yaml.safe_load(handle)

            self.assertEqual(data["metadata"]["last_updated"], module.datetime.now().strftime("%Y-%m-%d"))
            self.assertEqual(data["papers"]["pub-1"]["citations"], 7)


if __name__ == "__main__":
    unittest.main()
