# -*- coding: utf-8 -*-
"""AC2 / AC3 / AC4 集成测试。全部使用虚构企业与虚构事件，不含真实个人信息。"""
import copy
import json
import os
import sys
from datetime import datetime

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "pkg"))
import engine as E  # noqa: E402

SHIPPED = os.path.join(ROOT, "sop", "templates", "onboard.json")
OWNER = "虚拟会员经理甲"
EV = {"type": "membership.activated",
      "at": datetime(2026, 5, 6, 10, 0),
      "company": {"id": "CO-2026-0001", "name": "虚构示例科技有限公司",
                  "owner_member_manager": OWNER}}

# AC3 的期望截止时刻：手写字面量，完全不读引擎常量。
# 基准 2026-05-06 周三 10:00（虚构）。
WANT_DUE = {
    "S01": "2026-05-07T10:00",   # 1 个工作日：不含触发当日 → 周四
    "S02": "2026-05-11T10:00",   # 3 个工作日：周四=1 周五=2 周一=3
    "S03": "2026-05-15T10:00",   # 7 个工作日：跨周末，周五是第 7 个
    "S04": "2026-05-20T10:00",   # 10 个工作日：再跨一周末
    "S05": "2026-05-20T10:00",   # 14 个自然日：05-06 + 14
    "S06": "2026-06-05T10:00",   # 30 个自然日：05-06 + 30
}


def inst(ev=None):
    return E.on_event(copy.deepcopy(ev or EV))


# ---------------- AC2 ----------------
def test_ac2_event_creates_instance_with_bind():
    i = inst()
    assert i["bind"] == "company" and i["bind_id"] == "CO-2026-0001"
    assert i["owner"] == OWNER and i["owner_role"] == "会员经理"
    assert i["status"] == "running"


def test_ac2_all_six_steps_pending_in_order():
    i = inst()
    assert [s["step_id"] for s in i["steps"]] == ["S01", "S02", "S03", "S04", "S05", "S06"]
    assert all(s["status"] == "pending" for s in i["steps"])


def test_ac2_first_step_assigned_to_company_owner():
    """AC2 的判据点：第一步待办派给「该企业的负责会员经理」。"""
    i = inst()
    assert i["steps"][0]["assignee"] == OWNER
    assert i["steps"][0]["step_id"] == "S01"
    assert [s["assignee"] for s in i["steps"][1:]] == [""] * 5


def test_ac2_owner_comes_from_event_not_constant():
    """反向对照：换一个负责会员经理，第一步必须跟着换。若派单人写死常量，这条会红。"""
    ev = copy.deepcopy(EV)
    ev["company"]["owner_member_manager"] = "虚拟会员经理乙"
    i = E.on_event(ev)
    assert i["steps"][0]["assignee"] == "虚拟会员经理乙"


def test_ac2_missing_owner_raises():
    ev = copy.deepcopy(EV)
    ev["company"]["owner_member_manager"] = ""
    with pytest.raises(ValueError, match="owner_member_manager_missing"):
        E.on_event(ev)


def test_ac2_wrong_event_type_raises():
    ev = copy.deepcopy(EV)
    ev["type"] = "membership.terminated"
    with pytest.raises(ValueError, match="event_mismatch"):
        E.on_event(ev)


def test_ac2_shipped_json_declares_six_steps():
    t = json.load(open(SHIPPED, encoding="utf-8"))
    assert len(t["steps"]) == 6
    assert t["trigger"]["event"] == "membership.activated"
    assert t["cancel_on"] == "membership.terminated"
    assert t["owner_role"] == "会员经理"


# ---------------- AC3 ----------------
def test_ac3_due_times_equal_handwritten_table():
    i = inst()
    got = {s["step_id"]: s["due_at"] for s in i["steps"]}
    assert got == WANT_DUE, got


@pytest.mark.parametrize("sid,want", sorted(WANT_DUE.items()))
def test_ac3_each_step_due_individually(sid, want):
    i = inst()
    assert E.step_of(i, sid)["due_at"] == want


def test_ac3_workday_crosses_weekend():
    """边界：周五 17:00 触发，不含触发当日，3 个工作日 → 周一1 周二2 周三3 → 05-13 17:00。
    若把 workday 当自然日算会得到 05-11；若误含触发当日会得到 05-12。"""
    ev = copy.deepcopy(EV)
    ev["at"] = datetime(2026, 5, 8, 17, 0)     # 周五
    i = E.on_event(ev)
    assert E.step_of(i, "S01")["due_at"] == "2026-05-11T17:00"   # 不含触发当日：下一个工作日周一
    assert E.step_of(i, "S02")["due_at"] == "2026-05-13T17:00"   # 周一1 周二2 周三3


def test_ac3_natural_counts_weekend():
    """反向对照：natural 口径必须把周末算进去，否则与 workday 不可区分。"""
    ev = copy.deepcopy(EV)
    ev["at"] = datetime(2026, 5, 8, 17, 0)     # 周五
    i = E.on_event(ev)
    assert E.step_of(i, "S05")["due_at"] == "2026-05-22T17:00"   # 周五 + 14 自然日


def test_ac3_non_working_hour_start_is_normalized():
    """边界：20:00 触发（非工作时段）+ 1 个工作日 → 跳过触发当日，再数 1 个工作日 → 05-08 09:00。"""
    ev = copy.deepcopy(EV)
    ev["at"] = datetime(2026, 5, 6, 20, 0)
    i = E.on_event(ev)
    assert E.step_of(i, "S01")["due_at"] == "2026-05-08T09:00"


