#!/usr/bin/env python3

import argparse
from pathlib import Path

from memory_core import validate_memory


def main():
    parser = argparse.ArgumentParser(description="校验 project-memory 知识文件的结构、引用与近期索引")
    parser.add_argument("root", nargs="?", default=".", help="仓库根目录或实际知识目录，默认当前目录")
    args = parser.parse_args()

    try:
        report = validate_memory(Path(args.root))
    except (OSError, ValueError) as exc:
        print(f"校验无法启动：{exc}")
        return 2

    print(f"知识目录：{report.docs_root}")
    print(f"已检查知识文件：{report.document_count} 份")
    for warning in report.warnings:
        print(f"警告：{warning}")
    for error in report.errors:
        print(f"错误：{error}")
    print(f"结果：{len(report.errors)} 个错误，{len(report.warnings)} 个警告")
    return 1 if report.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
