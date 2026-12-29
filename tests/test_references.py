"""Cross-check first citation order, identifiers and the companion reference audit."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class References(unittest.TestCase):
    def test_reference_order_and_links(self):
        article = (ROOT / "manuscript/DRAFT.md").read_text(encoding="utf-8")
        body, refs = article.split("## References\n")
        audit = (ROOT / "docs/REFERENCE_AUDIT.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (\d+) \| (.+?) \| ", audit, re.M)
        ids = re.findall(r"^(\d+)\. .*?\[(doi:|arXiv:|github\.com/)([^\]]+)\]\(([^)]+)\)$", refs, re.M)
        cited = list(dict.fromkeys(re.findall(r"\[(\d+)\]", body)))
        self.assertEqual(len(ids), len(refs.strip().splitlines()))
        self.assertEqual(cited, [str(n) for n in range(1, len(ids) + 1)])
        self.assertEqual(cited, [row[0] for row in rows])
        self.assertEqual(cited, [ref[0] for ref in ids])
        self.assertEqual(len(set(ref[3] for ref in ids)), len(ids))
        for (_, cell), (number, scheme, identifier, link) in zip(rows, ids):
            with self.subTest(reference=number):
                base = {"doi:": "https://doi.org/", "arXiv:": "https://arxiv.org/abs/",
                        "github.com/": "https://github.com/"}[scheme]
                self.assertEqual(link, base + identifier)
                self.assertIn(f"({link})", cell)
