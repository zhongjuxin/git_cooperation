#!/usr/bin/env python3

import argparse
import json
from pathlib import Path

from memory_core import collect_board_data

ASSET_PATH = Path(__file__).resolve().parent.parent / "assets" / "project-memory-board.html"
DATA_SLOT = "window.__PROJECT_MEMORY_DATA__ = null;"
GENERATOR_MARKER = 'name="generator" content="project-memory-board"'


def write_output(output: Path, content: str, force: bool):
    if output.exists() and not force:
        existing = output.read_text(encoding="utf-8")
        if GENERATOR_MARKER not in existing:
            raise ValueError(f"目标文件已存在且不是本看板生成文件：{output}；请另选路径或明确使用 --force")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="生成 project-memory 纯 HTML 看板")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="复制本地实时看板，不嵌入知识数据")
    init_parser.add_argument("output", nargs="?", default="memory-board.html")
    init_parser.add_argument("--force", action="store_true")

    bundle_parser = subparsers.add_parser("bundle", help="嵌入知识数据，生成可离线分发的单文件")
    bundle_parser.add_argument("root", nargs="?", default=".", help="仓库根目录或实际知识目录")
    bundle_parser.add_argument("output", nargs="?", default="memory-board.html")
    bundle_parser.add_argument("--title", default="项目记忆看板")
    bundle_parser.add_argument("--metadata-only", action="store_true", help="去除正文、证据和最近修改摘要")
    bundle_parser.add_argument("--force", action="store_true")

    args = parser.parse_args()
    try:
        template = ASSET_PATH.read_text(encoding="utf-8")
        if args.command == "init":
            output = Path(args.output).resolve()
            write_output(output, template, args.force)
            print(f"已生成本地看板：{output}")
            print("使用 Chrome 或 Edge 打开后，连接仓库根目录、docs 或实际知识目录。")
            return 0

        data = collect_board_data(args.root, not args.metadata_only, args.title)
        payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
        content = template.replace(DATA_SLOT, f"window.__PROJECT_MEMORY_DATA__ = {payload};")
        if content == template:
            raise ValueError("看板模板缺少内联数据插槽")
        output = Path(args.output).resolve()
        write_output(output, content, args.force)
        print(f"已生成离线看板：{output}")
        print(f"已嵌入 {len(data['documents'])} 份知识文件；metadata-only={args.metadata_only}")
        for error in data["errors"]:
            print(f"警告：{error}")
        if args.metadata_only:
            print("元数据模式仍保留标题、路径、scope 和关联信息，发布前需要审查敏感性。")
        return 0
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"生成失败：{exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
