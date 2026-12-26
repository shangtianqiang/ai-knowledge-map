#!/usr/bin/env python3
"""从本机的 lucide-react 里取出网站用到的图标，写进 tools/icons.json。

只在 data/icons.json 用了新图标名时才需要运行：
    python3 tools/icons.py <某个项目>/node_modules/lucide-react
图标来自 Lucide（ISC 许可），图标名可在 https://lucide.dev/icons 查。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# 模板里直接写死的图标
UI = ["search", "target", "book-open", "layers", "pencil-line", "file-search", "footprints", "wrench", "image", "message-circle-more", "shield-check"]


def used():
    m = json.loads((ROOT / "data/icons.json").read_text("utf-8"))
    return sorted({*UI, *m["stages"], *m["roles"], *m["glossary"], *m["lessons"].values(), *m["cards"].values(),
                   *m["readers"].values(), *(n for b in m["lessonBody"].values() for v in b.values() for n in v)})


def svg(src):
    out = ""
    for tag, attrs in re.findall(r'\[\s*"(path|circle|rect|line|polyline|polygon|ellipse)",\s*\{(.*?)\}\s*\]', src, re.S):
        pairs = re.findall(r'(\w+):\s*"([^"]*)"', attrs)
        out += f"<{tag} " + " ".join(f'{k}="{v}"' for k, v in pairs if k != "key") + "/>"
    return out


if __name__ == "__main__":
    lib = Path(sys.argv[1]) / "dist/esm/icons"
    res = {}
    for n in used():
        f = lib / f"{n}.js"
        s = svg(f.read_text("utf-8")) if f.exists() else ""
        if not s:
            sys.exit(f"图标库里没有 {n}")
        res[n] = s
    (ROOT / "tools/icons.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"写入 {len(res)} 个图标")
