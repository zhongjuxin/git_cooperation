from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from urllib.parse import unquote

KIND_DIRS = {
    "rule": "rules",
    "requirement": "requirements",
    "decision": "adr",
    "lesson": "lessons",
    "procedure": "howto",
    "map": "maps",
    "experiment": "experiments",
}
KIND_PREFIXES = {
    "rule": "RUL-",
    "requirement": "REQ-",
    "decision": "DEC-",
    "lesson": "LSN-",
    "procedure": "HOW-",
    "map": "MAP-",
    "experiment": "EXP-",
}
LIFECYCLES = {"draft", "active", "verified", "superseded", "archived"}
VERIFICATION_STATES = {"unverified", "passed", "failed", "not-applicable"}
FILENAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
RECENT_RE = re.compile(r"^-\s+(\d{4}-\d{2}-\d{2})\s+·\s+(新增|更新|替代)\s+\[[^\]]+\]\(([^)]+)\)")


class FrontmatterError(ValueError):
    pass


def parse_scalar(value: str):
    value = value.strip()
    if value == "[]":
        return []
    if value.startswith('"'):
        try:
            return json.loads(value)
        except json.JSONDecodeError as exc:
            raise FrontmatterError("无效双引号字符串") from exc
    if value.startswith("'"):
        if not value.endswith("'") or len(value) < 2:
            raise FrontmatterError("无效单引号字符串")
        return value[1:-1].replace("''", "'")
    if value.startswith(("[", "{", "|", ">")):
        raise FrontmatterError("不支持的内联或块值")
    return value


def parse_frontmatter(text: str):
    normalized = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")
    if not lines or lines[0].strip() != "---":
        raise FrontmatterError("文件第一行必须是 frontmatter 开始标记 ---")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise FrontmatterError("frontmatter 缺少结束标记 ---") from exc

    root = {}
    pending_path = None
    current_mapping = None

    def parent_for(path):
        nonlocal root
        if len(path) == 1:
            return root
        parent = root.get(path[0])
        if parent is None:
            parent = {}
            root[path[0]] = parent
        if not isinstance(parent, dict):
            raise FrontmatterError(f"{path[0]} 不能同时作为标量和映射")
        return parent

    for line_number, line in enumerate(lines[1:end], start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line[: len(line) - len(line.lstrip())]:
            raise FrontmatterError(f"第 {line_number} 行使用了 Tab 缩进")
        indent = len(line) - len(line.lstrip(" "))
        stripped = line.strip()

        if stripped.startswith("- "):
            if pending_path is None:
                raise FrontmatterError(f"第 {line_number} 行列表没有所属字段")
            parent = parent_for(pending_path)
            key = pending_path[-1]
            if parent.get(key) is None:
                parent[key] = []
            if not isinstance(parent[key], list):
                raise FrontmatterError(f"第 {line_number} 行的 {key} 不是列表")
            parent[key].append(parse_scalar(stripped[2:]))
            continue

        match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):(?:\s*(.*))?$", stripped)
        if not match:
            raise FrontmatterError(f"第 {line_number} 行不是受支持的字段")
        key, value = match.group(1), match.group(2) or ""

        if indent == 0:
            path = (key,)
            current_mapping = key
        elif indent == 2 and current_mapping:
            path = (current_mapping, key)
        else:
            raise FrontmatterError(f"第 {line_number} 行缩进超出受支持的 frontmatter 子集")

        parent = parent_for(path)
        if value == "":
            parent[key] = None
            pending_path = path
        else:
            parent[key] = parse_scalar(value)
            pending_path = None

    return root, "\n".join(lines[end + 1 :]).lstrip("\n")


def as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def resolve_docs_root(input_path: str | Path):
    start = Path(input_path).resolve()
    if not start.is_dir():
        raise ValueError(f"目录不存在：{start}")
    standard = start / "docs"
    if standard.is_dir() and any((standard / directory).is_dir() for directory in (*KIND_DIRS.values(), "status")):
        return standard
    if any((start / directory).is_dir() for directory in (*KIND_DIRS.values(), "status")):
        return start
    raise ValueError(f"未找到项目知识目录：{start}；请传入仓库根目录或实际知识目录")


def resolve_repo_root(start: Path, docs_root: Path):
    for candidate in (start, *start.parents):
        if (candidate / ".git").exists():
            return candidate
    return docs_root.parent if docs_root.name == "docs" else docs_root.parent


@dataclass
class KnowledgeDocument:
    path: Path
    relative_path: str
    data: dict
    body: str
    title: str

    @property
    def doc_id(self):
        return self.data.get("id")

    @property
    def kind(self):
        return self.data.get("kind")

    @property
    def lifecycle(self):
        return self.data.get("lifecycle")

    @property
    def verification(self):
        value = self.data.get("verification")
        return value if isinstance(value, dict) else {}

    def board_data(self, include_body=True):
        return {
            "id": self.doc_id or "",
            "kind": self.kind or "",
            "scope": self.data.get("scope") or "",
            "lifecycle": self.lifecycle or "",
            "verificationState": self.verification.get("state") or "",
            "evidence": as_list(self.verification.get("evidence")) if include_body else [],
            "sourceFiles": as_list(self.data.get("source_files")),
            "related": as_list(self.data.get("related")),
            "supersedes": as_list(self.data.get("supersedes")),
            "title": self.title,
            "path": self.relative_path,
            "body": self.body if include_body else "",
        }


