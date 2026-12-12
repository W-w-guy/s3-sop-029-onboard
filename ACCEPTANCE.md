# ACCEPTANCE — 逐条验收标准判定

每条 AC 的四元组：**原文 / 判定方式 / 复核命令 / 实际输出原文**。
「实际输出原文」是 `python tools/verify.py` 在交付包内的真实 stdout，逐字抄录、未经修改。

## AC1

**原文**：sop-lint 检查通过，导入后可以成功发布

**判定方式**：sop-lint 检查通过，导入后可以成功发布 —— 另用两条独立验证路径：路径一跑 tools/sop_lint.py 的命令行输出，路径二直接用引擎 lint_template() 重算（V03），两者都必须 0 error；边界压在 E03 用 2 个步骤（下限 5，差 3）与 E04 用 1 条检查项（下限 2，差一）上；反向对照：把检查器改成恒返回无错后 test_ac1_lint_e01_missing_field 必须变红（变异 M9 实测 CAUGHT）；全称断言：13 类规则 E01~E13 逐条各有一条反例、四个断言逐个比对。

**复核命令**：`python tools/verify.py`

**实际输出原文**：

[PASS] [AC1] V01 sop-lint 0 error rc=0 lint=LINT 0 error / 0 warn
[PASS] [AC1] V02 发布成功 PUBLISH OK {"version": "1.0.0", "warns": 0}
[PASS] [AC1] V03 模板零 error（引擎自算） errors=0
[PASS] [AC1] V04 lint 正反向用例 lint pytest 19 passed 0 failed
[PASS] [AC1] V40 全量 pytest 45 passed / 0 failed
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

**判定方式**：6 个步骤的截止时间计算结果与本单列表一致 —— 另用两条独立验证路径：路径一引擎重算 6 个截止时刻（V20），路径二读 docs/steps.csv 这个独立数据源逐行比对（V21）并断言两源互相一致（V22）；边界压在「周五 17:00 触发跨周末」与「含当日为第 1 个工作日」两个值上（周五+1 工作日应为周一，若按自然日算会得周六）；反向对照：把 S02 的 workday 改成 natural 后 V20 必须变红（变异 M2 实测 CAUGHT）；全称断言：6 个步骤逐条比对、两两不同。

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
SUMMARY 19/19 PASS
MUTATION SUMMARY  CAUGHT 11 / MISSED 0 / INVALID 0
```
