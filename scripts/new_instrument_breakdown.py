#!/usr/bin/env python3
"""Generate a deterministic single-instrument breakdown worksheet.

The worksheet captures the upstream work that must happen before any animation
page is written: evidence, exclusions, real parts, quantitative chains,
state(u) contract, prefix reservation, synchronization and gates.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="为单台真实医学检验仪器生成工作原理拆解工作表（Markdown + JSON）。"
    )
    parser.add_argument("--no", type=int, required=True, help="instruments.json 中的 no，1-79")
    parser.add_argument("--name", required=True, help="仪器中文名，必须与平台白名单键一致")
    parser.add_argument("--model", default="", help="推荐机型，如 AU5800 / VITROS 350")
    parser.add_argument("--category", default="", help="仪器类别，如 生化 / 免疫 / 分子")
    parser.add_argument("--prefix", required=True, help="本机模块 id 前缀，2-4 个小写字母")
    parser.add_argument("--batch", default="", help="批次名，如 core3 / batch2")
    parser.add_argument("--output", required=True, help="输出 Markdown 路径")
    parser.add_argument("--json-out", default="", help="输出 JSON 路径，默认与 Markdown 同名")
    parser.add_argument("--evidence-rows", type=int, default=10)
    parser.add_argument("--parts-rows", type=int, default=16)
    parser.add_argument("--chains", type=int, default=5)
    parser.add_argument("--exclusions", type=int, default=6)
    parser.add_argument("--phases", type=int, default=8)
    parser.add_argument("--force", action="store_true", help="覆盖已有输出文件")
    return parser.parse_args()


def validate(args: argparse.Namespace) -> None:
    if not 1 <= args.no <= 79:
        raise ValueError("--no 必须在 1-79 之间")
    if not re.fullmatch(r"[a-z]{2,4}", args.prefix):
        raise ValueError("--prefix 必须是 2-4 个小写字母")
    for label, value in (
        ("evidence-rows", args.evidence_rows),
        ("parts-rows", args.parts_rows),
        ("chains", args.chains),
        ("exclusions", args.exclusions),
        ("phases", args.phases),
    ):
        if value < 1:
            raise ValueError(f"--{label} 必须 >= 1")


def build_data(args: argparse.Namespace) -> Dict[str, Any]:
    evidences: List[Dict[str, Any]] = []
    for i in range(1, args.evidence_rows + 1):
        evidences.append(
            {
                "id": f"E{i:02d}",
                "category": "三类之一",
                "name": "",
                "url_or_path": "",
                "supports": "",
                "counts_as_structure": False,
                "note": "",
            }
        )

    exclusions: List[Dict[str, str]] = []
    for i in range(1, args.exclusions + 1):
        exclusions.append({"id": f"X{i:02d}", "model_or_mechanism": "", "reason": "", "evidence": ""})

    parts: List[Dict[str, Any]] = []
    for i in range(1, args.parts_rows + 1):
        parts.append(
            {
                "id": f"{args.prefix}Part{i:02d}",
                "name": "",
                "function": "",
                "evidence_ids": "",
                "geometry": "教学示意",
                "param_source": "公开资料值 / 教学标称值 / 教学示意",
                "connection": "",
            }
        )

    chains: List[Dict[str, Any]] = []
    for i in range(1, args.chains + 1):
        chains.append(
            {
                "id": f"Q{i}",
                "input": "",
                "transduction": "",
                "formula": "",
                "output": "",
                "source": "",
                "value_class": "公开资料值 / 教学标称值 / 教学示意",
            }
        )

    return {
        "schema": "instrument-breakdown-worksheet-v1",
        "no": args.no,
        "name": args.name,
        "model": args.model,
        "category": args.category,
        "batch": args.batch,
        "prefix": args.prefix,
        "hard_rules": [
            "不共用：每台按本机真实结构拆解",
            "结构依据只认三类：实物拆机照 / 教材内部结构图 / 可引用公开链接",
            "instrument-profiles.json 只是站内整理稿，禁止作为结构依据",
            "每个动态元素必须来自同一个 state(u)",
        ],
        "evidence": evidences,
        "exclusions": exclusions,
        "parts": parts,
        "quant_chains": chains,
        "state_contract": {
            "phases": [f"P{i}" for i in range(args.phases)],
            "phase_descriptions": ["" for _ in range(args.phases)],
            "variables": ["parts", "signal", "curve", "meters", "chips"],
            "manual_check_u": [0, 0.25, 0.37, 0.75, 1],
            "single_input": True,
            "forbidden": [
                "独立 CSS keyframes 驱动部件",
                "setTimeout 直接推进相位",
                "硬编码读数数组轮流播放",
                "预录帧序列",
            ],
        },
        "prefix_check": {
            "reserved_prefix": args.prefix,
            "checked_against": "",
            "startsWith_conflict": "pending",
            "conflict_detail": "",
        },
        "delivery": {
            "teardown_page": "",
            "offline_copy": "",
            "evidence_ledger": "",
            "structure_ledger": "",
            "gallery_whitelist": "pending",
            "validate_anim_gate": "pending",
            "deploy_record": "",
        },
        "gates": {
            "logic_check": "pending",
            "local_cdp_probe": "pending",
            "online_probe": "pending",
            "md5_and_http": "pending",
            "redline_block": "pending",
        },
    }


def esc(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def bullet(items: List[str]) -> List[str]:
    return [f"- {item}" for item in items]


def build_markdown(data: Dict[str, Any]) -> str:
    lines: List[str] = []
    add = lines.append

    add(f"# no.{data['no']} {data['name']} 工作原理拆解工作表")
    add("")
    add("> 先填完本表，再写页面。空白处必须补证据或明确写“教学示意/教学标称值”；不得凭印象补齐。")
    add("")

    add("## 0. 硬红线")
    add("")
    lines.extend(bullet(data["hard_rules"]))
    add("")

    add("## 1. 身份卡")
    add("")
    add("| 字段 | 内容 |")
    add("|---|---|")
    add(f"| no | {esc(data['no'])} |")
    add(f"| 中文名 | {esc(data['name'])} |")
    add(f"| 推荐机型 | {esc(data['model'])} |")
    add(f"| category | {esc(data['category'])} |")
    add(f"| batch | {esc(data['batch'])} |")
    add(f"| 模块前缀 | `{esc(data['prefix'])}` |")
    add("")

    add("## 2. 三类素材准入表")
    add("")
    add("只填真实证据。类别只能是：实物拆机照 / 教材内部结构图 / 可引用公开链接。")
    add("")
    add("| ID | 类别 | 资料名称 | URL/本地路径 | 支撑部件或数值 | 计入结构依据 | 备注 |")
    add("|---|---|---|---|---|---|---|")
    for item in data["evidence"]:
        add(
            "| {id} | {category} | {name} | {url} | {supports} | {counts} | {note} |".format(
                id=esc(item["id"]),
                category=esc(item["category"]),
                name=esc(item["name"]),
                url=esc(item["url_or_path"]),
                supports=esc(item["supports"]),
                counts="是" if item["counts_as_structure"] else "否",
                note=esc(item["note"]),
            )
        )
    add("")

    add("## 3. 排除清单")
    add("")
    add("主动写清本机不是什么、不能套用什么。排除项必须能在门禁里找到对应关键词。")
    add("")
    add("| ID | 排除机型/机制 | 排除原因 | 证据 |")
    add("|---|---|---|---|")
    for item in data["exclusions"]:
        add(
            f"| {esc(item['id'])} | {esc(item['model_or_mechanism'])} | {esc(item['reason'])} | {esc(item['evidence'])} |"
        )
    add("")

    add("## 4. 真实部件清单")
    add("")
    add("部件数量以本机真实结构为准，不为凑模板补足。每个部件必须指到证据或标教学示意。")
    add("")
    add("| id | 名称 | 功能 | 证据ID | 几何口径 | 参数口径 | 前后连接 |")
    add("|---|---|---|---|---|---|---|")
    for item in data["parts"]:
        add(
            "| {id} | {name} | {function} | {evidence} | {geometry} | {param} | {connection} |".format(
                id=esc(item["id"]),
                name=esc(item["name"]),
                function=esc(item["function"]),
                evidence=esc(item["evidence_ids"]),
                geometry=esc(item["geometry"]),
                param=esc(item["param_source"]),
                connection=esc(item["connection"]),
            )
        )
    add("")

    add("## 5. 定量链")
    add("")
    add("每条链写清输入→换能/分离→公式→输出→来源→数值类别。官方未给参数写教学标称值。")
    add("")
    add("| ID | 输入 | 换能/分离 | 公式 | 输出 | 来源 | 数值类别 |")
    add("|---|---|---|---|---|---|---|")
    for item in data["quant_chains"]:
        add(
            "| {id} | {input} | {transduction} | {formula} | {output} | {source} | {value_class} |".format(
                id=esc(item["id"]),
                input=esc(item["input"]),
                transduction=esc(item["transduction"]),
                formula=esc(item["formula"]),
                output=esc(item["output"]),
                source=esc(item["source"]),
                value_class=esc(item["value_class"]),
            )
        )
    add("")

    add("## 6. state(u) 契约")
    add("")
    add("| 相位 | 说明 |")
    add("|---|---|")
    contract = data["state_contract"]
    for phase, desc in zip(contract["phases"], contract["phase_descriptions"]):
        add(f"| {esc(phase)} | {esc(desc)} |")
    add("")
    add("状态变量：" + " / ".join(contract["variables"]))
    add("")
    add("手算复核点：" + ", ".join(str(x) for x in contract["manual_check_u"]))
    add("")
    add("禁止写法：")
    lines.extend(bullet(contract["forbidden"]))
    add("")

    add("## 7. 模块前缀与冲突检查")
    add("")
    add(f"预留前缀：`{esc(data['prefix'])}`".replace("']", "\""))
    add("")
    add("检查方法：与已上线全台部件 id 做 `startsWith` 精确核对，不能只看字面。")
    add("")
    add("| 已上线仪器 | 已有前缀 | 是否冲突 | 处理 |")
    add("|---|---|---|---|")
    add("|  |  | pending |  |")
    add("")

    add("## 8. 同步与部署")
    add("")
    add("| 项目 | 状态 | 路径/备注 |")
    add("|---|---|---|")
    for key, value in data["delivery"].items():
        add(f"| {esc(key)} | {esc(value)} |  |")
    add("")

    add("## 9. 门禁验收")
    add("")
    add("| 门禁 | 状态 | 证据 |")
    add("|---|---|---|")
    for key, value in data["gates"].items():
        add(f"| {esc(key)} | {esc(value)} |  |")
    add("")
    add("完成判定：证据、部件、公式、状态机、前缀、白名单、台账、总览、门禁、部署全部闭环后，才算拆完一台。")

    return "\n".join(lines) + "\n"


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def main() -> int:
    args = parse_args()
    try:
        validate(args)
        data = build_data(args)
    except (ValueError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    md_path = Path(args.output).expanduser()
    json_path = Path(args.json_out).expanduser() if args.json_out else md_path.with_suffix(".json")

    for path in (md_path, json_path):
        if path.exists() and not args.force:
            print(f"ERROR: 文件已存在，使用 --force 覆盖：{path}", file=sys.stderr)
            return 3

    try:
        ensure_parent(md_path)
        ensure_parent(json_path)
        md_path.write_text(build_markdown(data), encoding="utf-8")
        json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: 写入失败：{exc}", file=sys.stderr)
        return 4

    print(f"created: {md_path}")
    print(f"created: {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
