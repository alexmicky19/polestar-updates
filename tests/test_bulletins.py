import json
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import scrape  # noqa: E402


def _qb(number, text):
    return {"qbNumber": number, "title": f"QB-{number}",
            "content": f"<div><h1>QB-{number}</h1><p>{text}</p></div>"}


class BulletinTests(unittest.TestCase):
    def test_bulletin_text_drops_title(self):
        self.assertEqual(scrape.bulletin_text("<h1>QB-1</h1><p>One</p><p>Two</p>"), ["One", "Two"])

    def test_merges_markets_prefers_english_and_skips_ignored(self):
        index = {"content": [{"marketId": "de", "url": "de"}, {"marketId": "uk", "url": "uk"}]}
        docs = {
            "de": {"qualityBulletins": [_qb("RP1", "Deutsch")]},
            "uk": {"qualityBulletins": [_qb("RP1", "English"), _qb("123456", "QB test"),
                                        _qb("29998", "Volvo recall")]},
        }

        def fake_fetch(url):
            return json.dumps(index if "quality-info-bundle" in url else docs[url])

        with mock.patch.object(scrape, "fetch", side_effect=fake_fetch):
            result = scrape.fetch_incar_bulletins("P319")
        self.assertEqual(result, [{"qb": "RP1", "markets": ["de", "uk"],
                                   "title": "QB-RP1", "text": ["English"]}])


if __name__ == "__main__":
    unittest.main()
