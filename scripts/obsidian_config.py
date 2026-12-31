#!/usr/bin/env python3
"""Export an Obsidian vault's configuration into this repo, or install it into a vault."""

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"

# Per-machine state: open tabs, recent notes and caches that name private notes.
EXCLUDED_NAMES = {
    ".DS_Store",
    "workspace.json",
    "workspace-mobile.json",
    "workspaces.json",
    "core-plugins-migration.json",
    "cursor-positions.json",
    "cache.json",
}

# Settings keys that are sync state or note history rather than configuration.
STATE_KEYS = {
    "granola-sync": {"latestSyncTime", "_folderMapCache"},
    "recent-files-obsidian": {"recentFiles"},
}

SECRET_KEY = re.compile(
    r"(api_?key|secret|password|passwd|private_?key|(access|auth|refresh|bearer|api|id)_?token|^token$)", re.I
)


def is_secret(key, value):
    return isinstance(value, str) and value != "" and bool(SECRET_KEY.search(key))


def strip_secrets(node, path=""):
    """Blank every secret in place and return the paths that were blanked."""
    found = []
    items = node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()
    for key, value in list(items):
        here = f"{path}.{key}" if path else str(key)
        if is_secret(str(key), value):
            node[key] = ""
            found.append(here)
        else:
            found += strip_secrets(value, here)
    return found


def restore_secrets(node, local):
    """Fill secrets that are blank in the repo with the values already on this machine."""
    if isinstance(node, dict) and isinstance(local, dict):
        for key, value in node.items():
            if value == "" and is_secret(key, local.get(key)):
                node[key] = local[key]
            else:
                restore_secrets(value, local.get(key))
    elif isinstance(node, list) and isinstance(local, list):
        for value, local_value in zip(node, local):
            restore_secrets(value, local_value)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def config_files(root):
    return sorted(p for p in root.rglob("*") if p.is_file() and p.name not in EXCLUDED_NAMES)


def obsidian_running():
    for name in ("Obsidian", "obsidian"):
        if subprocess.run(["pgrep", "-x", name], stdout=subprocess.DEVNULL, check=False).returncode == 0:
            return True
    return False


def export(vault):
    source = vault / ".obsidian"
    if not (source / "app.json").is_file():
        sys.exit(f"No Obsidian configuration found in {source}")
    staging = CONFIG_DIR.with_name("config.tmp")
    if staging.exists():
        shutil.rmtree(staging)
    appearance = source / "appearance.json"
    theme = read_json(appearance).get("cssTheme") if appearance.is_file() else None
    for path in config_files(source):
        parts = path.relative_to(source).parts
        if parts[0] == "themes" and parts[1] != theme:
            continue
        target = staging / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix != ".json":
            shutil.copyfile(path, target)
            continue
        data = read_json(path)
        if path.name == "data.json" and isinstance(data, dict):
            for key in STATE_KEYS.get(path.parent.name, ()):
                data.pop(key, None)
        for secret in strip_secrets(data):
            print(f"  removed secret: {path.relative_to(source)} -> {secret}")
        write_json(target, data)
    if CONFIG_DIR.exists():
        shutil.rmtree(CONFIG_DIR)
    staging.rename(CONFIG_DIR)
    print(f"Exported {source} -> {CONFIG_DIR}")


def install(vault, force):
    if not CONFIG_DIR.is_dir():
        sys.exit("config/ is missing: run 'make export' first")
    target_root = vault / ".obsidian"
    if target_root.exists():
        # A running Obsidian writes its in-memory settings back over these files.
        if obsidian_running() and not force:
            sys.exit("Obsidian is running. Quit it (Cmd+Q) and try again, or use FORCE=1.")
        backup = vault / f".obsidian.backup-{datetime.now():%Y%m%d-%H%M%S-%f}"
        shutil.copytree(target_root, backup)
        print(f"Previous configuration saved in {backup}")
    for path in config_files(CONFIG_DIR):
        target = target_root / path.relative_to(CONFIG_DIR)
        target.parent.mkdir(parents=True, exist_ok=True)
        if path.name == "data.json" and target.is_file():
            data, local = read_json(path), read_json(target)
            restore_secrets(data, local)
            for key in STATE_KEYS.get(path.parent.name, ()):
                if key in local:
                    data[key] = local[key]
            write_json(target, data)
        else:
            shutil.copyfile(path, target)
    daily = target_root / "daily-notes.json"
    if daily.is_file():
        (vault / read_json(daily).get("folder", "").strip("/")).mkdir(parents=True, exist_ok=True)
    print(f"Installed configuration in {vault}")


def check():
    """Fail if a secret, private state file or broken plugin is in config/."""
    problems = [f"private state file: {p}" for p in CONFIG_DIR.rglob("*") if p.name in EXCLUDED_NAMES - {".DS_Store"}]
    for path in CONFIG_DIR.rglob("*.json"):
        problems += [f"secret in {path.relative_to(CONFIG_DIR)}: {s}" for s in strip_secrets(read_json(path))]
    plugins = read_json(CONFIG_DIR / "community-plugins.json")
    for plugin in plugins:
        folder = CONFIG_DIR / "plugins" / plugin
        if not (folder / "main.js").is_file() or not (folder / "manifest.json").is_file():
            problems.append(f"enabled plugin without files: {plugin}")
    theme = read_json(CONFIG_DIR / "appearance.json").get("cssTheme")
    if theme and not (CONFIG_DIR / "themes" / theme / "theme.css").is_file():
        problems.append(f"active theme without files: {theme}")
    if problems:
        sys.exit("\n".join(problems))
    print(f"OK: {len(plugins)} plugins, theme {theme or 'default'}, no secrets found")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["export", "install", "check"])
    parser.add_argument("--vault", type=lambda value: Path(value).expanduser().resolve())
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if args.command == "check":
        check()
        return
    if args.vault is None:
        parser.error("--vault is required")
    if args.command == "export":
        export(args.vault)
        check()
    else:
        install(args.vault, args.force)


if __name__ == "__main__":
    main()