@dataclass
class ValidationReport:
    docs_root: Path
    document_count: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def load_documents(docs_root: Path):
    documents = []
    errors = []
    candidates = []
    for kind, directory in KIND_DIRS.items():
        folder = docs_root / directory
        if folder.is_dir():
            candidates.extend(path for path in folder.glob("*.md") if path.name != "README.md")
    current = docs_root / "status" / "current.md"
    if current.is_file():
        candidates.append(current)

    for path in sorted(set(candidates)):
        relative_path = path.relative_to(docs_root).as_posix()
        try:
            data, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, FrontmatterError) as exc:
            errors.append(f"{relative_path}: {exc}")
            continue
        title_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else path.stem
        documents.append(KnowledgeDocument(path, relative_path, data, body, title))
    return documents, errors


def check_markdown_links(body: str, source: Path, relative_path: str):
    errors = []
    for match in LINK_RE.finditer(body):
        href = match.group(1).strip().strip("<>")
        if not href or href.startswith("#") or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", href):
            continue
        target = href.split("#", 1)[0]
        if not target:
            continue
        resolved = (source.parent / unquote(target)).resolve()
        if not resolved.exists():
            errors.append(f"{relative_path}: Markdown 链接不存在：{href}")
    return errors


def validate_memory(input_path: str | Path):
    start = Path(input_path).resolve()
    docs_root = resolve_docs_root(start)
    repo_root = resolve_repo_root(start, docs_root)
    documents, parse_errors = load_documents(docs_root)
    report = ValidationReport(docs_root, len(documents), parse_errors, [])
    by_id = {}

    for doc in documents:
        path = doc.relative_path
        data = doc.data
        for key in ("id", "kind", "scope", "lifecycle", "verification"):
            if key not in data or data[key] is None:
                report.errors.append(f"{path}: 缺少必填字段 {key}")
        for key in ("id", "kind", "scope", "lifecycle"):
            if key in data and (not isinstance(data[key], str) or not data[key].strip()):
                report.errors.append(f"{path}: {key} 必须是非空字符串")
        for key in ("source_files", "related", "supersedes"):
            for item in as_list(data.get(key)):
                if not isinstance(item, str) or not item.strip():
                    report.errors.append(f"{path}: {key} 的每一项必须是非空字符串")

        doc_id = doc.doc_id if isinstance(doc.doc_id, str) else None
        kind = doc.kind if isinstance(doc.kind, str) else None
        lifecycle = doc.lifecycle if isinstance(doc.lifecycle, str) else None
        expected_directory = KIND_DIRS.get(kind)
        if kind == "status":
            if path != "status/current.md":
                report.errors.append(f"{path}: status 只能位于 status/current.md")
            if doc_id != "STS-current":
                report.errors.append(f"{path}: status 的 id 必须是 STS-current")
        elif kind in KIND_PREFIXES:
            filename_prefix = KIND_PREFIXES[kind].lower()
            expected_id = KIND_PREFIXES[kind] + doc.path.stem.removeprefix(filename_prefix)
            if doc_id != expected_id:
                report.errors.append(f"{path}: id 应为 {expected_id}")
            if path != f"{expected_directory}/{doc.path.name}":
                report.errors.append(f"{path}: kind 与目录不一致")
        elif kind is not None:
            report.errors.append(f"{path}: 非法 kind：{kind}")

        if not FILENAME_RE.fullmatch(doc.path.name):
            report.errors.append(f"{path}: 文件名只能包含小写字母、数字、连字符")
        if lifecycle not in LIFECYCLES:
            report.errors.append(f"{path}: 非法 lifecycle：{lifecycle}")

        verification = doc.verification
        state = verification.get("state")
        evidence = verification.get("evidence")
        if not isinstance(state, str) or state not in VERIFICATION_STATES:
            report.errors.append(f"{path}: 非法 verification.state：{state}")
        if not isinstance(evidence, list):
            report.errors.append(f"{path}: verification.evidence 必须是列表")
        elif any(not isinstance(item, str) or not item.strip() for item in evidence):
            report.errors.append(f"{path}: verification.evidence 的每一项必须是非空字符串")
        if state == "passed" and not as_list(evidence):
            report.errors.append(f"{path}: verification.state 为 passed 时 evidence 不能为空")
        if state == "failed" and lifecycle != "draft":
            report.errors.append(f"{path}: verification.state 为 failed 时 lifecycle 必须为 draft")
        if kind == "status" and (lifecycle != "active" or state != "not-applicable"):
            report.errors.append(f"{path}: status 必须为 active + not-applicable")

        if doc_id:
            if doc_id in by_id:
                report.errors.append(f"{path}: id 与 {by_id[doc_id].relative_path} 重复：{doc_id}")
            else:
                by_id[doc_id] = doc

        if lifecycle not in {"superseded", "archived"}:
            for source in as_list(data.get("source_files")):
                if not isinstance(source, str) or not source.strip():
                    continue
                source_path = Path(source)
                if source_path.is_absolute():
                    report.errors.append(f"{path}: source_files 必须使用仓库相对路径：{source}")
                    continue
                resolved = (repo_root / source_path).resolve()
                try:
                    resolved.relative_to(repo_root.resolve())
                except ValueError:
                    report.errors.append(f"{path}: source_files 必须位于仓库内：{source}")
                else:
                    if not resolved.exists():
                        report.errors.append(f"{path}: source_files 不存在：{source}")
        report.errors.extend(check_markdown_links(doc.body, doc.path, path))

    for doc in documents:
        doc_id = doc.doc_id if isinstance(doc.doc_id, str) else None
        for related_id in as_list(doc.data.get("related")):
            if not isinstance(related_id, str) or not related_id.strip():
                continue
            target = by_id.get(related_id)
            if not target:
                report.errors.append(f"{doc.relative_path}: related 指向不存在的 id：{related_id}")
            elif doc_id and doc_id not in as_list(target.data.get("related")):
                report.warnings.append(f"{doc.relative_path}: related 在 {target.relative_path} 中缺少反向关联：{doc_id}")
        for old_id in as_list(doc.data.get("supersedes")):
            if not isinstance(old_id, str) or not old_id.strip():
                continue
            if old_id not in by_id:
                report.errors.append(f"{doc.relative_path}: supersedes 指向不存在的 id：{old_id}")

    recent = docs_root / "reports" / "memory-updates.md"
    if recent.is_file():
        text = recent.read_text(encoding="utf-8")
        dates = []
        entry_count = 0
        seen_targets = set()
        for line_number, line in enumerate(text.splitlines(), start=1):
            if not line.startswith("- "):
                continue
            entry_count += 1
            match = RECENT_RE.match(line)
            if not match:
                report.errors.append(f"reports/memory-updates.md: 第 {line_number} 行不是有效的近期记录")
                continue
            try:
                date.fromisoformat(match.group(1))
            except ValueError:
                report.errors.append(f"reports/memory-updates.md: 第 {line_number} 行日期无效")
            dates.append(match.group(1))
            target = match.group(3).split("#", 1)[0]
            if target in seen_targets:
                report.warnings.append(f"reports/memory-updates.md: 同一文件存在多条近期记录：{target}")
            seen_targets.add(target)
        if entry_count > 100:
            report.errors.append("reports/memory-updates.md: 近期记录超过一百条")
        if dates != sorted(dates, reverse=True):
            report.errors.append("reports/memory-updates.md: 近期记录必须按日期倒序排列")
        report.errors.extend(check_markdown_links(text, recent, "reports/memory-updates.md"))

    audit = docs_root / "status" / "audit.md"
    if audit.is_file():
        try:
            data, _ = parse_frontmatter(audit.read_text(encoding="utf-8"))
            for key in ("last_completed_at", "last_completed_commit", "documents_at_last_audit", "next_due_at", "last_report"):
                if key not in data or data[key] in (None, ""):
                    report.errors.append(f"status/audit.md: 缺少字段 {key}")
            for key in ("last_completed_at", "next_due_at"):
                if data.get(key):
                    try:
                        date.fromisoformat(str(data[key]))
                    except ValueError:
                        report.errors.append(f"status/audit.md: {key} 必须是 YYYY-MM-DD")
            if data.get("last_report") and not (repo_root / str(data["last_report"])).exists():
                report.errors.append(f"status/audit.md: last_report 不存在：{data['last_report']}")
        except (OSError, UnicodeError, FrontmatterError) as exc:
            report.errors.append(f"status/audit.md: {exc}")

    return report


def collect_board_data(input_path: str | Path, include_body=True, title="项目记忆看板"):
    start = Path(input_path).resolve()
    docs_root = resolve_docs_root(start)
    documents, errors = load_documents(docs_root)
    recent_path = docs_root / "reports" / "memory-updates.md"
    audit_path = docs_root / "status" / "audit.md"
    recent = recent_path.read_text(encoding="utf-8") if recent_path.is_file() and include_body else ""
    audit = {}
    if audit_path.is_file():
        try:
            audit, _ = parse_frontmatter(audit_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, FrontmatterError) as exc:
            errors.append(f"status/audit.md: {exc}")
    return {
        "title": title,
        "metadataOnly": not include_body,
        "documents": [doc.board_data(include_body) for doc in documents],
        "recent": recent,
        "audit": audit,
        "errors": errors,
    }
