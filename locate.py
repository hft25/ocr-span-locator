"""Map half-open Page.text offsets to Indra line boxes."""
import argparse
from bisect import bisect_right
import json
import math
from pathlib import Path


def key(row):
    name, page = row["file"], row["page"]
    if not isinstance(name, str) or not name or type(page) is not int or page < 0:
        raise ValueError("expected file and zero-based integer page")
    return name, page


class PageIndex:
    def __init__(self, page):
        if page.get("source") == "error":
            raise ValueError("cannot index failed page")
        self.meta = {k: page[k] for k in ("source", "rotation", "vertical", "skew") if k in page}
        self.ends = []
        self.rows = []
        self.length = 0
        if not isinstance(page["lines"], list):
            raise ValueError("expected lines array")
        for i, line in enumerate(page["lines"]):
            text, box = line["text"], line["box"]
            if not isinstance(text, str) or not isinstance(box, list) or len(box) != 4:
                raise ValueError("expected text and xyxy box")
            if not all(type(v) in (int, float) and math.isfinite(v) for v in box):
                raise ValueError("invalid box coordinate")
            if box[0] > box[2] or box[1] > box[3]:
                raise ValueError("reversed box")
            # 空行占用分隔符，保留原始行号，但不为其建立可命中的区间。
            start = self.length + int(i > 0)
            self.length = start + len(text)
            if text:
                self.ends.append(self.length)
                self.rows.append((i, start, box))

    def locate(self, start, end):
        if type(start) is not int or type(end) is not int or not 0 <= start < end <= self.length:
            raise ValueError(f"expected 0 <= start < end <= {self.length}")
        hits = []
        # 跳过右端点等于查询起点的行，换行符没有对应的文字框。
        for j in range(bisect_right(self.ends, start), len(self.rows)):
            line, left, box = self.rows[j]
            if left >= end:
                break
            local = [max(0, start - left), min(end, self.ends[j]) - left]
            hits.append(dict(line=line, local=local, box=box))
        return hits


def resolve(pages, queries):
    index = {}
    for page in pages:
        k = key(page)
        if k in index:
            raise ValueError(f"duplicate page {k}")
        index[k] = PageIndex(page)
    for q in queries:
        k = key(q)
        if k not in index:
            raise ValueError(f"unknown page {k}")
        page = index[k]
        hits = page.locate(q["start"], q["end"])
        yield dict(file=k[0], page=k[1], start=q["start"], end=q["end"], hits=hits, **page.meta)


def records(path):
    with path.open(encoding="utf-8-sig") as stream:
        for n, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{n} expected JSON object")
            yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages", type=Path)
    parser.add_argument("queries", type=Path)
    args = parser.parse_args()
    try:
        for result in resolve(records(args.pages), records(args.queries)):
            print(json.dumps(result, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
