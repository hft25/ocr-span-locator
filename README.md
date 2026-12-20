# OCR Span Locator · 从引文偏移找回原页行框

我用这个离线工具把检索系统返回的字符区间定位到文档页面，供人工检查引用。它消费 Indra 格式的 JSONL，无需安装 OCR 引擎。

## 快速试用

Python 3.10+，仅标准库。在仓库根目录运行

```sh
python -B locate.py pages.jsonl queries.jsonl
python -B -m unittest -v
python -B compare.py
```

样例页的文本是 `证📌\n\n原文`。第一条查询 `[1,5)` 返回第 0 行的 `[1,2)` 和第 2 行的 `[0,1)`，对应 📌 和“原”。第二条 `[2,4)` 只含换行符，返回空的 `hits`。

## ✨ 改进点 (My Contributions)

- `locate.py` 以文件字符串及零基页码为键，一次建索引，多次查询。按非空行结束位置二分，随后只向前读取到查询终点。
- 以 Python Unicode 码点计数，保留空行、原始阅读顺序和行号。返回整行像素框及行内半开区间，可核对旋转页与竖排页。
- `test_locate.py` 穷举含中文、表情、组合字符和空行样例的所有非空区间。`compare.py` 对照自写全扫描并校验每次结果。

## 数据约定

页面每行一个对象，至少有 `file`、`page`、`lines`，每行文字包含 `text` 和 `box`（x0、y0、x1、y1）。查询含 `file`、`page`、`start`、`end`。偏移针对原始各行以单个 LF 连接的文本，满足 `0 ≤ start < end ≤ 文本长度`。Markdown、UTF-8 字节、UTF-16 单元或规范化后的偏移需先转换。

结果按查询次序逐行输出，透传已有的 source、rotation、skew、vertical。框沿用输入坐标系，未反算到原扫描图，也不提供单字像素边界。重复页、失败页、页码缺失或越界等输入错误会中止并退出 2，之前的输出可能已写出。正常退出 0。

建索引占用与总行数成正比的空间。每页 L 行、命中 K 行，单次查询 O(log L + K)。在 1,000 行各查一次的合成对照中，全扫描访问 1,000,000 行，索引访问 1,999 条行记录及 10,978 个端点（Python 3.10.9，不含建索引）。这是操作计数，不代表实际延迟。欢迎用脱敏样例补充测试。

## 来源与许可

个人独立实现，[MIT](LICENSE) © 2026 hft25。格式参考 [datalab-to/indra](https://github.com/datalab-to/indra/tree/94bc666fdfd418a26e4008afc7897bf2cd6e37dc) 的 Page.text 与 CLI。上游代码和 Tiny 权重采用 Apache-2.0，默认模型权重采用修改版 OpenRAIL-M。本项目没有复制上游代码或分发模型。
