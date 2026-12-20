import unittest

from locate import PageIndex, resolve


def page_of(*texts):
    return dict(file="a", page=0, rotation=90, lines=[
        dict(text=s, box=[0, 1000 - i, 1, 1001 - i]) for i, s in enumerate(texts)
    ])


class LocatorTests(unittest.TestCase):
    def test_all_intervals(self):
        texts = ["", "中📌", "", "e\u0301", "末", ""]
        page = page_of(*texts)
        idx = PageIndex(page)
        joined = "\n".join(texts)
        self.assertEqual(idx.length, len(joined))
        for a in range(len(joined)):
            for b in range(a + 1, len(joined) + 1):
                expected = []
                pos = 0
                for i, s in enumerate(texts):
                    selected = [k for k in range(len(s)) if a <= pos + k < b]
                    if selected:
                        expected.append(dict(line=i, local=[selected[0], selected[-1] + 1],
                                             box=page["lines"][i]["box"]))
                    pos += len(s) + 1
                self.assertEqual(idx.locate(a, b), expected)

    def test_page_identity(self):
        p = page_of("甲")
        pages = [p, dict(p, file="b", vertical=True, rotation=0), dict(p, page=1)]
        queries = [dict(file=x["file"], page=x["page"], start=0, end=1) for x in pages]
        results = list(resolve(pages, queries))
        self.assertEqual([r["rotation"] for r in results], [90, 0, 90])
        self.assertTrue(results[1]["vertical"])
        self.assertEqual(results[2]["page"], 1)

    def test_bad_pages(self):
        p = page_of("a")
        with self.assertRaises(ValueError):
            list(resolve([p, p], []))
        with self.assertRaises(ValueError):
            list(resolve([p], [dict(file="a", page=1, start=0, end=1)]))
        with self.assertRaises(ValueError):
            PageIndex(dict(p, source="error"))
        p["lines"][0]["box"] = [2, 0, 1, 0]
        with self.assertRaises(ValueError):
            PageIndex(p)

    def test_bounds(self):
        for a, b in [(-1, 1), (0, 0), (0, 2), (False, 1), (0, 1.0)]:
            with self.assertRaises(ValueError):
                PageIndex(page_of("a")).locate(a, b)
        with self.assertRaises(ValueError):
            PageIndex(page_of()).locate(0, 1)
