"""head.html、acts.txt、tail.html をつないで、ひとつ上のフォルダの index.html を作り直す。"""
from pathlib import Path
here = Path(__file__).resolve().parent
html = "".join((here / n).read_text(encoding="utf-8") for n in ("head.html", "acts.txt", "tail.html"))
(here.parent / "index.html").write_text(html, encoding="utf-8")
print("index.html を作りました", len(html), "文字")
