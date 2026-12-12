# -*- coding: utf-8 -*-
"""S3-SOP-029 新会员入会引导 · 模板引擎。

口径（与 docs 里 STEP 表、CSV 期望值三处同源，逐字一致）：
  workday  第 N 个工作日（含触发当日为第 1 个工作日），周末不计，保持触发时分
  natural  第 N 个自然日（24 小时/日连续累加）
时间基准：本单 6 步全部以触发事件 membership.activated 的时刻为基准。
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sopkernel as K  # noqa: E402

ROLE_MGR = "会员经理"

SPEC = {
    "pid": 2578,
    "code": "S3-SOP-029",
    "template_id": "sop.templates.onboard",
    "version": "1.0.0",
    "trigger_event": "membership.activated",
    "bind_object": "company",
    "owner_role": ROLE_MGR,
    "owner_field": "owner_member_manager",
    "cancel_on": "membership.terminated",
    "roles": [ROLE_MGR, "会员运营", "运营主管"],
    "work": [9, 18],
    "holidays": [],
    "min_steps": 6,
    "base": datetime(2026, 5, 6, 10, 0),   # 虚构：周三 10:00 收到 membership.activated
    "metric": "30 天首次对接率",
    "smoke_owner": "虚拟会员经理甲",
    "steps": [
        {"id": "S01", "name": "欢迎礼包与入群", "role": ROLE_MGR, "support": ["会员运营"],
         "tmode": "workday", "basis": "trigger", "sla": 1,
         "sla_desc": "触发后 1 个工作日内完成",
         "outputs": ["礼包发放记录：发放时间与渠道",
                     "入群邀请记录：邀请时间与是否已接受",
                     "礼包内容确认：欢迎信、会员权益手册、平台使用指引"],
         "checklist": ["礼包已发放", "已邀请进入会员群"]},
        {"id": "S02", "name": "资料与标签补全", "role": ROLE_MGR, "support": ["会员运营"],
         "tmode": "workday", "basis": "trigger", "sla": 3,
         "sla_desc": "触发后 3 个工作日内完成",
         "outputs": ["资料完整度百分比", "能力卡草稿是否已建", "待补全字段清单"],
         "checklist": ["会员企业基础信息是否补全", "行业与合作意向标签是否已打",
                       "资料完整度是否已回写"]},
        {"id": "S03", "name": "首次需求访谈", "role": ROLE_MGR, "support": ["运营主管"],
         "tmode": "workday", "basis": "trigger", "sla": 7,
         "sla_desc": "触发后 7 个工作日内完成",
         "outputs": ["访谈日期", "参与人", "需求要点", "是否发布需求卡"],
         "checklist": ["访谈提纲是否逐项记录", "需求要点是否已归档",
                       "是否发布需求卡是否已判定"],
         "gate": ["访谈日期", "参与人"]},
        {"id": "S04", "name": "首次资源推荐", "role": ROLE_MGR, "support": ["会员运营"],
         "tmode": "workday", "basis": "trigger", "sla": 10,
         "sla_desc": "触发后 10 个工作日内完成",
         "outputs": ["推荐的供需条目或企业（至少 1 条）", "推荐理由与匹配依据",
                     "会员反馈"],
         "checklist": ["推荐条目是否至少 1 条", "推荐理由是否写明",
                       "是否已同步给会员"]},
        {"id": "S05", "name": "首场活动邀约", "role": ROLE_MGR, "support": ["运营主管"],
         "tmode": "natural", "basis": "trigger", "sla": 14,
         "sla_desc": "触发后 14 个自然日内完成（可跳过）",
         "outputs": ["邀约的活动名称与时间", "会员是否接受邀约",
                     "跳过原因"],
         "checklist": ["邀约前是否确认会员档期", "如跳过是否填写原因"],
         "cond": None},
        {"id": "S06", "name": "30 天回访", "role": ROLE_MGR, "support": ["运营主管"],
         "tmode": "natural", "basis": "trigger", "sla": 30,
         "sla_desc": "触发后 30 个自然日内完成",
         "outputs": ["满意度 1–5", "问题与建议", "是否需要主管介入"],
         "checklist": ["满意度是否为 1–5 的整数", "问题与建议是否已记录",
                       "是否需要主管介入是否已判定"],
         "gate": ["满意度 1–5"]},
    ],
    "gates": {"S03": ["访谈日期", "参与人"], "S06": ["满意度 1–5"]},
    "scripts": [
        {"id": "T01", "scene": "欢迎入群", "channel": "微信群", "version": "正式版",
         "vars": ["企业名称", "联系人"],
         "body": "{联系人}您好，欢迎{企业名称}加入会员空间。我是您的专属会员经理，"
                 "礼包与权益手册已发到群里，资料补全我会跟您约时间。"},
        {"id": "T02", "scene": "访谈邀约", "channel": "电话", "version": "正式版",
         "vars": ["企业名称", "联系人"],
         "body": "{联系人}您好，我是{企业名称}的会员经理。想约一次 30 分钟的需求访谈，"
                 "把您的行业方向、想对接的资源捋清楚，方便后续给您推荐。"},
        {"id": "T03", "scene": "30 天回访", "channel": "电话", "version": "正式版",
         "vars": ["企业名称", "联系人"],
         "body": "{联系人}您好，{企业名称}入会满 30 天了，想听您一句实话："
                 "这段时间的推荐和服务，1 到 5 分您打几分？哪里需要改进？"},
    ],
}

G = K.build(SPEC)
globals().update(G)

STEPS = G["STEPS"]
ROLES = G["ROLES"]
SCRIPTS = G["SCRIPTS"]
GATES = G["GATES"]
WORK = G["WORK"]
HOLIDAYS = G["HOLIDAYS"]
TRIGGER_EVENT = G["TRIGGER"]
BIND_OBJECT = G["BIND"]
OWNER_ROLE = G["OWNER_ROLE"]
OWNER_FIELD = SPEC["owner_field"]
CANCEL_ON = G["CANCEL_ON"]
TEMPLATE_ID = G["TPL_ID"]
TEMPLATE_VERSION = SPEC["version"]
CODE = G["CODE"]
METRIC = G["METRIC"]
BASE = SPEC["base"]
KX = K

on_event = G["on_event"]
complete_step = G["complete_step"]
cancel_instance = G["cancel_instance"]
refresh_due = G["refresh_due"]
step_of = G["step_of"]
rows = G["rows"]
def due_of(step, ctx):
    return K.due_of(step, ctx, WORK, HOLIDAYS)

fmt = K.fmt
evaluate_conditions = G["evaluate_conditions"]
skip_step = K.skip_step
call_mock = G["call_mock"]
mock_calls = G["mock_calls"]
reset_mock = G["reset_mock"]
pending_count = G["pending_count"]
template = G["template"]
lint_template = G["lint_template"]
publish = G["publish"]


def ctx_default():
    """虚构上下文：周三 2026-05-06 10:00 触发，用于文档与测试的同一基准。"""
    return {"trigger_at": BASE, "start_at": None, "end_at": None, "step_done": {}}


def due_table():
    return rows(ctx_default())


def rate_30d(inst):
    """度量口径：30 天首次对接率 = 30 天内完成首次资源推荐(S04) 的实例占比（单实例返回 0/1）。"""
    return 1 if step_of(inst, "S04")["status"] == "done" else 0


def make_event(owner=None, at=None, obj_id="CO-2026-0001", **extra):
    """构造虚构触发事件（测试、verify、文档示例共用同一构造，避免三处写法漂移）。"""
    obj = {"id": obj_id, "name": "虚构示例科技有限公司",
           "owner_member_manager": SPEC["smoke_owner"] if owner is None else owner}
    obj.update(extra)
    return {"type": TRIGGER_EVENT, "at": at or BASE, BIND_OBJECT: obj}
