---
name: skill-evolver
description: >-
  Audit, benchmark, and evolve the dev-skill library through a deterministic
  keep-or-revert loop: capture postmortem lessons into backlog, detect config
  drift, run trigger routing evals and with-skill vs baseline A/B eval plans,
  diagnose session skill misses, and manage lifecycle promotions or retirements.
  Use when reviewing skill health, turning a bug fix into a skill, or pruning
  outdated skills.
---

# Skill Evolver（Skill 体系自迭代演化）

Skill 仓库随项目、引擎和模型能力持续演化。本技能执行 **采集 → 体检 → 触发与 A/B 评测 → 定向修订（Keep-or-Revert）→ 晋升/退休** 闭环。

## 1. 两类 Skill 的不同演化策略

| 类型（`meta.json -> kind`） | 演化重点 | 退休信号 |
|---|---|---|
| `capability_uplift`（能力增强型） | 随模型升级跑 With-Skill vs Baseline A/B 盲测 | 裸模型不加载 Skill 也能稳定通过 `evals.json` 全部 assertions 时瘦身或退休 |
| `studio_workflow`（团队流程固化型） | 盯紧**配置/路径漂移**（代理端口、导出脚本、平台规则） | 工具或管线被替代时迁入 `99-archive/` 并填 `replaced_by` |

## 2. 演化触发时机

1. **踩坑即时回流**：排查耗时 ≥2 轮的问题解决后，立刻登记到演化池或更新对应 Skill：

```bash
python3 /Users/huyi/dk_proj/dev-skill/scripts/skillctl.py capture \
  --layer 04-platform --skill taptap-minigame-adapt --priority P1 \
  --title "记录具体踩坑现象与根因" --reason "触发场景简述"
```

2. **会话失效复盘（借鉴 `diagnosing-superpowers`）**：某次对话里应该生效的 Skill 没触发、或触发了仍产出走偏，直接定位三件事：① `description`/关键词漏词 → 补 `evals.json` 反例；② 规则太模糊 → 改成确定性检查清单或脚本；③ 指令自相矛盾 → 清理旧残留。
3. **周期全量体检**：每完成一个里程碑或新增 ≥2 个 Skill 后执行 `doctor`。

## 3. Keep-or-Revert 演化闭环（含 A/B 评测）

```
- [ ] 1. 体检基线：python3 scripts/skillctl.py doctor（静态 lint + 漂移 + 路由回归）
- [ ] 2. 分诊排期：从告警或 evolution/backlog.json 挑出 1 个改进点
- [ ] 3. 最小改动：一次只改一个 Skill 或一类漂移，更新 meta.json 的 version 与 last_audited
- [ ] 4. 确定性门禁：复跑 doctor；lint 报错或路由回归掉分则直接回滚
- [ ] 5. 效果 A/B 评测（重要改动/模型升级时）：生成评测卡跑 With-Skill vs Baseline 对比
- [ ] 6. 记账同步：更新 evolution/changelog.md 与 backlog.json，执行 sync --apply
```

```bash
cd /Users/huyi/dk_proj/dev-skill
python3 scripts/skillctl.py doctor
python3 scripts/skillctl.py eval-plan <skill-id>   # 生成 With-Skill vs Baseline 盲测打分卡
```

## 4. 生命周期与上下文预算控制

- `draft`（未同步 Cursor）→ 通过 `doctor` + 至少 1 次实战验证 → `active`（`cursor_sync: true`）→ 被替代后迁入 `skills/99-archive/`（`deprecated`，`cursor_sync: false`）。
- **不死守顶层活跃 Skill 固定数量上限，重在防重复膨胀**：新增经验优先评估是否能扩充或下沉到既有 Skill 的 `references/`；确有独立领域、独立工作流与触发边界时可直接新增顶层 Skill，并按需通过 `sync --profile unity|pixi|core` 控上下文挂载。
