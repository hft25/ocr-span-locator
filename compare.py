"""Count list reads for 1,000 single-line queries. Index construction excluded."""
from locate import PageIndex


class Counted(list):
    reads = 0

    def __getitem__(self, i):
        self.reads += 1
        return super().__getitem__(i)


def compare(n=1000):
    page = {"lines": [dict(text="字", box=[0, i, 1, i + 1]) for i in range(n)]}
    idx = PageIndex(page)
    idx.rows, idx.ends = Counted(idx.rows), Counted(idx.ends)
    visits = 0
    for i in range(n):
        a, b = 2 * i, 2 * i + 1
        expected = []
        left = 0
        for j, row in enumerate(page["lines"]):
            visits += 1
            right = left + len(row["text"])
            if left < b and right > a:
                expected.append(dict(line=j, local=[0, 1], box=row["box"]))
            left = right + 1
        if idx.locate(a, b) != expected:
            raise AssertionError(i)
    print("queries", n, "scan", visits, "indexed rows", idx.rows.reads,
          "end reads", idx.ends.reads)


if __name__ == "__main__":
    compare()
