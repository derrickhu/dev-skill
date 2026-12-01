---
name: game-balance-economy
description: >-
  Design, tune, and verify game math, combat formulas, wave/level difficulty
  curves, and meta-game resource economies using deterministic scripts or unit
  tests. Use when balancing damage, HP, gacha odds, progression pacing,
  resource sinks/sources, or running combat/economy simulations.
---

# 数值平衡与经济循环调优

面向塔防、肉鸽、消除、二合、养成等小游戏品类，强调「**纯数据与逻辑分离 + 仿真脚本定量验证**」，避免凭感觉盲调参数。

## 1. 设计与组织原则

- **纯数据表独立存放**：TS/PixiJS 工程放 `src/balance/`（保持纯数据与纯工厂，不混运行时状态）；Unity/团结工程集中放在配置表/只读数据类，避免魔法数字散落在渲染与 UI 代码里。
- **双循环分开建模**：
  - **局内曲线**：波次血量/数量增长、单局经济产出、技能/合成战力倍率、Boss 节点与中轻度容错窗口。
  - **局外循环**：体力/金币/抽卡券/养成材料的日产出（Source）与日消耗（Sink），明确首日、3 日、7 日的养成进度与卡关节奏。
- **拒绝断崖卡死**：中轻度小游戏卡关应靠「再养 1–2 次局外升级或换阵容即可过」，而非零氪彻底停滞。

## 2. 调优工作流（必须跑仿真/单测）

```
- [ ] 1. 明确目标指标（如前 5 关通关率、单局时长 3–5 分钟、零氪 3 日战力曲线）
- [ ] 2. 修改纯数值配置或公式，不同时混改无关渲染逻辑
- [ ] 3. 跑自动化验证：
         - TS 工程：npm test（Vitest 数值/战斗测试） + npm run typecheck
         - Unity/团结工程：跑项目内数值/战斗 Tests 或 Python 蒙特卡洛仿真脚本
- [ ] 4. 输出改动前后对比表（DPS、TTK、波次压迫感、资源结余），确认无数值溢出或死锁
- [ ] 5. 按工程规则执行构建验证（build-after-change）
```

## 3. 重点防坑清单

- **倍率叠加爆炸**：区分加区（Additive）与乘区（Multiplicative），封顶暴击率/减伤率/攻速上限，防止后期公式失控。
- **经济通缩与通胀**：每次新增活动或福利渠道，必须同步核算是否破坏主养成线消耗周期。
- **随机体验保底**：抽卡、三选一、技能刷新加伪随机或保底机制，避免极端非酋导致首日流失。
- **验证脚本不留垃圾**：临时分析用的调试脚本跑完即删；有长期回归价值的断言沉淀为正式单元测试。
