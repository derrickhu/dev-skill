---
name: skill-evolver
description: >-
  Audit, benchmark, and evolve the dev-skill library through a deterministic
  keep-or-revert loop: capture postmortem lessons into skills, detect doc/config
  drift, run trigger routing evals, manage lifecycle promotions or retirements,
  and maintain evolution/backlog.json. Use when reviewing skill health, turning
  a bug fix or new pipeline into a skill, or pruning outdated skills.
---

# Skill Evolver（Skill 体系自迭代演化）

Skill 仓库不是写完就封存的文档库，而是随团队项目、引擎版本和大模型能力持续演化的活系统。本技能负责执行**采集 → 体检 → 评测 → 定向修订（Keep-or-Revert）→ 晋升/退休**闭环。

## 两类 Skill 的不同演化策略

| 类型（`meta.json -> kind`） | 演化重点 | 退休信号 |
|---|---|---|
| `capability_uplift`（能力增强型） | 随模型升级复测：模型默认就能稳定做好的技巧应瘦身或退休 | 裸模型连续通过 `evals.json` 且不加载 Skill 质量无下降 |
| `studio_workflow`（团队流程固化型） | 盯紧**配置/代码漂移**：代理端口、目录路径、脚本名、引擎版本一变就同步修订 | 工具或管线被替代时迁入 `99-archive/` 并标 `replaced_by` |

## 演化触发时机（何时跑本流程）

1. **踩坑回流**：某个真实问题花了 ≥2 轮排查（如 TapTap 裸 JSC 黑屏、微信 80051、B 站 412、代理回程慢），解决后立刻沉淀进对应 Skill 或写入 `evolution/backlog.json`。
2. **工具/配置变更**：更换模型、代理端口、CDN 脚本或导出参数后，跑一次全仓漂移检测。
3. **周期体检**：每完成一个项目里程碑或新增 ≥2 个 Skill 后，运行一次 `doctor`。

## Keep-or-Revert 演化闭环

```
- [ ] 1. 体检基线：运行 doctor 产出当前健康度、漂移告警与路由命中率
- [ ] 2. 分诊排期：从告警 + evolution/backlog.json 挑出 1 个明确改进点
- [ ] 3. 最小改动：一次只改一个 Skill 或一类漂移，同步更新 meta.json 的 version 与 last_audited
- [ ] 4. 确定性门禁：复跑 lint + test-routing；门禁未过则直接回滚，绝不带病合入
- [ ] 5. 行为验证：对关键改动用正/负样例实测（有条件做改前 vs 改后 A/B 对比）
- [ ] 6. 记账同步：更新 evolution/changelog.md、backlog.json 与 registry.json，并 sync 到 Cursor
```

```bash
cd /Users/huyi/dk_proj/dev-skill
python3 scripts/skillctl.py doctor
python3 scripts/skillctl.py test-routing
```

## 生命周期流转

- `draft`：刚沉淀、尚未经真实任务验证（`cursor_sync: false`）
- `active`：通过 `lint`、`test-routing` 与至少 1 次实战验证（`cursor_sync: true`）
- `deprecated`：已被新方案替代，移入 `skills/99-archive/`，填写 `relations.replaced_by`，`cursor_sync: false`

## 演进记录规范

- 未立即动工的新想法/坑点统一登记在 `evolution/backlog.json`（标明 `priority`、`target_layer`、`trigger_reason`）。
- 每次正式修订在 `evolution/changelog.md` 追加一条简明记录（日期、版本、改了什么、修了什么漂移）。
