"""diet.py 자동 테스트. 실행: python3 -m unittest discover tests"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIET = HERE.parent / "skills/md-diet/scripts/diet.py"


class DietTest(unittest.TestCase):
    # 테스트마다 가상 프로젝트와 빈 홈 폴더를 새로 만든다. 실제 ~/.claude 가 섞이지 않게 하기 위해서다
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "project"
        self.home = Path(self.tmp.name).resolve() / "home"
        self.home.mkdir()
        subprocess.run([sys.executable, HERE / "make_fixture.py", self.root], check=True)

    # diet.py 를 실제 사용자처럼 명령줄로 실행한다
    def diet(self, *args):
        env = {**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home), "PYTHONIOENCODING": "utf-8"}
        return subprocess.run([sys.executable, DIET, *map(str, args)], cwd=self.root, env=env,
                              capture_output=True, text=True, encoding="utf-8")

    # 프로젝트 안에 파일을 쓴다
    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    # import 는 상시 로드로, paths 규칙은 조건부 로드로 세야 한다
    def test_measure_separates_always_loaded_from_on_demand(self):
        self.write(".claude/rules/api.md", '---\npaths:\n  - "src/api/**"\n---\n- a\n')
        self.write(".claude/rules/all.md", "- b\n")
        always, on_demand = self.diet("measure").stdout.split("LOADED ON DEMAND")
        self.assertIn("style.md", always)
        self.assertIn("all.md", always)
        self.assertNotIn("api.md", always)
        self.assertIn("api.md", on_demand)

    # paths 규칙 안의 import 는 조건과 무관하게 세션 시작 때 로드되므로 상시 로드로 세야 한다
    def test_measure_counts_import_inside_paths_rule_as_always_loaded(self):
        self.write("docs/decisions-extra.md", "- never do x\n")
        self.write(".claude/rules/api.md", '---\npaths:\n  - "src/api/**"\n---\n@../../docs/decisions-extra.md\n')
        always, on_demand = self.diet("measure").stdout.split("LOADED ON DEMAND")
        self.assertIn("decisions-extra.md", always)
        self.assertIn("api.md", on_demand)

    # 코드 안의 @ 표기는 import 가 아니다
    def test_measure_ignores_imports_in_code(self):
        self.write("CLAUDE.md", "`@docs/style.md`\n\n```\n@docs/style.md\n```\n")
        self.assertNotIn("style.md", self.diet("measure").stdout)

    # 없는 명령·경로와 외부 절 참조는 잡고, 있는 명령은 잡지 않는다
    def test_check_reports_dead_references(self):
        out = self.diet("check").stdout
        self.assertIn("'lint'", out)
        self.assertIn("src/store", out)
        self.assertIn("docs/billing.md:3", out)
        self.assertNotIn("'build", out)
        self.assertNotIn("'db:migrate'", out)

    # 줄이 사라지면 실패하고, 삭제 기록에 적으면 통과해야 한다
    def test_verify_fails_until_every_line_is_accounted_for(self):
        folder = self.diet("backup", "CLAUDE.md").stdout.strip()
        text = (self.root / "CLAUDE.md").read_text(encoding="utf-8")
        line = "- Follow best practices.\n"
        self.write("CLAUDE.md", text.replace(line, ""))
        result = self.diet("verify", folder, "CLAUDE.md")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Follow best practices.", result.stdout)
        with open(Path(folder) / "dropped.md", "a", encoding="utf-8") as f:
            f.write("\n## Generic\n\n" + line)
        self.assertEqual(self.diet("verify", folder, "CLAUDE.md").returncode, 0)

    # 코드 블록 안의 # 주석이 사라져도 잡아야 한다
    def test_verify_sees_comments_inside_code_blocks(self):
        self.write("CLAUDE.md", "# Title\n\n```bash\n# needs VPN\nmake\n```\n")
        folder = self.diet("backup", "CLAUDE.md").stdout.strip()
        self.write("CLAUDE.md", "make\n")
        result = self.diet("verify", folder, "CLAUDE.md")
        self.assertIn("needs VPN", result.stdout)
        self.assertNotIn("Title", result.stdout)

    # 백업본은 원본과 같아야 하고, 지침 파일로 인식될 이름이면 안 된다
    def test_backup_is_exact_and_not_loadable(self):
        folder = Path(self.diet("backup", "CLAUDE.md").stdout.strip())
        self.assertEqual((folder / "CLAUDE.md.orig").read_bytes(), (self.root / "CLAUDE.md").read_bytes())
        self.assertEqual(list(folder.rglob("CLAUDE.md")), [])

    # 프로젝트 밖의 파일은 백업 대상으로 받지 않는다
    def test_backup_refuses_files_outside_project(self):
        outside = self.home / "CLAUDE.md"
        outside.write_text("x", encoding="utf-8")
        self.assertNotEqual(self.diet("backup", outside).returncode, 0)


if __name__ == "__main__":
    unittest.main()
