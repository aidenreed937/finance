#!/usr/bin/env python3
"""Sync a local Codex/agents skill into WindClaw's local workspace.

WindClaw runtime shape:
  ~/.openclaw-windclaw/users/<user-id>/openclaw/workspace/
    skills/main-<skill-name>/SKILL.md
    .windclaw-skills.json
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_CONFIG = "scripts/sync_skill_to_windclaw.config.json"


def die(message: str) -> None:
    print(f"错误: {message}", file=sys.stderr)
    sys.exit(1)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_sync_config(config_path: Path) -> dict[str, Any]:
    if not config_path.is_file():
        die(f"缺少同步配置: {config_path}")
    with config_path.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        die(f"同步配置不是 JSON object: {config_path}")
    if not isinstance(data.get("defaultSource"), str) or not data["defaultSource"]:
        die("同步配置缺少 defaultSource")
    return data


def config_list(data: dict[str, Any], key: str) -> list[str]:
    value = data.get(key, [])
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        die(f"同步配置 {key} 必须是字符串数组")
    return value


def config_bool(data: dict[str, Any], key: str, default: bool = False) -> bool:
    value = data.get(key, default)
    if not isinstance(value, bool):
        die(f"同步配置 {key} 必须是 boolean")
    return value


def config_optional_str(data: dict[str, Any], key: str) -> str | None:
    value = data.get(key)
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        die(f"同步配置 {key} 必须是字符串或 null")
    return value


def infer_windclaw_user_id(path: Path) -> str | None:
    parts = path.resolve().parts
    for index, part in enumerate(parts):
        if (
            part == ".openclaw-windclaw"
            and index + 2 < len(parts)
            and parts[index + 1] == "users"
        ):
            return parts[index + 2]
    return None


def validate_workspace(workspace: Path, user_id: str | None, source_label: str) -> Path:
    workspace = workspace.expanduser().resolve()
    if not workspace.is_dir():
        die(f"{source_label} 指向的 WindClaw workspace 不存在: {workspace}")

    metadata_path = workspace / ".windclaw-skills.json"
    if not metadata_path.is_file():
        die(f"{source_label} 不是有效 WindClaw workspace，缺少: {metadata_path}")

    skills_dir = workspace / "skills"
    if not skills_dir.is_dir():
        die(f"{source_label} 不是有效 WindClaw workspace，缺少: {skills_dir}")

    actual_user_id = infer_windclaw_user_id(workspace)
    if user_id and actual_user_id and actual_user_id != user_id:
        die(
            f"{source_label} 用户不匹配: 配置 userId={user_id}, "
            f"路径 userId={actual_user_id}"
        )

    return workspace


def workspace_from_skills_dir(skills_dir: str, user_id: str | None, source_label: str) -> Path:
    path = Path(skills_dir).expanduser().resolve()
    if path.name != "skills":
        die(f"{source_label} 必须指向 WindClaw workspace/skills 目录: {path}")
    return validate_workspace(path.parent, user_id, source_label)


def parse_frontmatter(skill_md: Path) -> dict[str, str]:
    if not skill_md.is_file():
        die(f"缺少 SKILL.md: {skill_md}")

    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        die(f"SKILL.md 缺少 YAML frontmatter: {skill_md}")

    data: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        key, raw_value = line.split(":", 1)
        key = key.strip()
        value = raw_value.strip()
        if (
            len(value) >= 2
            and value[0] == value[-1]
            and value[0] in {"'", '"'}
        ):
            value = value[1:-1]
        data[key] = value

    if not data.get("name"):
        die(f"无法从 SKILL.md frontmatter 解析 name: {skill_md}")
    return data


def should_exclude(path: Path, exclude_names: set[str], exclude_patterns: set[str]) -> bool:
    for part in path.parts:
        if part in exclude_names:
            return True
    return any(fnmatch.fnmatch(path.name, pattern) for pattern in exclude_patterns)


def discover_workspaces(home: Path, user_id: str | None) -> list[Path]:
    users_root = home / ".openclaw-windclaw" / "users"
    if not users_root.is_dir():
        return []

    workspaces: list[Path] = []
    user_dirs = [users_root / user_id] if user_id else sorted(users_root.iterdir())
    for user_dir in user_dirs:
        workspace = user_dir / "openclaw" / "workspace"
        if workspace.is_dir():
            workspaces.append(workspace)
    return workspaces


def workspace_mtime(workspace: Path) -> float:
    candidates = [
        workspace / ".windclaw-context-state.json",
        workspace / ".windclaw-skills.json",
        workspace,
    ]
    return max(path.stat().st_mtime for path in candidates if path.exists())


def resolve_targets(
    *,
    workspace: str | None,
    skills_dir: str | None,
    user_id: str | None,
    all_users: bool,
) -> list[Path]:
    if skills_dir:
        return [workspace_from_skills_dir(skills_dir, user_id, "skillsDir")]

    if workspace:
        return [validate_workspace(Path(workspace), user_id, "workspace")]

    env_skills = os.environ.get("WINDCLAW_SKILLS_TARGET")
    if env_skills:
        return [workspace_from_skills_dir(env_skills, user_id, "WINDCLAW_SKILLS_TARGET")]

    env_workspace = os.environ.get("WINDCLAW_WORKSPACE")
    if env_workspace:
        return [validate_workspace(Path(env_workspace), user_id, "WINDCLAW_WORKSPACE")]

    workspaces = discover_workspaces(Path.home(), user_id)
    if not workspaces:
        die("未发现 WindClaw workspace；请传 --workspace 或 --skills-dir")

    if all_users:
        return [validate_workspace(path, user_id, "auto-discovery") for path in workspaces]

    return [validate_workspace(max(workspaces, key=workspace_mtime), user_id, "auto-discovery")]


def copy_skill_tree(
    src: Path,
    dst: Path,
    dry_run: bool,
    prune: bool,
    exclude_names: set[str],
    exclude_patterns: set[str],
) -> list[str]:
    planned: list[str] = []

    if prune and dst.exists():
        if dry_run:
            planned.append(f"prune {dst}")
        else:
            shutil.rmtree(dst)

    for src_path in sorted(src.rglob("*")):
        rel = src_path.relative_to(src)
        if should_exclude(rel, exclude_names, exclude_patterns):
            continue

        dst_path = dst / rel
        if src_path.is_dir():
            if dry_run:
                planned.append(f"mkdir {dst_path}")
            else:
                dst_path.mkdir(parents=True, exist_ok=True)
            continue

        if dry_run:
            planned.append(f"copy {src_path} -> {dst_path}")
        else:
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_path, dst_path)

    return planned


def load_metadata(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"schemaVersion": 1, "skills": {}}
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        die(f"元数据不是 JSON object: {path}")
    if not isinstance(data.get("skills"), dict):
        data["skills"] = {}
    if "schemaVersion" not in data:
        data["schemaVersion"] = 1
    return data


def write_metadata(path: Path, data: dict[str, Any], dry_run: bool) -> None:
    if dry_run:
        return
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    tmp_path.replace(path)


def update_skill_metadata(
    metadata_path: Path,
    slug: str,
    runtime_key: str,
    skill_name: str,
    dry_run: bool,
    force_overwrite: bool,
) -> dict[str, Any]:
    data = load_metadata(metadata_path)
    skills = data["skills"]
    now = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace(
        "+00:00",
        "Z",
    )
    existing = skills.get(slug)
    if isinstance(existing, dict):
        source_type = existing.get("sourceType")
        if source_type and source_type != "local" and not force_overwrite:
            die(
                f"目标已存在非 local skill: {slug} (sourceType={source_type}); "
                "如确认覆盖，请使用 --force-overwrite"
            )

    installed_at = (
        existing.get("installedAt")
        if isinstance(existing, dict) and existing.get("installedAt")
        else now
    )

    entry = dict(existing) if isinstance(existing, dict) else {}
    entry.update({
        "slug": slug,
        "name": skill_name,
        "runtimeKey": runtime_key,
        "sourceType": "local",
        "installedVersion": "unknown",
        "origin": "workspace-direct-write",
        "installedAt": installed_at,
        "updatedAt": now,
    })
    skills[slug] = entry
    data["updatedAt"] = now
    write_metadata(metadata_path, data, dry_run)
    return skills[slug]


def sync_to_workspace(
    source: Path,
    workspace: Path,
    frontmatter: dict[str, str],
    dry_run: bool,
    prune: bool,
    also_install_dir: bool,
    runtime_prefix: str,
    exclude_names: set[str],
    exclude_patterns: set[str],
    force_overwrite: bool,
) -> None:
    slug = frontmatter["name"]
    runtime_key = f"{runtime_prefix}{slug}"
    skills_dir = workspace / "skills"
    runtime_dir = skills_dir / runtime_key
    metadata_path = workspace / ".windclaw-skills.json"

    if not workspace.is_dir():
        die(f"WindClaw workspace 不存在: {workspace}")

    if not dry_run:
        skills_dir.mkdir(parents=True, exist_ok=True)

    print(f"workspace: {workspace}")
    print(f"source:    {source}")
    print(f"runtime:   {runtime_dir}")
    print(f"metadata:  {metadata_path}")

    planned = copy_skill_tree(
        source,
        runtime_dir,
        dry_run=dry_run,
        prune=prune,
        exclude_names=exclude_names,
        exclude_patterns=exclude_patterns,
    )
    if also_install_dir:
        planned.extend(
            copy_skill_tree(
                source,
                skills_dir / slug,
                dry_run=dry_run,
                prune=prune,
                exclude_names=exclude_names,
                exclude_patterns=exclude_patterns,
            )
        )

    entry = update_skill_metadata(
        metadata_path=metadata_path,
        slug=slug,
        runtime_key=runtime_key,
        skill_name=frontmatter.get("display_name") or slug,
        dry_run=dry_run,
        force_overwrite=force_overwrite,
    )

    if dry_run:
        for item in planned[:80]:
            print(f"  {item}")
        if len(planned) > 80:
            print(f"  ... {len(planned) - 80} more planned operations")
        print("metadata entry:")
        print(json.dumps(entry, ensure_ascii=False, indent=2))
        return

    if not (runtime_dir / "SKILL.md").is_file():
        die(f"同步后仍缺少 runtime SKILL.md: {runtime_dir / 'SKILL.md'}")

    metadata = load_metadata(metadata_path)
    actual = metadata["skills"].get(slug)
    if not isinstance(actual, dict) or actual.get("runtimeKey") != runtime_key:
        die(f"元数据校验失败: {metadata_path}")

    print("完成: runtime skill 和 .windclaw-skills.json 已更新")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="同步本地 skill 到 WindClaw active workspace",
    )
    parser.add_argument(
        "source",
        nargs="?",
        help="本地 skill 目录；未传时读取配置 defaultSource",
    )
    parser.add_argument(
        "--config",
        default=DEFAULT_CONFIG,
        help=f"同步配置路径，默认 {DEFAULT_CONFIG}",
    )
    parser.add_argument("--workspace", help="覆盖配置中的 WindClaw workspace 目录")
    parser.add_argument("--skills-dir", help="覆盖配置中的 WindClaw workspace/skills 目录")
    parser.add_argument("--user-id", help="覆盖配置中的 WindClaw 用户 id")
    parser.add_argument(
        "--all-users",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="同步到全部本地用户，覆盖配置 allUsers",
    )
    parser.add_argument(
        "--also-install-dir",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="同时写入 skills/<slug>，覆盖配置 alsoInstallDir",
    )
    parser.add_argument(
        "--prune",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="同步前删除目标 runtime 目录，覆盖配置 prune",
    )
    parser.add_argument(
        "--force-overwrite",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="允许覆盖已存在的非 local skill，覆盖配置 forceOverwrite",
    )
    parser.add_argument("--dry-run", action="store_true", help="只预览，不写入 WindClaw")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config_path = Path(args.config)
    if not config_path.is_absolute():
        config_path = repo_root() / config_path
    config = load_sync_config(config_path.resolve())

    source = Path(args.source or config["defaultSource"])
    if not source.is_absolute():
        source = repo_root() / source
    source = source.resolve()

    if not source.is_dir():
        die(f"源 skill 目录不存在: {source}")
    frontmatter = parse_frontmatter(source / "SKILL.md")
    runtime_prefix = str(config.get("runtimePrefix", "main-"))
    exclude_names = set(config_list(config, "excludeNames"))
    exclude_patterns = set(config_list(config, "excludePatterns"))
    workspace = args.workspace or config_optional_str(config, "workspace")
    skills_dir = args.skills_dir or config_optional_str(config, "skillsDir")
    user_id = args.user_id or config_optional_str(config, "userId")
    all_users = (
        args.all_users
        if args.all_users is not None
        else config_bool(config, "allUsers", False)
    )
    also_install_dir = (
        args.also_install_dir
        if args.also_install_dir is not None
        else config_bool(config, "alsoInstallDir", False)
    )
    prune = args.prune if args.prune is not None else config_bool(config, "prune", False)
    force_overwrite = (
        args.force_overwrite
        if args.force_overwrite is not None
        else config_bool(config, "forceOverwrite", False)
    )

    targets = resolve_targets(
        workspace=workspace,
        skills_dir=skills_dir,
        user_id=user_id,
        all_users=all_users,
    )
    print(f"skill:     {frontmatter['name']}")
    print(f"config:    {config_path.resolve()}")
    print(f"mode:      {'dry-run' if args.dry_run else 'write'}")
    print("")

    for index, workspace in enumerate(targets, start=1):
        if index > 1:
            print("")
        sync_to_workspace(
            source=source,
            workspace=workspace,
            frontmatter=frontmatter,
            dry_run=args.dry_run,
            prune=prune,
            also_install_dir=also_install_dir,
            runtime_prefix=runtime_prefix,
            exclude_names=exclude_names,
            exclude_patterns=exclude_patterns,
            force_overwrite=force_overwrite,
        )


if __name__ == "__main__":
    main()
