#!/usr/bin/env python3
"""Helpers for slimming CLAUDE.md / AGENTS.md. Standard library only, no network.

  diet.py measure [ROOT]                 what loads at session start, and its size
  diet.py check [ROOT]                   dead commands, dead paths, links into CLAUDE.md sections
  diet.py backup FILE [FILE ...]         copy originals to .md-diet/<time>/
  diet.py verify BACKUP_DIR DEST [...]   every original line is kept, moved, or in dropped.md
"""
import argparse
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", ".next", "target",
             "vendor", "__pycache__", ".md-diet", "worktrees"}
MEMORY_NAMES = ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md")
MAX_IMPORT_HOPS = 4


# 파일을 읽는다. 깨진 글자가 있어도 멈추지 않는다
def read(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


# 토큰 수를 어림한다. 한글은 영문보다 글자당 토큰이 많아 따로 센다
# 계수는 Claude Code /context 가 보고한 값에 맞췄다(영문 6.2KB=2.2k, 한글 섞인 22.6KB=10.9k)
def tokens(text):
    """Rough estimate: 2.8 ASCII characters per token, 1.66 tokens per other character."""
    ascii_chars = sum(1 for c in text if ord(c) < 128)
    return round(ascii_chars / 2.8 + (len(text) - ascii_chars) * 1.66)


# 의존성·빌드·백업 폴더를 건너뛰며 문서 파일을 찾는다
def walk(root, suffix=".md"):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if name.endswith(suffix):
                yield Path(folder) / name


# 코드 안의 @ 표기는 import가 아니므로 미리 지운다
def without_code(text):
    text = re.sub(r"^(```|~~~).*?^\1", "", text, flags=re.S | re.M)
    return re.sub(r"`[^`\n]*`", "", text)


# @경로 import를 따라간다. import한 파일도 세션 시작 때 전부 로드되기 때문이다
def imports(path, hops=0, seen=None):
    seen = seen if seen is not None else {path.resolve()}
    if hops >= MAX_IMPORT_HOPS:
        return
    for raw in re.findall(r"(?<!\S)@([^\s,;)]+)", without_code(read(path))):
        target = Path(os.path.expanduser(raw.rstrip(".")))
        target = target if target.is_absolute() else path.parent / target
        if target.is_file() and target.resolve() not in seen:
            seen.add(target.resolve())
            yield target
            yield from imports(target, hops + 1, seen)


# paths가 있는 규칙인지 본다. 있으면 해당 파일을 읽을 때만 로드된다
def has_paths(path):
    front = re.match(r"---\n(.*?)\n---", read(path), re.S)
    return bool(front and re.search(r"^paths\s*:", front.group(1), re.M))


# 매 세션 로드되는 파일과 필요할 때만 로드되는 파일을 나눠 크기를 보여 준다
def measure(root):
    always, on_demand, seen = [], [], set()

    def add(path, kind):
        if path.resolve() in seen:
            return
        seen.add(path.resolve())
        always.append((path, kind))
        for sub in imports(path):
            if sub.resolve() not in seen:
                seen.add(sub.resolve())
                always.append((sub, "imported"))

    home = Path.home() / ".claude"
    if (home / "CLAUDE.md").is_file():
        add(home / "CLAUDE.md", "user")
    found_claude_md = False
    for folder in [*reversed(root.parents), root]:
        for name in MEMORY_NAMES:
            if (folder / name).is_file():
                found_claude_md = True
                add(folder / name, "project" if folder == root else "parent folder")
    # 이 폴더와 상위 폴더 어디에도 CLAUDE.md 가 없으면 Claude Code 는 AGENTS.md 를 대신 읽는다(2.1.358 에서 확인)
    agents_loaded = not found_claude_md and (root / "AGENTS.md").is_file()
    if agents_loaded:
        add(root / "AGENTS.md", "AGENTS.md fallback")
    for rules in (home / "rules", root / ".claude" / "rules"):
        if rules.is_dir():
            for path in walk(rules):
                if has_paths(path):
                    on_demand.append((path, "rule with paths"))
                    # paths 규칙 안의 @import는 조건과 무관하게 세션 시작 때 로드된다(실측)
                    for sub in imports(path):
                        if sub.resolve() not in seen:
                            seen.add(sub.resolve())
                            always.append((sub, "import in a rule"))
                else:
                    add(path, "rule without paths")
    for path in walk(root):
        if path.name == "CLAUDE.md" and path.resolve() not in seen:
            on_demand.append((path, "nested"))

    for title, rows in (("LOADED EVERY SESSION", always), ("LOADED ON DEMAND", on_demand)):
        print(title)
        total = project = 0
        for path, kind in rows:
            text = read(path)
            total += tokens(text)
            project += tokens(text) if root in path.resolve().parents else 0
            print(f"  {len(text.splitlines()):>5} lines {len(text.encode()):>7} bytes"
                  f" ~{tokens(text):>6} tokens  {kind:<18} {path}")
        print(f"  project ~{project} tokens, with user and parent files ~{total} (estimate)\n")
    if (root / "AGENTS.md").is_file() and not agents_loaded:
        text = read(root / "AGENTS.md")
        print(f"AGENTS.md: {len(text.splitlines())} lines, {len(text.encode())} bytes"
              " (read by Codex and other agents; not counted above)")
    return 0


# 없는 명령, 없는 경로, 다른 문서가 거는 절 참조를 후보로 뽑는다
def check(root):
    found = 0
    scripts = None
    if (root / "package.json").is_file():
        try:
            scripts = json.loads(read(root / "package.json")).get("scripts", {})
        except ValueError:
            print("package.json could not be parsed; skipped the script check")
    sources = [root / n for n in (*MEMORY_NAMES, "AGENTS.md") if (root / n).is_file()]
    for source in sources:
        for number, line in enumerate(read(source).splitlines(), 1):
            if scripts is not None:
                for name in re.findall(r"\b(?:npm|pnpm|yarn|bun) run ([\w:.-]+)", line):
                    name = name.rstrip(".:")
                    if name not in scripts:
                        found += 1
                        print(f"DEAD COMMAND  {source.name}:{number}  '{name}' is not in package.json scripts")
            names = re.findall(r"(?<![\w@:/.~*-])((?:[\w.-]+/)+[\w.-]*)", line)
            # 공백이 든 폴더 이름은 백틱으로 감싼 경로에서만 알아볼 수 있다
            names += [n for n in re.findall(r"`([^`\n]*\s[^`\n]*/[^`\n]*)`", line)]
            for name in dict.fromkeys(names):
                name = name.rstrip(".")
                first = name.split("/")[0]
                if (root / first).is_dir() and not (root / name).exists():
                    found += 1
                    print(f"DEAD PATH     {source.name}:{number}  {name}")
    pattern = re.compile(r"(CLAUDE|AGENTS)\.md.{0,40}(section|§|절|#|\d)", re.I)
    for path in walk(root):
        if path in sources:
            continue
        for number, line in enumerate(read(path).splitlines(), 1):
            if pattern.search(line):
                found += 1
                print(f"INBOUND LINK  {path.relative_to(root)}:{number}  {line.strip()[:120]}")
    print(f"{found} finding(s). Candidates only: confirm each one before acting on it.")
    return 0


# 원본을 보관하고, 삭제한 줄을 적을 dropped.md를 만든다
def backup(files):
    root = Path.cwd().resolve()
    paths = [Path(f).resolve() for f in files]
    for path in paths:
        if not path.is_file():
            sys.exit(f"not a file: {path}")
        if root not in path.parents:
            sys.exit(f"{path} is outside {root}; run this from the folder that holds it")
    base = root / ".md-diet"
    dest = base / time.strftime("%Y%m%d-%H%M%S")
    dest.mkdir(parents=True)
    (base / ".gitignore").write_text("*\n", encoding="utf-8")
    for path in paths:
        # 확장자를 .orig로 바꿔, 백업본이 살아 있는 지침으로 로드되지 않게 한다
        target = dest / (str(path.relative_to(root)) + ".orig")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    (dest / "dropped.md").write_text(
        "# Dropped or rewritten lines\n\n"
        "Copy each original line exactly as it was, under a heading that gives the reason.\n",
        encoding="utf-8")
    print(dest)
    return 0


# 글머리표·번호·공백 차이를 없애 같은 문장끼리 비교되게 한다
def normal(line):
    line = re.sub(r"^\s*(?:[-*+]|\d+[.)]|#+|>)\s+", "", line)
    return re.sub(r"\s+", " ", line).strip()


# 원본의 모든 줄이 남았거나, 옮겨졌거나, 삭제 기록에 있는지 대조한다
def verify(folder, dests):
    folder = Path(folder)
    originals = sorted(folder.rglob("*.orig"))
    if not originals:
        sys.exit(f"no .orig files in {folder}")
    kept = set()
    for dest in dests:
        dest = Path(dest)
        if not dest.exists():
            sys.exit(f"no such file or folder: {dest}")
        for path in (walk(dest) if dest.is_dir() else [dest]):
            kept.update(normal(x) for x in read(path).splitlines())
    dropped = {normal(x) for x in read(folder / "dropped.md").splitlines()}
    counts = {"kept or moved": 0, "in dropped.md": 0}
    missing = []
    for path in originals:
        in_code = False
        for number, line in enumerate(read(path).splitlines(), 1):
            # 코드 블록 안의 # 은 제목이 아니라 주석이므로 대조 대상에 넣는다
            if re.match(r"\s*(```|~~~)", line):
                in_code = not in_code
                continue
            text = normal(line)
            if not re.search(r"\w", text) or (not in_code and re.match(r"\s*#", line)):
                continue
            if text in kept:
                counts["kept or moved"] += 1
            elif text in dropped:
                counts["in dropped.md"] += 1
            else:
                missing.append(f"  {path.relative_to(folder)}:{number}  {text[:160]}")
    for name, count in counts.items():
        print(f"{count:>5} lines {name}")
    print(f"{len(missing):>5} lines unaccounted for")
    print("\n".join(missing))
    return 1 if missing else 0


# 지정한 파일들의 줄 수·바이트·토큰 어림값을 보여 준다. 폴더 구조와 무관하게 쓸 수 있다
def count(files):
    total = 0
    for name in files:
        path = Path(name)
        if not path.is_file():
            sys.exit(f"no such file: {name}")
        text = read(path)
        total += tokens(text)
        print(f"  {len(text.splitlines()):>5} lines {len(text.encode()):>7} bytes ~{tokens(text):>6} tokens  {name}")
    print(f"  total ~{total} tokens (estimate)")
    return 0


# 명령줄 인자를 받아 해당 기능을 실행한다
def main():
    # 한글 Windows(cp949) 콘솔은 이모지를 출력하지 못해 멈춘다. 못 쓰는 글자는 ? 로 바꿔 계속 간다
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("measure", "check"):
        sub.add_parser(name).add_argument("root", nargs="?", default=".")
    for name in ("backup", "count"):
        sub.add_parser(name).add_argument("files", nargs="+")
    v = sub.add_parser("verify")
    v.add_argument("folder")
    v.add_argument("dests", nargs="+")
    args = parser.parse_args()
    if args.command in ("measure", "check"):
        root = Path(args.root).resolve()
        if not root.is_dir():
            sys.exit(f"not a folder: {root}")
        return (measure if args.command == "measure" else check)(root)
    if args.command == "count":
        return count(args.files)
    return backup(args.files) if args.command == "backup" else verify(args.folder, args.dests)


if __name__ == "__main__":
    sys.exit(main())