def test_ac3_csv_expected_matches_engine():
    """第二条独立路径：读 docs/steps.csv（交付给买家的期望值表）与引擎重算比对。
    两边来自不同文件、不同代码路径，任一侧写错都会红。"""
    import csv
    p = os.path.join(ROOT, "docs", "steps.csv")
    assert os.path.exists(p), p
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    got = {r["step_id"]: r["expected_due"] for r in rows}
    assert got == WANT_DUE, got


# ---------------- AC4 ----------------
def test_ac4_terminated_cancels_instance():
    i = inst()
    assert E.on_cancel_event({"type": "membership.terminated"}) is True
    E.cancel_instance(i, "会员终止")
    assert i["status"] == "cancelled"


def test_ac4_all_pending_become_cancelled():
    i = inst()
    E.cancel_instance(i, "会员终止")
    st = [s["status"] for s in i["steps"]]
    assert st == ["cancelled"] * 6, st
    assert E.pending_count(i) == 0


def test_ac4_done_step_stays_done_after_cancel():
    """边界：已完成的步骤不应被改成 cancelled——否则取消会篡改历史。"""
    i = inst()
    ok, code, _ = E.complete_step(i, "S01", {"checklist_all_confirmed": True})
    assert ok and code == "ok"
    E.cancel_instance(i, "会员终止")
    assert E.step_of(i, "S01")["status"] == "done"
    assert E.step_of(i, "S02")["status"] == "cancelled"


def test_ac4_cancel_event_name_is_from_order():
    t = json.load(open(SHIPPED, encoding="utf-8"))
    assert t["cancel_on"] == "membership.terminated"
    assert E.on_cancel_event({"type": "membership.paused"}) is False


def test_ac4_cannot_complete_after_cancel():
    i = inst()
    E.cancel_instance(i, "会员终止")
    ok, code, _ = E.complete_step(i, "S02", {"checklist_all_confirmed": True})
    assert not ok and code == "instance_not_running"


def test_ac2_owner_comes_from_event_other_field():
    """反向对照（第二条）：换成第三个人，同样必须跟着换。"""
    ev = copy.deepcopy(EV)
    ev["company"]["owner_member_manager"] = "虚拟会员经理丙"
    assert E.on_event(ev)["steps"][0]["assignee"] == "虚拟会员经理丙"


def test_ac3_gate_requires_every_declared_field():
    """门禁必须逐字段拦：S03 声明两个门禁字段，只填一个必须被拒。
    这条专抓「门禁只留一个字段」这类变异——只填一个能过，说明另一个已经不生效。"""
    i = inst()
    for payload in ({"访谈日期": "2026-05-12"}, {"参与人": "虚拟会员经理甲、虚拟运营主管甲"}):
        ok, code, d = E.complete_step(i, "S03", dict(payload, checklist_all_confirmed=True))
        assert not ok and code == "missing_required_fields", (payload, code)
    ok, code, _ = E.complete_step(i, "S03", {"访谈日期": "2026-05-12",
                                             "参与人": "虚拟会员经理甲、虚拟运营主管甲",
                                             "checklist_all_confirmed": True})
    assert ok, code


def test_ac3_gate_rejects_empty_string():
    """边界：门禁字段传空串必须被拒——否则「填了但什么都没填」会静默通过。"""
    i = inst()
    ok, code, _ = E.complete_step(i, "S03", {"访谈日期": "2026-05-12", "参与人": "   ".strip(),
                                             "checklist_all_confirmed": True})
    assert not ok and code == "missing_required_fields", code

# ---------------- 退回意见①：每步指引正文与话术关联 / ③ 访谈提纲 ----------------
def test_shipped_every_step_has_guide_and_linked_scripts():
    """逐对象：6 个步骤逐个都有指引正文（>=40 字）并关联了至少一条话术。"""
    t = json.load(open(SHIPPED, encoding="utf-8"))
    lens = {s["id"]: len(s.get("guide") or "") for s in t["steps"]}
    links = {s["id"]: list(s.get("scripts") or []) for s in t["steps"]}
    assert all(v >= 40 for v in lens.values()), lens
    assert all(v for v in links.values()), links
    ids = {s["id"] for s in t["scripts"]}
    assert all(x in ids for v in links.values() for x in v), (links, ids)


def test_shipped_every_script_has_both_variables():
    """逐条：每条话术正文都含 {企业名称} 与 {联系人}。"""
    t = json.load(open(SHIPPED, encoding="utf-8"))
    miss = {s["id"]: [v for v in ("{企业名称}", "{联系人}") if v not in s["body"]]
            for s in t["scripts"]}
    miss = {k: v for k, v in miss.items() if v}
    assert miss == {}, miss


def test_shipped_s03_links_interview_outline_script():
    """第③步要关联「访谈提纲」话术，而不是只有约时间的邀约。"""
    t = json.load(open(SHIPPED, encoding="utf-8"))
    s03 = [s for s in t["steps"] if s["id"] == "S03"][0]
    by_id = {s["id"]: s for s in t["scripts"]}
    scenes = [by_id[x].get("scene") for x in s03["scripts"]]
    assert any("访谈提纲" in sc for sc in scenes), scenes


def test_shipped_guide_survives_lint_and_template_matches_engine():
    t = json.load(open(SHIPPED, encoding="utf-8"))
    assert E.lint_template(t)[0] == []
    assert json.dumps(t, ensure_ascii=False, sort_keys=True) == \
        json.dumps(E.template(), ensure_ascii=False, sort_keys=True)
