#!/usr/bin/env python3
"""
dev-skill 统一治理与自迭代 CLI（零外部依赖，Python 3.9+）

子命令：
  lint            静态体检（结构、schema、漂移、悬空引用、秘钥泄漏）
  build-registry  重建 registry.json
  route           模拟分层路由（支持 --project 自动识别引擎指纹）
  test-routing    基于全部活跃 skill 的 evals.json 做触发路由回归测试
  new             从模板创建新 skill 骨架
  sync            以软链同步活跃 skills（及可选 rules）到 ~/.cursor/
  doctor          一键全量体检并生成报告
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
RULES_DIR = ROOT / "rules"
TEMPLATES_DIR = ROOT / "templates" / "skill"
REGISTRY_PATH = ROOT / "registry.json"
BACKLOG_PATH = ROOT / "evolution" / "backlog.json"
REPORTS_DIR = ROOT / "evolution" / "audit-reports"

VALID_LAYERS = [
    "00-meta",
    "01-design",
    "02-engine",
    "03-art-audio",
    "04-platform",
    "05-qa-ops",
    "06-release",
    "99-archive",
]
VALID_KINDS = {"meta", "capability_uplift", "studio_workflow"}
VALID_LIFECYCLES = {"draft", "active", "deprecated"}
VALID_ENGINES = {"any", "unity-tuanjie", "pixijs-ts", "godot", "python-tool"}
VALID_PLATFORMS = {"any", "wechat", "douyin", "taptap", "kuaishou", "huawei", "steam", "web"}
ENGINE_SKILL_IDS = {"unity-tuanjie", "pixijs-ts-minigame"}
SECRET_FILENAMES = {"api_key.local", ".env", "sa.json", "credentials.json"}

# 漂移防线：活跃 skill 不应出现已废弃配置
DRIFT_RULES = [
    (re.compile(r"127\.0\.0\.1:7898|香蕉云"), "发现已废弃代理 7898/香蕉云，现行统一走 Clash 7897"),
    (re.compile(r"默认内置\s*`?GenerateImage`?"), "发现已过期生图优先级，现行统一走 Vertex AI（vertex-media）优先"),
]


def parse_frontmatter(md_text: str) -> tuple[dict[str, str], str]:
    lines = md_text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, md_text
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, md_text

    fm_lines = lines[1:end_idx]
    data: dict[str, str] = {}
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in (">-", ">", "|-", "|"):
            buf: list[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith("  ") or fm_lines[i].strip() == ""):
                buf.append(fm_lines[i].strip())
                i += 1
            data[key] = " ".join(p for p in buf if p).strip()
            continue
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        data[key] = val
        i += 1
    body = "\n".join(lines[end_idx + 1 :])
    return data, body


def discover_skills() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    if not SKILLS_DIR.exists():
        return records
    for layer_dir in sorted(SKILLS_DIR.iterdir()):
        if not layer_dir.is_dir() or layer_dir.name.startswith("."):
            continue
        for skill_dir in sorted(layer_dir.iterdir()):
            if not skill_dir.is_dir() or skill_dir.name.startswith("."):
                continue
            skill_md = skill_dir / "SKILL.md"
            meta_file = skill_dir / "meta.json"
            evals_file = skill_dir / "evals.json"
            fm: dict[str, str] = {}
            md_text = ""
            if skill_md.exists():
                md_text = skill_md.read_text(encoding="utf-8")
                fm, _ = parse_frontmatter(md_text)
            meta: dict[str, Any] | None = None
            meta_err: str | None = None
            if meta_file.exists():
                try:
                    meta = json.loads(meta_file.read_text(encoding="utf-8"))
                except Exception as exc:
                    meta_err = str(exc)
            evals: dict[str, Any] | None = None
            evals_err: str | None = None
            if evals_file.exists():
                try:
                    evals = json.loads(evals_file.read_text(encoding="utf-8"))
                except Exception as exc:
                    evals_err = str(exc)
            scripts = (
                sorted(p.name for p in (skill_dir / "scripts").iterdir() if p.is_file() and not p.name.startswith("."))
                if (skill_dir / "scripts").is_dir()
                else []
            )
            records.append(
                {
                    "dir_name": skill_dir.name,
                    "layer_dir": layer_dir.name,
                    "path": skill_dir,
                    "rel_path": str(skill_dir.relative_to(ROOT)),
                    "skill_md": skill_md,
                    "md_text": md_text,
                    "md_lines": len(md_text.splitlines()) if md_text else 0,
                    "frontmatter": fm,
                    "meta_file": meta_file,
                    "meta": meta,
                    "meta_err": meta_err,
                    "evals_file": evals_file,
                    "evals": evals,
                    "evals_err": evals_err,
                    "scripts": scripts,
                }
            )
    return records


def run_lint() -> tuple[list[str], list[str], list[dict[str, Any]]]:
    errors: list[str] = []
    warnings: list[str] = []
    skills = discover_skills()
    all_ids: set[str] = set()
    seen_ids: dict[str, str] = {}

    # 扫描仓库敏感文件泄漏
    for p in ROOT.rglob("*"):
        if ".git" in p.parts:
            continue
        if p.is_file() and (p.name in SECRET_FILENAMES or p.name.endswith(".local") or p.name.endswith(".key")):
            errors.append(f"[SECRET] 仓库中发现禁止入库的敏感文件: {p.relative_to(ROOT)}")

    for s in skills:
        rel = s["rel_path"]
        layer = s["layer_dir"]
        dname = s["dir_name"]
        if layer not in VALID_LAYERS:
            errors.append(f"[{rel}] 非法层级目录: {layer}")
        if not re.match(r"^[a-z0-9][a-z0-9-]{1,62}$", dname):
            errors.append(f"[{rel}] 目录名不符合小写连字符规范: {dname}")

        if not s["skill_md"].exists():
            errors.append(f"[{rel}] 缺少 SKILL.md")
        else:
            if s["md_lines"] > 500:
                errors.append(f"[{rel}] SKILL.md 超过 500 行 ({s['md_lines']} 行)，请拆分到 references/")
            fm = s["frontmatter"]
            if not fm.get("name"):
                errors.append(f"[{rel}] SKILL.md 缺少 frontmatter name")
            elif fm["name"] != dname:
                errors.append(f"[{rel}] frontmatter name ({fm['name']}) 与目录名 ({dname}) 不一致")
            desc = fm.get("description", "")
            if not desc:
                errors.append(f"[{rel}] SKILL.md 缺少 frontmatter description")
            elif len(desc) > 1024:
                errors.append(f"[{rel}] description 超过 1024 字符 ({len(desc)})")

            # 检查本地脚本引用
            for ref in re.findall(r"scripts/([A-Za-z0-9_.-]+\.(?:py|mjs|sh))", s["md_text"]):
                # 仅校验引用自身技能目录的脚本（避免误报跨技能调用）
                if f"/{dname}/scripts/{ref}" in s["md_text"] or "{SKILL_DIR}/scripts/" + ref in s["md_text"]:
                    if not (s["path"] / "scripts" / ref).exists():
                        errors.append(f"[{rel}] SKILL.md 引用了不存在的脚本: scripts/{ref}")

        if not s["meta_file"].exists():
            errors.append(f"[{rel}] 缺少 meta.json")
        elif s["meta_err"]:
            errors.append(f"[{rel}] meta.json JSON 解析失败: {s['meta_err']}")
        else:
            meta = s["meta"]
            sid = meta.get("id", "")
            if sid != dname:
                errors.append(f"[{rel}] meta.json id ({sid}) 与目录名 ({dname}) 不一致")
            if sid in seen_ids:
                errors.append(f"[{rel}] 重复的 skill id: {sid}（已在 {seen_ids[sid]} 定义）")
            else:
                seen_ids[sid] = rel
                all_ids.add(sid)

            if meta.get("layer") != layer:
                errors.append(f"[{rel}] meta.json layer ({meta.get('layer')}) 与目录层 ({layer}) 不一致")
            if meta.get("kind") not in VALID_KINDS:
                errors.append(f"[{rel}] 非法 kind: {meta.get('kind')}")
            lc = meta.get("lifecycle")
            if lc not in VALID_LIFECYCLES:
                errors.append(f"[{rel}] 非法 lifecycle: {lc}")
            if not re.match(r"^[0-9]+\.[0-9]+\.[0-9]+$", str(meta.get("version", ""))):
                errors.append(f"[{rel}] 非法 version: {meta.get('version')}")
            if not re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$", str(meta.get("last_audited", ""))):
                errors.append(f"[{rel}] 非法 last_audited 日期: {meta.get('last_audited')}")
            kws = meta.get("keywords") or []
            if len(kws) < 2:
                errors.append(f"[{rel}] meta.json keywords 至少 2 个")
            for eng in meta.get("engines") or []:
                if eng not in VALID_ENGINES:
                    errors.append(f"[{rel}] 非法 engine: {eng}")
            for plat in meta.get("platforms") or []:
                if plat not in VALID_PLATFORMS:
                    errors.append(f"[{rel}] 非法 platform: {plat}")

            if layer == "99-archive":
                if lc != "deprecated":
                    errors.append(f"[{rel}] 99-archive 下必须为 lifecycle=deprecated")
                if meta.get("cursor_sync") is not False:
                    errors.append(f"[{rel}] 99-archive 下 cursor_sync 必须为 false")
            else:
                if lc == "deprecated" and meta.get("cursor_sync"):
                    errors.append(f"[{rel}] deprecated skill 不应 cursor_sync=true")
                if lc == "active":
                    for pat, msg in DRIFT_RULES:
                        if pat.search(s["md_text"]):
                            errors.append(f"[{rel}] 漂移告警: {msg}")

        if not s["evals_file"].exists():
            errors.append(f"[{rel}] 缺少 evals.json")
        elif s["evals_err"]:
            errors.append(f"[{rel}] evals.json JSON 解析失败: {s['evals_err']}")
        else:
            ev = s["evals"]
            if ev.get("skill_id") != dname:
                errors.append(f"[{rel}] evals.json skill_id ({ev.get('skill_id')}) 与目录名 ({dname}) 不一致")
            if len(ev.get("positive_prompts") or []) < 2:
                errors.append(f"[{rel}] evals.json positive_prompts 至少 2 条")
            if len(ev.get("negative_prompts") or []) < 1:
                errors.append(f"[{rel}] evals.json negative_prompts 至少 1 条")
            if len(ev.get("assertions") or []) < 1:
                errors.append(f"[{rel}] evals.json assertions 至少 1 条")

    # 校验关系图悬空引用
    for s in skills:
        meta = s["meta"]
        if not meta:
            continue
        rel = s["rel_path"]
        rels = meta.get("relations") or {}
        for field in ("depends_on", "related", "verify_with", "supersedes"):
            for target in rels.get(field) or []:
                if target not in all_ids:
                    errors.append(f"[{rel}] relations.{field} 引用了不存在的 skill: {target}")
        rep = rels.get("replaced_by")
        if rep and rep not in all_ids:
            errors.append(f"[{rel}] relations.replaced_by 引用了不存在的 skill: {rep}")

        # 校验 SKILL.md 内部引用的 references/*.md 是否存在
        if s["skill_md"].exists():
            md_text = s["skill_md"].read_text(encoding="utf-8")
            for ref_match in re.findall(r"\b(references/[A-Za-z0-9._-]+\.md)\b", md_text):
                if not (s["path"] / ref_match).exists():
                    errors.append(f"[{rel}] SKILL.md 引用了不存在的参考文档: {ref_match}")

    # 防膨胀软提醒：不死守硬上限，仅在活跃顶层 Skill 偏多时提醒核查是否存在重复可合并项
    synced_count = sum(
        1 for s in skills
        if (s["meta"] or {}).get("lifecycle") == "active" and (s["meta"] or {}).get("cursor_sync")
    )
    if synced_count > 40:
        warnings.append(
            f"[context-budget] 当前同步 Cursor 的活跃 Skill 已达 {synced_count} 个（非硬上限），"
            "建议复查是否有重复项可合并/下沉至 references/，或按需使用 `skillctl.py sync --profile unity|pixi|core`"
        )

    return errors, warnings, skills


def build_registry(skills: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    if skills is None:
        skills = discover_skills()
    by_layer: dict[str, list[str]] = {l: [] for l in VALID_LAYERS}
    entries: list[dict[str, Any]] = []
    edges: list[dict[str, str]] = []

    for s in skills:
        meta = s["meta"] or {}
        sid = meta.get("id", s["dir_name"])
        layer = meta.get("layer", s["layer_dir"])
        if layer in by_layer:
            by_layer[layer].append(sid)
        rels = meta.get("relations") or {}
        for field in ("depends_on", "related", "verify_with", "supersedes"):
            for target in rels.get(field) or []:
                edges.append({"from": sid, "type": field, "to": target})
        if rels.get("replaced_by"):
            edges.append({"from": sid, "type": "replaced_by", "to": rels["replaced_by"]})

        entries.append(
            {
                "id": sid,
                "layer": layer,
                "category": meta.get("category", ""),
                "kind": meta.get("kind", ""),
                "lifecycle": meta.get("lifecycle", ""),
                "version": meta.get("version", ""),
                "summary": meta.get("summary", ""),
                "description": s["frontmatter"].get("description", ""),
                "keywords": meta.get("keywords", []),
                "engines": meta.get("engines", []),
                "platforms": meta.get("platforms", []),
                "cursor_sync": bool(meta.get("cursor_sync", False)),
                "path": s["rel_path"],
                "md_lines": s["md_lines"],
                "scripts": s["scripts"],
                "relations": rels,
                "grounding": meta.get("grounding", {}),
                "last_audited": meta.get("last_audited", ""),
            }
        )

    rules = sorted(p.name for p in RULES_DIR.glob("*.mdc")) if RULES_DIR.exists() else []
    active_count = sum(1 for e in entries if e["lifecycle"] == "active")
    sync_count = sum(1 for e in entries if e["lifecycle"] == "active" and e["cursor_sync"])
    registry = {
        "schema_version": "1.0.0",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "stats": {
            "total_skills": len(entries),
            "active_skills": active_count,
            "cursor_synced_skills": sync_count,
            "archived_skills": sum(1 for e in entries if e["lifecycle"] == "deprecated"),
            "global_rules": len(rules),
            "relation_edges": len(edges),
        },
        "layers": by_layer,
        "rules": rules,
        "skills": entries,
        "edges": edges,
    }
    REGISTRY_PATH.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return registry


def detect_project_engine(project_path: str | None) -> str | None:
    if not project_path:
        return None
    p = Path(project_path).expanduser().resolve()
    if not p.exists():
        return None
    if (p / "ProjectSettings" / "ProjectVersion.txt").exists():
        return "unity-tuanjie"
    pkg = p / "package.json"
    if pkg.exists():
        text = pkg.read_text(encoding="utf-8", errors="ignore").lower()
        if "pixi.js" in text or "@pixi/" in text:
            return "pixijs-ts"
    if (p / "project.godot").exists():
        return "godot"
    return None


def score_skill(query: str, entry: dict[str, Any], detected_engine: str | None) -> tuple[float, list[str]]:
    if entry.get("lifecycle") != "active":
        return 0.0, []
    q_low = query.lower()
    q_compact = re.sub(r"\s+", "", q_low)
    score = 0.0
    reasons: list[str] = []

    sid = entry["id"]
    # 引擎互斥：如果检测到明确工程引擎，不匹配另一引擎专属 skill
    if detected_engine and sid in ENGINE_SKILL_IDS:
        engs = set(entry.get("engines") or [])
        if detected_engine not in engs:
            return 0.0, []
        score += 2.0
        reasons.append(f"engine_fingerprint:{detected_engine}")

    if sid in q_low:
        score += 10.0
        reasons.append(f"id:{sid}")

    for kw in entry.get("keywords") or []:
        kw_low = kw.lower().strip()
        kw_compact = re.sub(r"\s+", "", kw_low)
        if not kw_compact:
            continue
        if kw_low in q_low or kw_compact in q_compact:
            weight = 4.5 if len(kw_compact) >= 4 else 3.2
            score += weight
            reasons.append(f"kw:{kw}")

    # 词元辅助匹配（对英文与中文短语均有效）
    tokens = set(re.findall(r"[a-z0-9_.-]{3,}|[\u4e00-\u9fff]{2,}", q_low))
    desc_blob = f"{entry.get('summary', '')} {entry.get('description', '')}".lower()
    token_hits = 0
    for tok in tokens:
        if tok in desc_blob:
            token_hits += 1
    if token_hits:
        score += min(3.0, token_hits * 0.6)
        reasons.append(f"desc_hits:{token_hits}")

    return round(score, 2), reasons


def route_query(query: str, project_path: str | None = None, top_k: int = 4) -> list[dict[str, Any]]:
    if not REGISTRY_PATH.exists():
        build_registry()
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    detected_engine = detect_project_engine(project_path)
    scored: list[dict[str, Any]] = []
    for entry in reg["skills"]:
        sc, reasons = score_skill(query, entry, detected_engine)
        if sc > 0:
            scored.append(
                {
                    "id": entry["id"],
                    "layer": entry["layer"],
                    "score": sc,
                    "reasons": reasons,
                    "summary": entry["summary"],
                    "path": entry["path"],
                }
            )
    scored.sort(key=lambda x: (-x["score"], x["layer"], x["id"]))
    # 引擎互斥裁切（即使未传 project，也最多保留 1 个高分引擎 skill）
    out: list[dict[str, Any]] = []
    engine_picked = False
    for item in scored:
        if item["id"] in ENGINE_SKILL_IDS:
            if engine_picked:
                continue
            engine_picked = True
        out.append(item)
        if len(out) >= top_k:
            break
    return out


def run_test_routing() -> tuple[int, int, list[str]]:
    skills = discover_skills()
    build_registry(skills)
    passed = 0
    total = 0
    failures: list[str] = []

    for s in skills:
        meta = s["meta"] or {}
        if meta.get("lifecycle") != "active":
            continue
        ev = s["evals"] or {}
        sid = meta["id"]
        for p in ev.get("positive_prompts") or []:
            total += 1
            res = route_query(p, top_k=3)
            hit_ids = [r["id"] for r in res]
            if sid in hit_ids:
                passed += 1
            else:
                failures.append(f"[POS MISS] {sid} <- '{p}' | got={hit_ids}")
        for p in ev.get("negative_prompts") or []:
            total += 1
            res = route_query(p, top_k=1)
            top_id = res[0]["id"] if res else None
            if top_id != sid:
                passed += 1
            else:
                failures.append(f"[NEG HIT ] {sid} <- '{p}' | wrongly ranked #1")
    return passed, total, failures


def cmd_new(args: argparse.Namespace) -> int:
    if "/" not in args.target:
        print("错误：参数格式应为 <layer>/<skill-name>，例如 02-engine/godot-2d", file=sys.stderr)
        return 1
    layer, sid = args.target.split("/", 1)
    if layer not in VALID_LAYERS or layer == "99-archive":
        print(f"错误：非法层级 {layer}，可选: {', '.join(l for l in VALID_LAYERS if l != '99-archive')}", file=sys.stderr)
        return 1
    if not re.match(r"^[a-z0-9][a-z0-9-]{1,62}$", sid):
        print(f"错误：skill 名必须为小写字母/数字/连字符: {sid}", file=sys.stderr)
        return 1
    dest = SKILLS_DIR / layer / sid
    if dest.exists():
        print(f"错误：目录已存在: {dest}", file=sys.stderr)
        return 1
    dest.mkdir(parents=True)
    today = date.today().isoformat()
    category = layer.split("-", 1)[1]
    summary = args.summary or f"{sid} 游戏研发技能"
    title = sid.replace("-", " ").title()
    desc = f"{summary}. Use when working on {sid} tasks."

    repls = {
        "{{SKILL_ID}}": sid,
        "{{LAYER}}": layer,
        "{{CATEGORY}}": category,
        "{{SUMMARY}}": summary,
        "{{TITLE}}": title,
        "{{DESCRIPTION}}": desc,
        "{{DATE}}": today,
    }
    for fname in ("SKILL.md", "meta.json", "evals.json"):
        raw = (TEMPLATES_DIR / fname).read_text(encoding="utf-8")
        for k, v in repls.items():
            raw = raw.replace(k, v)
        if fname == "meta.json" and args.kind:
            raw = raw.replace('"studio_workflow"', f'"{args.kind}"')
        (dest / fname).write_text(raw, encoding="utf-8")
    print(f"已创建 Skill 骨架: {dest.relative_to(ROOT)}")
    print("下一步：完善 SKILL.md / meta.json / evals.json，然后运行 python3 scripts/skillctl.py doctor")
    return 0


CORE_PROFILE_LAYERS = {"00-meta", "01-design", "05-qa-ops", "06-release"}
CORE_PROFILE_EXTRA_IDS = {"gameplay-feel-juice", "minigame-ui-ux", "vertex-media"}


def skill_matches_profile(skill: dict[str, Any], profile: str) -> bool:
    meta = skill["meta"] or {}
    if meta.get("lifecycle") != "active" or not meta.get("cursor_sync"):
        return False
    if profile == "full":
        return True
    engines = set(meta.get("engines") or ["any"])
    if profile == "unity":
        return "any" in engines or "unity-tuanjie" in engines
    if profile == "pixi":
        return "any" in engines or "pixijs-ts" in engines
    if profile == "core":
        return meta.get("layer") in CORE_PROFILE_LAYERS or meta.get("id") in CORE_PROFILE_EXTRA_IDS
    return True


def cmd_sync(args: argparse.Namespace) -> int:
    cursor_dir = Path(args.cursor_dir).expanduser().resolve()
    cursor_skills = cursor_dir / "skills"
    cursor_rules = cursor_dir / "rules"
    secret_store = Path.home() / ".config" / "dk-skills"
    backup_dir = cursor_dir / f".backup-before-dev-skill-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    apply = args.apply
    profile = args.profile

    skills = discover_skills()
    active_sync = [s for s in skills if skill_matches_profile(s, profile)]
    active_ids = {s["dir_name"] for s in active_sync}
    deselected = [s for s in skills if s["dir_name"] not in active_ids]

    print(f"模式: {'APPLY（实际写入）' if apply else 'DRY-RUN（仅预览）'} | Profile: {profile}")
    print(f"目标 Cursor 目录: {cursor_dir}")
    print(f"待同步活跃 Skill: {len(active_sync)} 个")

    if apply:
        cursor_skills.mkdir(parents=True, exist_ok=True)

    for s in active_sync:
        sid = s["dir_name"]
        src = s["path"].resolve()
        dst = cursor_skills / sid

        # 保护原目录里的本地秘钥
        if dst.exists() and not dst.is_symlink():
            for sec_name in ("api_key.local",):
                sec_file = dst / sec_name
                if sec_file.exists():
                    target_sec = secret_store / sid / sec_name
                    print(f"  [SECRET MIGRATE] {sec_file} -> {target_sec}")
                    if apply:
                        target_sec.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(sec_file, target_sec)
                        os.chmod(target_sec, 0o600)

        if dst.is_symlink():
            if dst.resolve() == src:
                print(f"  [OK  ] {sid} -> {src.relative_to(ROOT)}")
                continue
            print(f"  [RELINK] {sid}: {dst.resolve()} -> {src}")
            if apply:
                dst.unlink()
                dst.symlink_to(src)
        elif dst.exists():
            print(f"  [BACKUP+LINK] {sid}: 原目录备份至 {backup_dir.name}/skills/{sid}，建软链 -> {src}")
            if apply:
                btarget = backup_dir / "skills" / sid
                btarget.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(dst), str(btarget))
                dst.symlink_to(src)
        else:
            print(f"  [LINK] {sid} -> {src}")
            if apply:
                dst.symlink_to(src)

    for s in deselected:
        sid = s["dir_name"]
        meta = s["meta"] or {}
        dst = cursor_skills / sid
        if dst.is_symlink() and str(dst.resolve()).startswith(str(ROOT)):
            reason = "已归档" if meta.get("lifecycle") == "deprecated" else f"不在 profile={profile} 中"
            print(f"  [UNLINK] 移除软链 {sid} ({reason})")
            if apply:
                dst.unlink()
        elif meta.get("lifecycle") == "deprecated" and dst.exists():
            print(f"  [INFO ARCHIVED] {sid} 已归档，本机仍保留旧目录 {dst}（未自动删除）")

    if args.include_rules and RULES_DIR.exists():
        print(f"待同步全局 Rules: {len(list(RULES_DIR.glob('*.mdc')))} 条")
        if apply:
            cursor_rules.mkdir(parents=True, exist_ok=True)
        for rule in sorted(RULES_DIR.glob("*.mdc")):
            src = rule.resolve()
            dst = cursor_rules / rule.name
            if dst.is_symlink() and dst.resolve() == src:
                print(f"  [RULE OK] {rule.name}")
            elif dst.exists() or dst.is_symlink():
                print(f"  [RULE BACKUP+LINK] {rule.name} -> {src}")
                if apply:
                    if dst.is_symlink():
                        dst.unlink()
                    else:
                        btarget = backup_dir / "rules" / rule.name
                        btarget.parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(dst), str(btarget))
                    dst.symlink_to(src)
            else:
                print(f"  [RULE LINK] {rule.name} -> {src}")
                if apply:
                    dst.symlink_to(src)
    return 0


def cmd_doctor(_args: argparse.Namespace) -> int:
    errors, warnings, skills = run_lint()
    reg = build_registry(skills)
    passed, total, routing_failures = run_test_routing()
    rate = (passed / total * 100.0) if total else 100.0

    backlog_open: list[dict[str, Any]] = []
    if BACKLOG_PATH.exists():
        bl = json.loads(BACKLOG_PATH.read_text(encoding="utf-8"))
        backlog_open = [i for i in bl.get("items", []) if i.get("status") == "open"]

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / f"doctor-{date.today().isoformat()}.md"
    lines = [
        f"# dev-skill 体检报告 ({datetime.now().strftime('%Y-%m-%d %H:%M')})",
        "",
        f"- Skill 总数：{reg['stats']['total_skills']}（活跃 {reg['stats']['active_skills']} / 归档 {reg['stats']['archived_skills']} / 同步 Cursor {reg['stats']['cursor_synced_skills']}）",
        f"- 全局 Rules：{reg['stats']['global_rules']} 条",
        f"- 关系边：{reg['stats']['relation_edges']} 条",
        f"- Lint 错误：{len(errors)}，告警：{len(warnings)}",
        f"- 路由回归：{passed}/{total} ({rate:.1f}%)",
        f"- 待演进需求（backlog open）：{len(backlog_open)} 项",
        "",
    ]
    if errors:
        lines.append("## Lint 错误")
        lines.extend(f"- {e}" for e in errors)
        lines.append("")
    if routing_failures:
        lines.append("## 路由未命中项")
        lines.extend(f"- {f}" for f in routing_failures)
        lines.append("")
    if backlog_open:
        lines.append("## 演化待办")
        lines.extend(f"- [{i['priority']}] {i['id']} ({i['target_layer']}): {i['title']}" for i in backlog_open)
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n".join(lines))
    print(f"报告已写入: {report_path.relative_to(ROOT)}")
    return 0 if not errors and not routing_failures else 1


def cmd_eval_plan(args: argparse.Namespace) -> int:
    skills = discover_skills()
    target = next((s for s in skills if s["dir_name"] == args.skill_id), None)
    if not target:
        print(f"错误：未找到 skill `{args.skill_id}`", file=sys.stderr)
        return 1
    meta = target["meta"] or {}
    ev = target["evals"] or {}
    pos = ev.get("positive_prompts") or []
    neg = ev.get("negative_prompts") or []
    asserts = ev.get("assertions") or []

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORTS_DIR / f"eval-{args.skill_id}-{date.today().isoformat()}.md"
    lines = [
        f"# With-Skill vs Baseline A/B 盲测评测卡：`{args.skill_id}`",
        "",
        f"- 日期：{date.today().isoformat()}",
        f"- 层级：`{meta.get('layer', target['layer_dir'])}` | 类型：`{meta.get('kind', '-')}` | 版本：`{meta.get('version', '-')}`",
        f"- 路径：`{target['rel_path']}`",
        "",
        "## 1. 评测方法（双分支盲测）",
        "",
        "1. 对下方每个 Positive Prompt，分别起两个无历史上下文的干净子任务：",
        f"   - **Branch A（With-Skill）**：先阅读 `{target['rel_path']}/SKILL.md` 再执行。",
        "   - **Branch B（Baseline）**：不加载该 Skill，仅凭模型默认能力执行。",
        "2. 将两个分支产出匿名编号为输出 #1 / #2，按下方 Assertions 逐条打分（PASS=1 / FAIL=0）。",
        "3. 记录耗时与工具调用轮数，最后汇总决定保留、重写还是退场。",
        "",
        "## 2. 测试 Prompts",
        "",
        "### 正例（应明显受益于本 Skill）",
    ]
    for i, p in enumerate(pos, 1):
        lines.append(f"{i}. `{p}`")
    lines.extend(["", "### 负例（不应被误触发）"])
    for i, p in enumerate(neg, 1):
        lines.append(f"{i}. `{p}`")
    lines.extend(["", "## 3. 客观断言（Assertions）", ""])
    for i, a in enumerate(asserts, 1):
        lines.append(f"- [ ] **A{i}**：{a}")
    lines.extend([
        "",
        "## 4. A/B 对比评分表",
        "",
        "| 维度 | Branch A (With-Skill) | Branch B (Baseline) | 差值 (A - B) |",
        "|---|---:|---:|---:|",
        f"| Assertions 通过率（共 {len(asserts)} 条） | / {len(asserts)} | / {len(asserts)} | |",
        "| 工具调用次数 / 轮数 | | | |",
        "| 完成耗时（秒） | | | |",
        "| 是否出现返工或编造事实 | | | |",
        "",
        "## 5. 结论（Keep / Rewrite / Retire）",
        "",
        "- [ ] **Keep**：With-Skill 通过率明显高于 Baseline（或流程合规性不可替代）",
        "- [ ] **Rewrite**：差异不明显，需删除常识废话、补强反模式与可执行脚本",
        "- [ ] **Retire**：仅 `capability_uplift` 且 Baseline 已达 100%，归档至 `99-archive/`",
        "",
    ])
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成 A/B 评测卡: {out_path.relative_to(ROOT)}")
    print(f"包含 {len(pos)} 条正例、{len(neg)} 条负例、{len(asserts)} 条断言。")
    return 0


def cmd_capture(args: argparse.Namespace) -> int:
    if args.layer not in VALID_LAYERS or args.layer == "99-archive":
        print(f"错误：非法层级 `{args.layer}`", file=sys.stderr)
        return 1
    if BACKLOG_PATH.exists():
        data = json.loads(BACKLOG_PATH.read_text(encoding="utf-8"))
    else:
        data = {"updated_at": date.today().isoformat(), "items": []}
    items = data.setdefault("items", [])
    max_num = 0
    for it in items:
        m = re.match(r"^EV-(\d+)$", str(it.get("id", "")))
        if m:
            max_num = max(max_num, int(m.group(1)))
    new_id = f"EV-{max_num + 1:03d}"
    entry: dict[str, Any] = {
        "id": new_id,
        "status": "open",
        "priority": args.priority,
        "target_layer": args.layer,
        "title": args.title,
        "reason": args.reason or "研发实战复盘捕获的踩坑/新范式",
        "created_at": date.today().isoformat(),
    }
    if args.skill:
        entry["target_skill"] = args.skill
    items.append(entry)
    data["updated_at"] = date.today().isoformat()
    BACKLOG_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"已写入演化待办 {new_id}: [{args.priority}] ({args.layer}) {args.title}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="dev-skill 分层技能库治理工具")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("lint", help="静态检查全部 skills 与敏感文件")
    sub.add_parser("build-registry", help="重建 registry.json")

    p_route = sub.add_parser("route", help="模拟路由器")
    p_route.add_argument("query", help="用户请求文本")
    p_route.add_argument("--project", help="目标工程路径，用于检测引擎指纹")
    p_route.add_argument("--top", type=int, default=4, help="返回最多条数")

    sub.add_parser("test-routing", help="执行全仓 evals.json 触发路由回归测试")

    p_new = sub.add_parser("new", help="创建新 skill 骨架")
    p_new.add_argument("target", help="<layer>/<skill-name>")
    p_new.add_argument("--summary", help="一句话简介")
    p_new.add_argument("--kind", choices=sorted(VALID_KINDS), default="studio_workflow")

    p_sync = sub.add_parser("sync", help="软链同步到 ~/.cursor/")
    p_sync.add_argument("--apply", action="store_true", help="真正执行（默认 dry-run）")
    p_sync.add_argument("--dry-run", action="store_true", help="仅预览计划")
    p_sync.add_argument("--profile", choices=("full", "core", "unity", "pixi"), default="full", help="按引擎/场景裁剪挂载集")
    p_sync.add_argument("--include-rules", action="store_true", help="同时同步 rules/*.mdc")
    p_sync.add_argument("--cursor-dir", default="~/.cursor", help="Cursor 配置目录")

    p_eval = sub.add_parser("eval-plan", help="生成 With-Skill vs Baseline A/B 盲测评测卡")
    p_eval.add_argument("skill_id", help="目标 skill id")

    p_cap = sub.add_parser("capture", help="将实战踩坑或经验一键登记到 evolution/backlog.json")
    p_cap.add_argument("--layer", required=True, help="目标层级，如 04-platform")
    p_cap.add_argument("--title", required=True, help="待办标题")
    p_cap.add_argument("--skill", help="关联的既有 skill id（可选）")
    p_cap.add_argument("--priority", choices=("P0", "P1", "P2", "P3"), default="P1")
    p_cap.add_argument("--reason", help="背景与复盘原因")

    sub.add_parser("doctor", help="全量体检 + 重建索引 + 路由测试 + 生成报告")

    args = ap.parse_args()
    if args.cmd == "lint":
        errors, warnings, skills = run_lint()
        print(f"扫描 Skill: {len(skills)} 个 | 错误: {len(errors)} | 告警: {len(warnings)}")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN : {w}")
        return 0 if not errors else 1
    if args.cmd == "build-registry":
        reg = build_registry()
        print(f"已更新 {REGISTRY_PATH.relative_to(ROOT)} -> {reg['stats']}")
        return 0
    if args.cmd == "route":
        res = route_query(args.query, project_path=args.project, top_k=args.top)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "test-routing":
        passed, total, failures = run_test_routing()
        rate = (passed / total * 100.0) if total else 100.0
        print(f"路由回归: {passed}/{total} ({rate:.1f}%)")
        for f in failures:
            print(f"  {f}")
        return 0 if not failures else 1
    if args.cmd == "new":
        return cmd_new(args)
    if args.cmd == "sync":
        return cmd_sync(args)
    if args.cmd == "eval-plan":
        return cmd_eval_plan(args)
    if args.cmd == "capture":
        return cmd_capture(args)
    if args.cmd == "doctor":
        return cmd_doctor(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
