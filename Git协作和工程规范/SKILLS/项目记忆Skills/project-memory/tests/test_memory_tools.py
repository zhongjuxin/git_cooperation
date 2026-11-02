import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from build_board import ASSET_PATH, GENERATOR_MARKER
from memory_core import collect_board_data, parse_frontmatter, validate_memory


class MemoryToolsTest(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.docs = self.root / "docs"

    def tearDown(self):
        self.temporary_directory.cleanup()

    def write_lesson(self, name="sample", body=None, related=None, doc_id=None, state="unverified"):
        folder = self.docs / "lessons"
        folder.mkdir(parents=True, exist_ok=True)
        related = related or []
        related_text = ""
        if related:
            related_text = "related:\n" + "".join(f"  - {item}\n" for item in related)
        content = (
            "---\n"
            f"id: {doc_id or 'LSN-' + name}\n"
            "kind: lesson\n"
            "scope: 测试范围\n"
            "lifecycle: active\n"
            "verification:\n"
            f"  state: {state}\n"
            "  evidence: []\n"
            f"{related_text}"
            "---\n"
            f"# {name}\n\n"
            f"{body or '症状与处理方法。'}\n"
        )
        path = folder / f"{name}.md"
        path.write_text(content, encoding="utf-8")
        return path

    def run_builder(self, *arguments):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "build_board.py"), *map(str, arguments)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def run_verifier(self):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "verify_memory.py"), str(self.root)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def test_valid_minimal_knowledge(self):
        self.write_lesson()
        report = validate_memory(self.root)
        self.assertEqual([], report.errors)
        self.assertEqual([], report.warnings)
        self.assertEqual(1, report.document_count)

    def test_direct_custom_knowledge_directory(self):
        self.docs = self.root / "project-memory"
        self.write_lesson()
        report = validate_memory(self.docs)
        self.assertEqual(self.docs, report.docs_root)
        self.assertEqual([], report.errors)

    def test_conventional_filename_prefix_is_not_duplicated_in_id(self):
        self.write_lesson("lsn-sample", doc_id="LSN-sample")
        report = validate_memory(self.root)
        self.assertEqual([], report.errors)

    def test_nested_and_list_frontmatter(self):
        text = (
            "---\n"
            "id: LSN-sample\n"
            "kind: lesson\n"
            'scope: "Windows: Release"\n'
            "lifecycle: active\n"
            "source_files:\n"
            "  - src/main.py\n"
            "verification:\n"
            "  state: passed\n"
            "  evidence:\n"
            '    - "py -3: 1 test passed"\n'
            "---\n"
            "# 标题\n"
        )
        data, body = parse_frontmatter(text)
        self.assertEqual("Windows: Release", data["scope"])
        self.assertEqual(["src/main.py"], data["source_files"])
        self.assertEqual("passed", data["verification"]["state"])
        self.assertEqual(["py -3: 1 test passed"], data["verification"]["evidence"])
        self.assertEqual("# 标题\n", body)

    def test_invalid_verification_state(self):
        self.write_lesson(state="verified")
        report = validate_memory(self.root)
        self.assertTrue(any("非法 verification.state" in error for error in report.errors))

    def test_empty_scope_is_rejected(self):
        path = self.write_lesson()
        path.write_text(path.read_text(encoding="utf-8").replace("scope: 测试范围", 'scope: ""'), encoding="utf-8")
        report = validate_memory(self.root)
        self.assertTrue(any("scope 必须是非空字符串" in error for error in report.errors))

    def test_malformed_nested_fields_return_cli_errors_without_traceback(self):
        path = self.write_lesson()
        original = path.read_text(encoding="utf-8")
        cases = [
            ("kind: lesson", "kind:\n  nested: value"),
            ("lifecycle: active", "lifecycle: active\nrelated:\n  nested: value"),
        ]
        for old, new in cases:
            with self.subTest(old=old):
                path.write_text(original.replace(old, new), encoding="utf-8")
                result = self.run_verifier()
                self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                self.assertNotIn("Traceback", result.stdout + result.stderr)
                self.assertIn("lessons/sample.md", result.stdout)

    def test_source_files_must_remain_inside_repository(self):
        path = self.write_lesson()
        original = path.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as sibling:
            outside = Path(sibling) / "outside.txt"
            outside.write_text("outside", encoding="utf-8")
            relative_outside = f"../{Path(sibling).name}/outside.txt"
            for source in (relative_outside, str(outside.resolve())):
                with self.subTest(source=source):
                    content = original.replace("lifecycle: active", f"lifecycle: active\nsource_files:\n  - {source}")
                    path.write_text(content, encoding="utf-8")
                    report = validate_memory(self.root)
                    self.assertTrue(any("source_files 必须" in error for error in report.errors))

    def test_malformed_recent_entries_are_rejected(self):
        self.write_lesson()
        recent = self.docs / "reports" / "memory-updates.md"
        recent.parent.mkdir(parents=True)
        recent.write_text(
            "# 最近记忆修改\n\n"
            "- 这不是有效记录\n"
            "- 2026-02-30 · 更新 [示例](../lessons/sample.md)：无效日期\n",
            encoding="utf-8",
        )
        report = validate_memory(self.root)
        self.assertTrue(any("不是有效的近期记录" in error for error in report.errors))
        self.assertTrue(any("日期无效" in error for error in report.errors))

    def test_one_way_related_is_warning(self):
        self.write_lesson("one", related=["LSN-two"])
        self.write_lesson("two")
        report = validate_memory(self.root)
        self.assertEqual([], report.errors)
        self.assertEqual(1, len(report.warnings))
        self.assertIn("缺少反向关联", report.warnings[0])

    def test_duplicate_ids_and_broken_links(self):
        self.write_lesson("one", body="[缺失](missing.md)")
        self.write_lesson("two", doc_id="LSN-one")
        report = validate_memory(self.root)
        self.assertTrue(any("id 与" in error and "重复" in error for error in report.errors))
        self.assertTrue(any("Markdown 链接不存在" in error for error in report.errors))

    def test_bundle_escapes_script_terminator(self):
        marker = "</script><script>window.injected=true</script>"
        self.write_lesson(body=f"正文标记 {marker}")
        output = self.root / "board.html"
        result = self.run_builder("bundle", self.root, output)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        content = output.read_text(encoding="utf-8")
        self.assertNotIn(marker, content)
        self.assertIn("\\u003c/script>", content)
        self.assertIn(GENERATOR_MARKER, content)

    def test_metadata_only_removes_sensitive_bodies(self):
        path = self.write_lesson(body="机密正文唯一标记")
        path.write_text(
            path.read_text(encoding="utf-8").replace("  evidence: []", "  evidence:\n    - 机密证据唯一标记"),
            encoding="utf-8",
        )
        recent = self.docs / "reports" / "memory-updates.md"
        recent.parent.mkdir(parents=True)
        recent.write_text("机密近期摘要唯一标记\n", encoding="utf-8")
        output = self.root / "metadata.html"
        result = self.run_builder("bundle", self.root, output, "--metadata-only")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        content = output.read_text(encoding="utf-8")
        self.assertNotIn("机密正文唯一标记", content)
        self.assertNotIn("机密证据唯一标记", content)
        self.assertNotIn("机密近期摘要唯一标记", content)
        self.assertIn('"metadataOnly": true', content)

    def test_metadata_only_parse_errors_do_not_embed_raw_values(self):
        path = self.write_lesson()
        path.write_text(
            path.read_text(encoding="utf-8").replace("  evidence: []", '  evidence: "机密畸形证据唯一标记'),
            encoding="utf-8",
        )
        output = self.root / "metadata.html"
        result = self.run_builder("bundle", self.root, output, "--metadata-only")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        content = output.read_text(encoding="utf-8")
        self.assertNotIn("机密畸形证据唯一标记", content)
        self.assertIn("无效双引号字符串", content)

    def test_init_and_overwrite_protection(self):
        output = self.root / "board.html"
        result = self.run_builder("init", output)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(ASSET_PATH.read_text(encoding="utf-8"), output.read_text(encoding="utf-8"))

        result = self.run_builder("init", output)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

        output.write_text("使用者自己的文件", encoding="utf-8")
        result = self.run_builder("init", output)
        self.assertEqual(2, result.returncode)
        self.assertEqual("使用者自己的文件", output.read_text(encoding="utf-8"))

    def test_collect_board_data_excludes_handoffs(self):
        self.write_lesson()
        handoffs = self.docs / "handoffs"
        handoffs.mkdir(parents=True)
        (handoffs / "private.md").write_text("交接正文唯一标记", encoding="utf-8")
        data = collect_board_data(self.root)
        self.assertNotIn("交接正文唯一标记", json.dumps(data, ensure_ascii=False))
        self.assertEqual(1, len(data["documents"]))


if __name__ == "__main__":
    unittest.main()
