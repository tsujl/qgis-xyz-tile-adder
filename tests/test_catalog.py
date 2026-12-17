import importlib.util
from pathlib import Path
import unittest


CATALOG_PATH = Path(__file__).parents[1] / "japan_xyz" / "catalog.py"
SPEC = importlib.util.spec_from_file_location("xyz_catalog", CATALOG_PATH)
CATALOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CATALOG)


class CatalogTest(unittest.TestCase):
    def test_catalog_has_expected_size_and_unique_urls(self):
        self.assertEqual(84, len(CATALOG.TILES))
        self.assertEqual(len(CATALOG.TILES), len({tile.url for tile in CATALOG.TILES}))

    def test_every_tile_has_known_filter_values(self):
        for tile in CATALOG.TILES:
            self.assertIn(tile.region, CATALOG.REGIONS)
            self.assertIn(tile.publisher, CATALOG.PUBLISHERS)
            for tag in (tile.category, *tile.tags):
                self.assertIn(tag, CATALOG.TAGS)

    def test_search_index_is_bilingual_and_partial_match_friendly(self):
        gsi_hits = [tile for tile in CATALOG.TILES if "地理院" in CATALOG.tile_search_text(tile)]
        terrain_hits = [tile for tile in CATALOG.TILES if "terrain" in CATALOG.tile_search_text(tile)]
        self.assertGreaterEqual(len(gsi_hits), 20)
        self.assertGreaterEqual(len(terrain_hits), 10)

    def test_preview_urls_are_resolved(self):
        for tile in CATALOG.TILES:
            url = tile.preview_url()
            self.assertTrue(url.startswith("https://"))
            self.assertNotIn("{z}", url)
            self.assertNotIn("{x}", url)
            self.assertNotIn("{y}", url)
            self.assertNotIn("{-y}", url)


if __name__ == "__main__":
    unittest.main()
