import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENTRY = "skills/orchestration/SKILL.md"
PLAYBOOK = "skills/wayne-mode/playbooks/orchestration.md"
DELIVERY = "skills/standard-multi-agent-delivery/SKILL.md"


class OrchestrationCheckTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for path in (
            "scripts/check.py", "README.md", ENTRY, PLAYBOOK, DELIVERY,
            "skills/wayne-mode/SKILL.md", "skills/standard-dev-workflow/SKILL.md",
        ):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target)

    def check(self):
        return subprocess.run(
            [sys.executable, "scripts/check.py"], cwd=self.root,
            capture_output=True, text=True, encoding="utf-8",
        )

    def replace_line(self, path, prefix, replacement):
        target = self.root / path
        text = target.read_text(encoding="utf-8")
        line = next(line for line in text.splitlines() if line.startswith(prefix))
        target.write_text(text.replace(line, replacement, 1), encoding="utf-8")

    def assert_rejected(self, message):
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(message, result.stderr)

    def test_allows_prohibition_and_explicit_handoff(self):
        with (self.root / PLAYBOOK).open("a", encoding="utf-8") as file:
            file.write(
                "\n无需总控初审。总控不得初审。取消总控初审。严禁总控跑回归。用户明确要求提前验收时，总控安排独立评审者跑回归。"
                "\n项目明确要求时，每个切片均须独立验收。禁止再派独立验收会话。\n"
            )
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_controller_precheck(self):
        for path, instruction in (
            ("README.md", "编排总控调度、按已有证据初审并汇总。"),
            (ENTRY, "总控依据已有交付证据初审范围与契约。"),
            (ENTRY, "总控只调度、初审、安排返修和汇总证据。"),
            ("skills/wayne-mode/SKILL.md", "编排总控只调度、按已有证据初审并汇总。"),
            (PLAYBOOK, "总控依据已有交付证据初审范围、契约与跨切片冲突。"),
            (DELIVERY, "总控按交付证据做范围和契约初审，安排返修和独立复验。"),
            (PLAYBOOK, "初审通过后回流合入当前特性分支。"),
            (DELIVERY, "## 总控初审"),
        ):
            with self.subTest(path=path):
                target = self.root / path
                original = target.read_text(encoding="utf-8")
                target.write_text(original + "\n" + instruction, encoding="utf-8")
                self.assert_rejected("不得要求总控初审")
                target.write_text(original, encoding="utf-8")

    def test_rejects_controller_acceptance(self):
        for instruction in (
            "总控亲自跑回归并代签验收结论。",
            "总控收回切片提交，在对应集成分支跑回归。",
        ):
            with self.subTest(instruction=instruction):
                target = self.root / PLAYBOOK
                original = (ROOT / PLAYBOOK).read_text(encoding="utf-8")
                target.write_text(original + "\n" + instruction, encoding="utf-8")
                self.assert_rejected("总控被指派")

    def test_rejects_low_risk_row_that_skips_acceptance(self):
        self.replace_line(DELIVERY, "| `Low` |", "| `Low` | 纯文案 | 0 席，总控初审即可放行 |")
        self.assert_rejected("低风险行须链接独立验收规则")

    def test_rejects_controller_verifying_integration_branch(self):
        self.replace_line(
            DELIVERY, "| 位于默认主干，多个垂直切片",
            "| 默认主干 | 主干扇出 | 总控分别验证对应集成分支 |",
        )
        self.assert_rejected("总控被指派")

    def test_rejects_empty_acceptance_section(self):
        target = self.root / DELIVERY
        before, _, remainder = target.read_text(encoding="utf-8").partition("## 编排独立验收\n")
        _, _, after = remainder.partition("\n## ")
        self.assertTrue(after)
        target.write_text(before + "## 编排独立验收\n\n## " + after, encoding="utf-8")
        self.assert_rejected("编排独立验收规则缺少正文")

    def test_rejects_broken_entry_routes(self):
        for path in (ENTRY, PLAYBOOK):
            target = self.root / path
            text = target.read_text(encoding="utf-8")
            for anchor, message in (
                ("#编排独立验收", "未链接编排独立验收规则"),
                ("#pr-代码审查", "未链接 PR 代码审查规则"),
            ):
                with self.subTest(path=path, anchor=anchor):
                    target.write_text(text.replace(anchor, "#旧锚点"), encoding="utf-8")
                    self.assert_rejected(message)
                    target.write_text(text, encoding="utf-8")

    def test_acceptance_and_review_share_one_pr_gate(self):
        document = (self.root / DELIVERY).read_text(encoding="utf-8")
        review = document.partition("## PR 代码审查\n")[2].partition("\n## ")[0]
        for phase, required in (
            ("日常迭代", ("实验页", "不派发独立验收", "代码审查", "自测通过后直接推进")),
            ("正式准备创建 PR", ("每个 PR", "完整差异", "风险", "同一任务")),
            ("PR 审查阶段的返修", ("集中修复", "统一复审", "只复验受影响")),
            ("已开 PR 后补改", ("先复审再推送", "项目规则")),
        ):
            with self.subTest(phase=phase):
                row = next((line for line in review.splitlines() if line.startswith(f"| {phase} |")), "")
                self.assertTrue(row, f"缺少阶段：{phase}")
                for fragment in required:
                    self.assertIn(fragment, row)
        acceptance = document.partition("## 编排独立验收\n")[2].partition("\n## ")[0]
        for fragment in ("同一会话", "不另派验收任务", "均不同家族"):
            self.assertIn(fragment, acceptance)

    def test_rejects_ungated_acceptance(self):
        for path, instruction in (
            (ENTRY, "每个切片及返修版本均须独立验收。"),
            (PLAYBOOK, "集成后再派独立验收会话执行回归。"),
            ("README.md", "日常迭代独立验收照常进行。"),
            ("skills/wayne-mode/SKILL.md", "每个切片、返修及集成须由独立会话验收。"),
            ("skills/standard-dev-workflow/SKILL.md", "独立验收无需等待代码审查。"),
            (DELIVERY, "每个编排任务都必须独立验收。"),
        ):
            with self.subTest(path=path):
                target = self.root / path
                original = target.read_text(encoding="utf-8")
                target.write_text(original + "\n" + instruction, encoding="utf-8")
                self.assert_rejected("不得自动派发独立验收")
                target.write_text(original, encoding="utf-8")

    def test_rejects_separate_acceptance_task(self):
        self.replace_line(DELIVERY, "主会话担任开发总控时", "<!-- 同一会话 不另派验收任务 -->代码审查后另派验收任务。")
        self.assert_rejected("独立验收须与代码审查合并派发")

    def test_rejects_ungated_slice_review(self):
        with (self.root / PLAYBOOK).open("a", encoding="utf-8") as file:
            file.write("\n初审通过后按切片风险等级派发代码审查。\n")
        self.assert_rejected("日常切片交付不得自动派发代码审查")
