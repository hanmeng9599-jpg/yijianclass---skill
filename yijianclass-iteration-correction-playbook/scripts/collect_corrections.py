#!/usr/bin/env python3
"""Collect candidate correction/pitfall lines from Markdown memory logs.

The script performs deterministic keyword extraction only. It does not decide
which entries are final; context must be read before writing problem cards.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

KEYWORDS = [
    "纠正", "订正", "修正", "误判", "误写", "错误", "作废", "推翻", "返工",
    "踩坑", "口径", "最终", "定稿", "拍板", "分层", "不能", "禁止", "不得",
    "待拍板", "根因", "失败", "404", "401", "402", "超时", "冲突", "不一致",
    "ENOSPC", "SIGTERM", "scp", "MD5", "重启", "备份", "白名单", "探针", "轮询",
    "成绩", "积分", "SOLO", "签到", "推送", "深链", "通知", "练习舱",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="扫描 Markdown 日志，提取反复纠正问题候选行。")
    parser.add_argument("--root", required=True, help="扫描根目录")
    parser.add_argument("--pattern", default=".workbuddy/memory/*.md", help="相对 root 的 glob 模式")
    parser.add_argument("--output", required=True, help="输出 Markdown 路径")
    parser.add_argument("--json-out", default="", help="输出 JSON 路径，默认与 Markdown 同名")
    parser.add_argument("--force", action="store_true", help="覆盖已有输出文件")
    return parser.parse_args()


def collect(root: Path, pattern: str) -> List[Dict[str, object]]:
    hits: List[Dict[str, object]] = []
    for path in sorted(root.glob(pattern)):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), start=1):
            clean = line.strip()
            if not clean:
                continue
            matched = [kw for kw in KEYWORDS if kw in clean]
            if matched:
                hits.append(
                    {
                        "file": str(path),
                        "line": lineno,
                        "keywords": matched,
                        "text": clean,
                    }
                )
    return hits


def build_markdown(hits: List[Dict[str, object]], root: Path, pattern: str) -> str:
    lines = [
        "# 反复纠正问题候选清单",
        "",
        f"- 扫描根目录：`{root}`",
        f"- 文件模式：`{pattern}`",
        f"- 命中行数：{len(hits)}",
        "",
        "> 本文件只是候选提取结果。最终口径必须结合上下文、用户拍板与最新 MEMORY.md 判定。",
        "",
    ]
    current = None
    for hit in hits:
        file_name = str(hit["file"])
        if file_name != current:
            current = file_name
            lines.extend(["", f"## {file_name}", ""])
        lines.append(
            f"- L{hit['line']} [{', '.join(str(k) for k in hit['keywords'])}] {hit['text']}"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    args = parse_args()
    root = Path(args.root).expanduser()
    out_md = Path(args.output).expanduser()
    out_json = Path(args.json_out).expanduser() if args.json_out else out_md.with_suffix(".json")

    if not root.is_dir():
        print(f"ERROR: 扫描根目录不存在：{root}", file=sys.stderr)
        return 2

    for path in (out_md, out_json):
        if path.exists() and not args.force:
            print(f"ERROR: 文件已存在，使用 --force 覆盖：{path}", file=sys.stderr)
            return 3

    hits = collect(root, args.pattern)
    try:
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(build_markdown(hits, root, args.pattern), encoding="utf-8")
        out_json.write_text(json.dumps(hits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: 写入失败：{exc}", file=sys.stderr)
        return 4

    print(f"hits: {len(hits)}")
    print(f"created: {out_md}")
    print(f"created: {out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
