# -*- coding: utf-8 -*-
"""本单专属断言探针：退回意见三点的闭合判据。

· 每步要有指引正文（guide）与关联话术（scripts），话术含 {企业名称}、{联系人} 两个变量；
· 第③步要关联一份「访谈提纲」话术（不只是一条约时间的邀约）；
· 两处（模板正本 sop/templates/onboard.json 与引擎 template()）逐字一致。
"""
import json
import os

import engine as E

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHIPPED = os.path.join(ROOT, "sop", "templates", "onboard.json")


def guide():
    rows = []
    t = json.load(open(SHIPPED, encoding="utf-8"))
    steps = t["steps"]
    scripts = {s["id"]: s for s in t["scripts"]}

    # 逐对象：6 步的指引正文字数 + 关联话术 id
    lens = {s["id"]: len((s.get("guide") or "")) for s in steps}
    links = {s["id"]: list(s.get("scripts") or []) for s in steps}
    rows.append(("G01 6 个步骤逐个都有指引正文（非空，>=40 字）",
                 all(v >= 40 for v in lens.values()),
                 "逐对象字数 %s" % lens))
    rows.append(("G02 6 个步骤逐个都关联了话术（非空）",
                 all(v for v in links.values()),
                 "逐对象关联 %s" % links))

    bad_links = [s["id"] for s in steps if any(x not in scripts for x in (s.get("scripts") or []))]
    rows.append(("G03 步骤引用的话术 id 都在 scripts 里（无悬空引用）",
                 not bad_links,
                 "悬空步骤 %s ｜ 话术条数=%d" % (bad_links or "无", len(scripts))))

    # 话术逐条：含 {企业名称} 与 {联系人}
    missing_vars = {sid: [v for v in ("{企业名称}", "{联系人}") if v not in (sc.get("body") or "")]
                    for sid, sc in scripts.items()}
    missing_vars = {k: v for k, v in missing_vars.items() if v}
    rows.append(("G04 每条话术逐条含 {企业名称} 与 {联系人} 两个变量",
                 not missing_vars,
                 "逐条缺变量 %s ｜ 话术条数=%d" % (missing_vars or "无", len(scripts))))

    # 第③步：必须关联「访谈提纲」型话术（不是只有邀约）
    s03 = [s for s in steps if s["id"] == "S03"][0]
    sc03 = [scripts[x] for x in (s03.get("scripts") or []) if x in scripts]
    scenes = [sc.get("scene") for sc in sc03]
    rows.append(("G05 第③步关联了「访谈提纲」话术（场景名含访谈提纲，且挂在第③步上）",
                 any("访谈提纲" in (sc.get("scene") or "") for sc in sc03),
                 "第③步关联话术=%s ｜ 场景=%s" % ([sc["id"] for sc in sc03], scenes)))

    # 两条独立路径：模板正本与引擎 template() 逐字一致
    same = json.dumps(t, ensure_ascii=False, sort_keys=True) == \
        json.dumps(E.template(), ensure_ascii=False, sort_keys=True)
    rows.append(("G06 模板正本与引擎 template() 逐字一致（两条路径不漂移）",
                 same, "相等=%s" % same))

    # 反向对照：把某步 guide 删掉后 lint 必须报 E14（不是恒绿）
    bad = json.loads(json.dumps(t))
    bad["steps"][0]["guide"] = ""
    codes = [c for c, _ in E.lint_template(bad)[0]]
    rows.append(("G07 反证：删掉第①步指引正文后 lint 报 E14",
                 "E14" in codes, "lint 错误码=%s" % codes))

    bad2 = json.loads(json.dumps(t))
    bad2["steps"][1]["scripts"] = []
    codes2 = [c for c, _ in E.lint_template(bad2)[0]]
    rows.append(("G08 反证：把第②步话术关联清空后 lint 报 E15",
                 "E15" in codes2, "lint 错误码=%s" % codes2))

    bad3 = json.loads(json.dumps(t))
    bad3["steps"][2]["scripts"] = ["T99"]
    codes3 = [c for c, _ in E.lint_template(bad3)[0]]
    rows.append(("G09 反证：第③步引用不存在的话术 id 后 lint 报 E15",
                 "E15" in codes3, "lint 错误码=%s" % codes3))

    return rows


PROBES = {"guide": guide}
