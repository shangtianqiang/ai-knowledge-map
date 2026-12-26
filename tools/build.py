#!/usr/bin/env python3
"""用 data/ 和 tools/templates/ 生成网站页面。

生成：index.html、知识卡片.html、自测.html、404.html
更新：lessons/ 里 18 节课的 akm:top / akm:end / akm:foot 标记之间的内容，以及正文条目上的图标（akm-ic，文字不动）
用法：python3 tools/build.py
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TPL = ROOT / "tools/templates"
rd = lambda p: Path(p).read_text("utf-8")
cur = json.loads(rd(ROOT / "data/curriculum.json"))
raw = json.loads(rd(ROOT / "data/cards.json"))
quiz = json.loads(rd(ROOT / "data/quiz.json"))
esc = lambda s: html.escape(s, quote=True)
CARDS_PAGE, QUIZ_PAGE = "知识卡片.html", "自测.html"
DAY = re.compile(r"第 ?(\d+) ?天")
days = {c["day"] for c in raw}

# ---------- 迷你 Markdown ----------
def inline(t, day):
    t = html.escape(t, quote=False)
    codes = []
    t = re.sub(r"`([^`\n]+)`", lambda m: codes.append(m[1]) or f"\x00{len(codes)-1}\x00", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = t.replace("**", "")

    def link(m):
        n = int(m[1])
        fix = cur["refFix"].get(str(day), {})
        if str(n) in fix:
            n = fix[str(n)]
            if n is None:
                return m[0]
        if n not in days or n == day:
            return m[0]
        return f'<a href="#d{n}">第 {n} 天</a>'

    t = DAY.sub(link, t)
    return re.sub("\x00(\\d+)\x00", lambda m: f"<code>{codes[int(m[1])]}</code>", t)


ITEM = re.compile(r"^(\s*)(?:([-*•])|(\d+)[.、])\s+(.*)$")


def md(text, day):
    return blocks(text.replace("\r", "").replace("\t", "  ").split("\n"), day)


def blocks(L, day):
    out, i = [], 0
    ind = lambda s: len(s) - len(s.lstrip())
    while i < len(L):
        s = L[i]
        if not s.strip():
            i += 1
            continue
        m = re.match(r"^\s*#{1,6}\s+(.*)$", s)
        if m:
            out.append(f"<h3>{inline(m[1].replace('**', ''), day)}</h3>")
            i += 1
            continue
        if s.lstrip().startswith(">"):
            q = []
            while i < len(L) and L[i].lstrip().startswith(">"):
                q.append(re.sub(r"^\s*> ?", "", L[i]))
                i += 1
            out.append(f"<blockquote>{blocks(q, day)}</blockquote>")
            continue
        m = ITEM.match(s)
        if m:
            base, ordered = len(m[1]), bool(m[3])
            start, items = m[3], []
            while i < len(L):
                m = ITEM.match(L[i])
                if not (m and len(m[1]) == base and bool(m[3]) == ordered):
                    break
                body = [m[4]]
                i += 1
                while i < len(L):
                    if not L[i].strip():
                        j = i
                        while j < len(L) and not L[j].strip():
                            j += 1
                        if j < len(L) and ind(L[j]) > base:
                            body.append("")
                            i = j
                            continue
                        break
                    if ind(L[i]) > base:
                        body.append(L[i])
                        i += 1
                    else:
                        break
                rest = [x for x in body[1:]]
                pad = min((ind(x) for x in rest if x.strip()), default=0)
                sub = blocks([x[pad:] for x in rest], day) if rest else ""
                items.append(f"<li>{inline(body[0], day)}{sub}</li>")
                # 同一列表的条目之间允许空行
                j = i
                while j < len(L) and not L[j].strip():
                    j += 1
                m2 = ITEM.match(L[j]) if j < len(L) else None
                if m2 and len(m2[1]) == base and bool(m2[3]) == ordered:
                    i = j
            tag = "ol" if ordered else "ul"
            st = f' start="{start}"' if ordered and start != "1" else ""
            out.append(f"<{tag}{st}>{''.join(items)}</{tag}>")
            continue
        m = re.match(r"^\s*\*\*([^*]+)\*\*[：:]?\s*$", s)
        if m:
            if len(m[1]) <= 34 and not re.search(r"[。！？]$", m[1]):
                out.append(f"<h4>{inline(m[1], day)}</h4>")
            else:
                out.append(f"<p>{inline(s.strip(), day)}</p>")
            i += 1
            continue
        p = []
        while i < len(L) and L[i].strip() and not ITEM.match(L[i]) and not re.match(r"^\s*(#{1,6}\s|>)", L[i]):
            if p and re.match(r"^\s*\*\*[^*]+\*\*[：:]?\s*$", L[i]):
                break
            p.append(inline(L[i].strip(), day))
            i += 1
        out.append(f"<p>{'<br>'.join(p)}</p>")
    return "".join(out)


# ---------- 整理卡片 ----------
def summary(c):
    s = cur["summaries"].get(str(c["day"]))
    if not s:
        t = c["explain"]
        m = (re.search(r"一句话总结\**\s*[：:]\s*(.+)", t)
             or re.search(r"一句话定义\**\s*\n+(.+?)(?:\n|$)", t)
             or re.search(r"一句话[^：:\n]{0,8}[：:]\s*(.+)", t))
        s = m[1] if m else t.split("\n")[0]
        s = re.sub(r"[*`]", "", s).strip()
        if len(s) > 90 and "。" in s[:-1]:
            s = s[: s.index("。") + 1]
    return s


def split_name(c):
    m = re.match(r"^(.*?)\s*（(.+)）$", c["name"])
    name, en = (m[1], m[2]) if m else (c["name"], "")
    return cur["names"].get(str(c["day"]), name), en


stages, place, unplaced = cur["stages"], {}, []
for i, s in enumerate(stages):
    if "groups" not in s:
        s["groups"] = [{"name": "", "cards": s["cards"]}]
    for g in s["groups"]:
        for d in g["cards"]:
            if d in place:
                sys.exit(f"第 {d} 天在 curriculum.json 里出现了两次")
            if d not in days:
                sys.exit(f"curriculum.json 里的第 {d} 天在 cards.json 中不存在")
            place[d] = i
unplaced = sorted(days - set(place))
if unplaced:
    stages[-1]["groups"].append({"name": "最近新增", "cards": unplaced})
    for d in unplaced:
        place[d] = len(stages) - 1
    print("提示：以下卡片还没有编排，先放在最后一站「最近新增」：", unplaced)

size = {c["day"]: len(c["explain"] + c["cases"] + c["links"]) for c in raw}
cards = {}
for c in raw:
    n, en = split_name(c)
    cards[c["day"]] = {"d": c["day"], "n": n, "en": en, "s": summary(c), "g": place[c["day"]], "t": c["date"],
                       "x": md(c["explain"], c["day"]), "c": md(c["cases"], c["day"]), "l": md(c["links"], c["day"])}
back = {d: [] for d in cards}
for d, c in cards.items():
    for n in dict.fromkeys(int(x) for x in re.findall(r'href="#d(\d+)"', c["l"])):
        back[n].append(d)
for d, c in cards.items():
    c["b"] = back[d][-8:]

lessons = {l["id"]: l for l in cur["lessons"]}
lstage = {}
for i, s in enumerate(stages):
    for l in s["lessons"]:
        lstage[l] = i
assert set(lstage) == set(lessons), "有课程没有编排进路线"
for l in lessons.values():
    assert (ROOT / l["file"]).exists(), l["file"]
assert len(quiz) == len(stages), "自测题的站数和路线不一致"
for i, qs in enumerate(quiz):
    for q in qs:
        assert 0 <= q["a"] < len(q["o"]) and len(set(q["o"])) == len(q["o"]), q["q"]
        for r in q["ref"]:
            assert r in lessons or r in cards, r

seq = [s["lessons"] + [d for g in s["groups"] for d in g["cards"]] for s in stages]
key = lambda x: x if isinstance(x, str) else f"d{x}"
href = lambda x: lessons[x]["file"] if isinstance(x, str) else f"{CARDS_PAGE}#d{x}"
up = lambda u: u.removeprefix("lessons/") if u.startswith("lessons/") else "../" + u  # 课程页在 lessons/ 里，链接要换个写法
title = lambda x: lessons[x]["name"] if isinstance(x, str) else cards[x]["n"]
NL, NC, NS = len(lessons), len(cards), len(stages)
LATEST = max(c["date"] for c in raw)
UPDATED = "{}年{}月{}日".format(*(int(x) for x in LATEST.split("-")))


def fill(t, **kw):
    kw = dict(CSS=rd(TPL / "base.css"), WIDE=rd(TPL / "wide.css"), ICONCSS=rd(TPL / "icons.css"), CORE=rd(TPL / "core.js"), NL=NL, NC=NC, NS=NS, UPDATED=UPDATED,
              NQ=sum(map(len, quiz)), **kw)
    t = re.sub(r"/\*@(\w+)\*/|<!--@(\w+)-->|@@(\w+)@@", lambda m: str(kw[m[1] or m[2] or m[3]]), t)
    return t


# 页脚的平台图标和公众号二维码
SOCIAL = rd(TPL / "social.html").strip()
SOCIAL_HOME = SOCIAL.replace("@@UP@@", "")
SOCIAL_LESSON = SOCIAL.replace("@@UP@@", "../")

js = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/").replace("<!--", "<\\!--")
STAGE_JS = [{"n": s["name"], "c": s["color"], "goal": s["goal"], "l": s["lessons"],
             "g": [[g["name"], g["cards"]] for g in s["groups"]]} for s in stages]
LESSON_JS = {k: {"n": v["name"], "f": v["file"], "s": v["sum"]} for k, v in lessons.items()}

# ---------- 首页 ----------
IC, ICONS = json.loads(rd(ROOT / "data/icons.json")), json.loads(rd(ROOT / "tools/icons.json"))
ic = lambda n: f'<svg class="ic" aria-hidden="true"><use href="#i-{n}"/></svg>'
# 新卡片还没配图标时，用所在站的图标
icon_of = lambda x: IC["lessons"][x] if isinstance(x, str) else IC["cards"].get(str(x)) or IC["stages"][cards[x]["g"]]


def sprite(t, more=()):
    """把页面里用到的图标收成一份，放在 body 开头。more 是脚本里才用到的图标"""
    names = sorted({*re.findall(r'href="#i-([\w-]+)"', t), *more})
    return t.replace("<!--SPRITE-->", '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><!-- 图标：Lucide，ISC 许可 -->'
                     + "".join(f'<symbol id="i-{n}" viewBox="0 0 24 24">{ICONS[n]}</symbol>' for n in names) + "</svg>")


rows = []
for i, s in enumerate(stages):
    cells = "".join(
        f'<a class="cell{" cell-l" if isinstance(x, str) else ""}" data-id="{key(x)}" href="{esc(href(x))}" '
        f'aria-label="{esc(("专题课 " + x[1:] + " · " if isinstance(x, str) else f"第 {x} 天 · ") + title(x))}"></a>' for x in seq[i])
    rows.append(f'<div class="map-row"><a class="map-name" href="#s{i+1}"><b>{i+1:02d}</b>{ic(IC["stages"][i])}{esc(s["name"])}</a><div class="cells">{cells}</div></div>')
# 最长一站折合多少个小格（专题课的格子宽 1.85 倍），页面按它算格子宽度，保证每站一行
map_n = max(-int(-sum(1.85 if isinstance(x, str) else 1 for x in q) // 1) for q in seq)

route = []
for i, s in enumerate(stages):
    ls = "".join(
        f'<a class="path-card" data-id="{x}" href="{esc(lessons[x]["file"])}" style="--pc:{lessons[x]["color"]}">'
        f'<span class="p-top"><span class="p-no">{x[1:]}</span><span class="p-tag">{esc(lessons[x]["tag"])}</span><span class="p-ic">{ic(icon_of(x))}</span></span>'
        f'<h3>{esc(lessons[x]["name"])}</h3><p>{esc(lessons[x]["sum"])}</p>'
        f'<span class="p-go"><span class="p-act">开始阅读</span><span class="p-time">约 {lessons[x]["min"]} 分钟</span></span></a>' for x in s["lessons"])
    gs = ""
    for g in s["groups"]:
        li = "".join(f'<li><a data-id="d{d}" href="{CARDS_PAGE}#d{d}"><i>{ic(icon_of(d))}</i><span><b>{esc(cards[d]["n"])}</b>{esc(cards[d]["s"])}</span></a></li>' for d in g["cards"])
        gs += f'<h4 class="st-h">{ic("layers")}{esc(g["name"] or "知识卡片")}<span>{len(g["cards"])} 张</span></h4><ul class="k-list">{li}</ul>'
    can = "".join(f"<li>{esc(x)}</li>" for x in s["can"])
    mins = sum(lessons[x]["min"] for x in s["lessons"]) + sum(size[d] for g in s["groups"] for d in g["cards"]) / 400
    lh = f'<h4 class="st-h">{ic("book-open")}专题课<span>{len(s["lessons"])} 课</span></h4><div class="path-grid">{ls}</div>' if ls else ""
    count = (f'{len(s["lessons"])} 课 · ' if ls else "") + f'{len(seq[i]) - len(s["lessons"])} 张卡片'
    route.append(f'''<details class="stage" id="s{i+1}" data-stage="{i}" style="--sc:{s["color"]}"{" open" if i == 0 else ""}>
  <summary><span class="st-no"><b>{i+1:02d}</b><span class="st-ic">{ic(IC["stages"][i])}</span></span><span class="st-t"><strong>{esc(s["name"])}</strong><em>{esc(s["goal"])}</em></span><span class="st-p"><span class="st-c" data-total="{len(seq[i])}">{count}</span><span class="bar"><i></i></span></span><span class="plus">+</span></summary>
  <div class="st-body"><div class="st-can"><h4>{ic("target")}学完这一站，你能</h4><ul>{can}</ul><p>全部读完约 {round(mins/10)*10} 分钟。{"时间有限时，先读专题课。" if ls else ""}</p></div>
  {lh}{gs}
  <a class="btn btn-ghost btn-sm st-quiz" href="{QUIZ_PAGE}#s{i+1}">{ic("pencil-line")}做第 {i+1} 站自测（{len(quiz[i])} 题）→</a></div>
</details>''')

roles_tab = "".join(f'<button type="button" role="tab" id="rt{i}" aria-controls="rp{i}" aria-selected="{"true" if i == 0 else "false"}"{"" if i == 0 else " tabindex=-1"}>{ic(IC["roles"][i])}{esc(r["name"])}</button>' for i, r in enumerate(cur["roles"]))
roles_pan = ""
for i, r in enumerate(cur["roles"]):
    li = "".join(f'<li><a data-id="{key(x)}" href="{esc(href(x))}" style="--sc:{stages[cards[x]["g"]]["color"] if isinstance(x, int) else lessons[x]["color"]}"><i></i><span>{esc(title(x))}</span><em>{"专题课" if isinstance(x, str) else "卡片"}</em>{ic(icon_of(x))}</a></li>' for x in r["steps"])
    roles_pan += f'<div role="tabpanel" id="rp{i}" aria-labelledby="rt{i}"{"" if i == 0 else " hidden"}><p>{esc(r["who"])}</p><ol class="steps">{li}</ol></div>'

glossary = json.loads(rd(ROOT / "data/glossary.json"))
terms = [[t["t"], t["d"]] for g in glossary for t in g["terms"]]
gl_tabs = gl_panels = ""
for i, g in enumerate(glossary):
    gl_tabs += (f'<button type="button" role="tab" id="gt{i}" aria-controls="gp{i}" aria-selected="{"true" if i == 0 else "false"}">'
                f'{ic(IC["glossary"][i])}{esc(g["name"])}<span>{len(g["terms"])}</span></button>')
    li = ""
    for t in g["terms"]:
        assert ("card" not in t or t["card"] in cards) and ("lesson" not in t or (ROOT / t["lesson"]).exists()), t["t"]
        card = f'{CARDS_PAGE}#d{t["card"]}' if "card" in t else ""
        to = t.get("lesson") or card
        name = f'<a href="{esc(to)}">{esc(t["t"])}</a>' if to else esc(t["t"])
        more = f' <a href="{esc(card)}" aria-label="{esc(t["t"])}的知识卡片">卡片</a>' if "lesson" in t and card else ""
        li += f'<div class="gl-row"><dt>{name}</dt><dd>{esc(t["d"])}{more}</dd></div>'
    gl_panels += f'<div class="gl-panel{" on" if i == 0 else ""}" role="tabpanel" id="gp{i}" aria-labelledby="gt{i}"><dl>{li}</dl></div>'
gloss = fill(rd(TPL / "glossary.html"), NG=len(terms), GLTABS=gl_tabs, GLPANELS=gl_panels)
order = [key(x) for st in seq for x in st]
index_js = [[key(x), title(x), "" if isinstance(x, str) else cards[x]["en"], lessons[x]["sum"] if isinstance(x, str) else cards[x]["s"], href(x)] for st in seq for x in st]
(ROOT / "index.html").write_text(sprite(fill(rd(TPL / "index.html"), SOCIAL=SOCIAL_HOME, MAP="".join(rows), MAPN=map_n, ROUTE="\n".join(route), ROLETABS=roles_tab,
    ROLEPANELS=roles_pan, GLOSSARY=gloss, NG=len(terms), INDEX=js(index_js), TERMS=js(terms))), "utf-8")

# ---------- 知识卡片 / 自测 ----------
IJ = {"s": [IC["stages"][i] for i in range(NS)], "l": {x: icon_of(x) for x in lessons}, "c": {d: icon_of(d) for d in cards}}
(ROOT / CARDS_PAGE).write_text(sprite(fill(rd(TPL / "cards.html"), STAGES=js(STAGE_JS), LESSONS=js(LESSON_JS), CARDS=js(cards), ICONS=js(IJ)),
    {"search", *IJ["s"], *IJ["l"].values(), *IJ["c"].values()}), "utf-8")
names = {**{k: [v["name"], v["file"]] for k, v in lessons.items()}, **{f"d{d}": [c["n"], f"{CARDS_PAGE}#d{d}"] for d, c in cards.items()}}
used = {key(r) for qs in quiz for q in qs for r in q["ref"]}
QJ = [[{**q, "ref": [key(r) for r in q["ref"]]} for q in qs] for qs in quiz]
(ROOT / QUIZ_PAGE).write_text(sprite(fill(rd(TPL / "quiz.html"), STAGES=js([[s["name"], s["color"], s["goal"], IC["stages"][i]] for i, s in enumerate(stages)]),
    QUIZ=js(QJ), NAMES=js({k: v for k, v in names.items() if k in used})), IC["stages"]), "utf-8")

# ---------- 找不到页面时：旧的课程网址自动跳到 lessons/ ----------
(ROOT / "404.html").write_text(fill(rd(TPL / "404.html")), "utf-8")

# ---------- 18 个专题页：学习条、图标 ----------
bar_css = rd(TPL / "lesson.css") + "\n" + rd(TPL / "wide.css")
AKM_IC = re.compile(r'<span class="akm-ic">.*?</span>', re.S)


def em(t):
    """标题大约占几个字宽，用来算一行放得下的字号"""
    return sum(1 if ord(c) > 0x2E7F else .3 if c == " " else .7 if c.isupper() else .58 for c in re.sub(r"<[^>]+>", "", t))


def put(t, pat, names, where):
    """按顺序给正文里的一组条目放图标；数量对不上就停下"""
    it = iter(names)
    t, n = re.subn(pat, lambda m: m[1] + f'<span class="akm-ic">{ic(next(it))}</span>' + m[2], t, flags=re.S)
    assert n == len(names), f"{where}：有 {n} 个条目，icons.json 里写了 {len(names)} 个图标"
    return t


for lid, l in lessons.items():
    i = lstage[lid]
    st = stages[i]
    pos = seq[i].index(lid)
    nxt = seq[i][pos + 1]
    rel = [x for x in seq[i] if not isinstance(x, str)][:8]
    body_ic = IC["lessonBody"][lid]
    p = ROOT / l["file"]
    t = rd(p)
    t = re.sub(r"<!-- akm:top -->.*?<!-- /akm:top -->\n?", "", t, flags=re.S)
    t = re.sub(r"<!-- akm:end -->.*?<!-- /akm:end -->\n?", "", t, flags=re.S)
    t = re.sub(r"\n?<!-- akm:foot -->.*?<!-- /akm:foot -->", "", t, flags=re.S)
    t = AKM_IC.sub("", t)
    assert t.count('<nav class="nav">') == 1 and t.count("<footer>") == 1, l["file"]
    t, n = re.subn(r'(<div class="foot-bottom">.*?)(\s*</div>)', lambda m: m[1] + f"\n<!-- akm:foot -->{SOCIAL_LESSON}<!-- /akm:foot -->" + m[2], t, flags=re.S)
    assert n == 1, l["file"] + " 页脚"
    t = put(t, r'(<article class="card[^"]*">\s*<div class="tag-row">(?:(?!</div>).)*)(</div>)', body_ic["cards"], l["file"] + " 卡片")
    t = put(t, r'(<span class="p-no">)([^<]*</span>)', body_ic["pillars"], l["file"] + " 要点")
    who = [IC["readers"].get(x, "user-round") for x in re.findall(r'class="aud-card[^"]*">.*?<h3>(.*?)</h3>', t, re.S)]
    t = put(t, r'(<\w+ class="aud-card[^"]*">)(\s*)', who, l["file"] + " 适合谁")

    h1 = re.search(r"<h1>(.*?)</h1>", t)[1]
    w = em(h1)
    var = f':root{{--lc:{l["color"]};--hw:{w:.2f};--hmin:{30 if w < 10.3 else 38}px}}' + ("@media (min-width:981px){.hero-grid{grid-template-columns:minmax(0,1.26fr) minmax(0,.74fr)}}" if w > 11 else "")
    cols = 4 if len(rel) in (4, 7, 8) else 3
    top = (f'<!-- akm:top --><style>{bar_css}{var}</style><!--SPRITE--><div class="akm-top"><div><a href="../index.html">知识地图</a><span>/</span>'
           f'<a href="../index.html#s{i+1}">第 {i+1} 站 {esc(st["name"])}</a><span>/</span><b>第 {lid[1:]} 课</b></div></div><!-- /akm:top -->\n')
    li = "".join(f'<li><a data-id="d{d}" href="../{CARDS_PAGE}#d{d}"><i>{ic(icon_of(d))}</i><span><b>{esc(cards[d]["n"])}</b>{esc(cards[d]["s"])}</span></a></li>' for d in rel)
    end = (f'<!-- akm:end --><section class="akm-end" id="akm-next" style="--sc:{st["color"]};--n:{cols}"><div>'
           f'<h2>读完这一课</h2><div class="akm-act"><button type="button" id="akm-done" aria-pressed="false">标记为已学</button>'
           f'<a href="{esc(up(href(nxt)))}">下一步：{esc(title(nxt))}{"" if isinstance(nxt, str) else "（知识卡片）"} →</a><a href="../{QUIZ_PAGE}#s{i+1}">做本站自测</a></div>'
           f'<h3>继续深入：本站知识卡片</h3><ul>{li}</ul></div></section>'
           f'<script>{rd(TPL / "core.js")}(function(){{var id="{lid}",b=document.getElementById("akm-done");AKM.visit(id);'
           f'function r(){{var d=AKM.done(id);b.textContent=d?"✓ 已学完（点击取消）":"标记为已学";b.setAttribute("aria-pressed",d);'
           f'document.querySelectorAll(".akm-end li a").forEach(function(a){{a.classList.toggle("on",AKM.done(a.dataset.id));}});}}'
           f'b.onclick=function(){{AKM.set(id,!AKM.done(id));}};document.addEventListener("akm",r);r();'
           # 步骤按钮由页面自己的脚本生成，等它生成完再放图标
           f'var I={js(body_ic["steps"])};document.addEventListener("DOMContentLoaded",function(){{document.querySelectorAll(".part-btn,.skill-btn,.journey-btn,.task-btn").forEach(function(x,k){{'
           f'if(I[k])x.insertAdjacentHTML("beforeend",\'<svg class="ic" aria-hidden="true"><use href="#i-\'+I[k]+\'"/></svg>\');}});}});}})();</script><!-- /akm:end -->\n')
    t = t.replace('<nav class="nav">', top + '<nav class="nav">').replace("<footer>", end + "<footer>")
    p.write_text(sprite(t, body_ic["steps"]), "utf-8")

print(f"完成：{NS} 站 · {NL} 课 · {NC} 张卡片 · {sum(map(len, quiz))} 道自测题 · 卡片更新至 {LATEST}")
