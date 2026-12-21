# ACCEPTANCE — 逐条验收标准判定

每条 AC 的四元组：**原文 / 判定方式 / 复核命令 / 实际输出原文**。
「实际输出原文」是 `python tools/verify.py` 在交付包内的真实 stdout，逐字抄录、未经修改。

## AC1

**原文**：sop-lint 检查通过，导入后可以成功发布

**判定方式**：sop-lint 检查通过，导入后可以成功发布 —— 另用两条独立验证路径：路径一跑 tools/sop_lint.py 的命令行输出，路径二直接用引擎 lint_template() 重算（V03），两者都必须 0 error；边界压在 E03 用 2 个步骤（下限 5，差 3）与 E04 用 1 条检查项（下限 2，差一）上；反向对照：把检查器改成恒返回无错后 test_ac1_lint_e01_missing_field 必须变红（变异 M9 实测 CAUGHT）；全称断言：15 类规则 E01~E15 逐条各有一条反例（退回意见新增 E14「步骤缺指引正文」与 E15「步骤未关联话术或引用了不存在的话术 id」，反例 test_ac1_lint_e14_missing_guide / test_ac1_lint_e15_step_without_scripts / test_ac1_lint_e15_unknown_script_ref；变异 M12/M13 把这两条检查改成恒不触发后对应用例必须变红，实测 CAUGHT）。

**复核命令**：`python tools/verify.py`

**实际输出原文**：

[PASS] [AC1] V01 sop-lint 0 error rc=0 lint=LINT 0 error / 0 warn
[PASS] [AC1] V02 发布成功 PUBLISH OK {"version": "1.0.0", "warns": 0}
[PASS] [AC1] V03 模板零 error（引擎自算） errors=0
[PASS] [AC1] V04 lint 正反向用例 lint pytest 22 passed 0 failed
[PASS] [AC1] V40 全量 pytest 52 passed / 0 failed
[PASS] [AC1] V50 PII 扫描 0 命中 hits=0

## AC2

**原文**：集成测试：发送虚构的 membership.activated 事件后生成实例，第一步待办派给企业的负责会员经理

**判定方式**：集成测试：发送虚构的 membership.activated 事件后生成实例，第一步待办派给企业的负责会员经理 —— 另用两条独立验证路径：路径一读事件生成后的实例 assignee（V11），路径二换一个负责会员经理重新生成（V12）并断言跟着换；边界压在负责人「空串」与「正常姓名」两个值上（V13 空串必须抛 ValueError）；反向对照：把 assignee 写死常量后 test_ac2_owner_comes_from_event_not_constant 必须变红（变异 M7 实测 CAUGHT）；全称断言：6 个步骤逐个断言 status=pending、两两不同。

**复核命令**：`python tools/verify.py`

**实际输出原文**：

[PASS] [AC2] V10 实例生成且步骤数正确 bind=company steps=6
[PASS] [AC2] V11 第一步派给绑定对象责任人 assignee='虚拟会员经理甲'
[PASS] [AC2] V12 责任人来自事件而非常量 换人后 assignee='虚拟责任人乙'
[PASS] [AC2] V13 缺责任人抛错 ValueError=True
[PASS] [AC2] V14 正本声明的触发与绑定 event=membership.activated bind=company steps=6

## AC3

**原文**：6 个步骤的截止时间计算结果与本单列表一致（测试）

**判定方式**：6 个步骤的截止时间计算结果与本单列表一致 —— 另用两条独立验证路径：路径一引擎重算 6 个截止时刻（V20），路径二读 docs/steps.csv 这个独立数据源逐行比对（V21）并断言两源互相一致（V22）；口径：工作日**不含起点当日**（先跳过触发当日再数 N 个工作日，与平台工作日日历 S3-SOP-006 一致），手写期望 WANT_DUE = S01 2026-05-07T10:00 / S02 2026-05-11T10:00 / S03 2026-05-15T10:00 / S04 2026-05-20T10:00 / S05 2026-05-20T10:00 / S06 2026-06-05T10:00；边界压在「2026-05-06 周三 10:00 触发」与「2026-05-08 周五 17:00 触发跨周末」两个值上（后者 1 个工作日 = 05-11 周一 17:00、3 个工作日 = 05-13 周三 17:00，若按自然日会得 05-11，若误含触发当日会得 05-12）；反向对照：把 workday 改回含起点当日（变异 M16 实测 CAUGHT）或把 S02 的 workday 改成 natural（变异 M2 实测 CAUGHT）后 V20 必须变红；全称断言：6 个步骤逐条比对、两两不同。

**复核命令**：`python tools/verify.py`

**实际输出原文**：

[PASS] [AC3] V20 引擎重算 == 手写字面量表 steps=6 不一致=0 
[PASS] [AC3] V21 CSV 期望值 == 手写字面量表 csv 行数=6 不一致=0
[PASS] [AC3] V22 两个源之间互相一致（CSV 与引擎） 两侧相同=True
[PASS] [AC3] V23 时间基准参与推算（基准挪 1 天后截止必须变化） 触发基准步骤=6 未变化=0 

## AC4

**原文**：发送 membership.terminated 事件后实例被取消（测试）

**判定方式**：发送 membership.terminated 事件后实例被取消 —— 另用两条独立验证路径：路径一读实例状态（V30），路径二逐个读 6 条待办的状态（V31）并断言已完成步骤保持 done（V32）；边界压在「全部 pending」与「已完成一步后取消」两种情况上；反向对照：把取消改成只改实例状态、不改待办后 V31 必须变红（变异 M8 实测 CAUGHT）；全称断言：6 个待办逐个断言为 cancelled、剩余 pending 剩余 0。

**复核命令**：`python tools/verify.py`

**实际输出原文**：

[PASS] [AC4] V30 取消后实例状态 cancelled cancelled
[PASS] [AC4] V31 未完成待办全部 cancelled（done/skipped 不改写） 待办状态=['cancelled', 'cancelled', 'cancelled', 'cancelled', 'cancelled', 'cancelled'] 剩余pending=0
[PASS] [AC4] V32 已完成步骤保持 done（不篡改历史） done
[PASS] [AC4] V33 cancel_on 与工单一致 cancel_on=membership.terminated

## 汇总

```
SUMMARY 28/28 PASS
MUTATION SUMMARY  CAUGHT 16 / MISSED 0 / INVALID 0
```
