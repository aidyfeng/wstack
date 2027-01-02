"""检查技能入口、编排验收路由与各客户端插件版本。"""
import json
import pathlib
import re
import sys

repo = pathlib.Path(__file__).resolve().parents[1]
root = repo / "skills"
errors = []
dirs = sorted(p for p in root.iterdir() if p.is_dir())
if not dirs:
    errors.append("skills/ is empty")
for folder in dirs:
    skill = folder / "SKILL.md"
    if not skill.is_file():
        errors.append(f"{folder.name}: missing SKILL.md")
        continue
    text = skill.read_text(encoding="utf-8")
    match = re.search(r"^name:\s*(\S+)\s*$", text, re.M)
    if not match:
        errors.append(f"{folder.name}: SKILL.md has no name")
    elif match.group(1) != folder.name:
        errors.append(f"{folder.name}: name is {match.group(1)}")
    if not re.search(r"^description:\s*", text, re.M):
        errors.append(f"{folder.name}: SKILL.md has no description")

delivery = "standard-multi-agent-delivery/SKILL.md"
acceptance = "编排独立验收"
for path in (
    "README.md", "orchestration/SKILL.md", "wayne-mode/SKILL.md",
    "wayne-mode/playbooks/orchestration.md", "standard-dev-workflow/SKILL.md", delivery,
):
    source = (repo if path == "README.md" else root) / path
    if not source.is_file():
        errors.append(f"{path}：缺少编排文档")
        continue
    document = re.sub(r"<!--.*?-->", "", source.read_text(encoding="utf-8"), flags=re.S)
    if path == delivery:
        section = re.search(rf"^## {acceptance}[ \t]*\n(.*?)(?=^#{{1,2}} |\Z)", document, re.M | re.S)
        if not section:
            errors.append(f"{path}：缺少编排独立验收规则")
        elif not section[1].strip():
            errors.append(f"{path}：编排独立验收规则缺少正文")
        elif "同一会话" not in section[1] or "不另派验收任务" not in section[1]:
            errors.append(f"{path}：独立验收须与代码审查合并派发")
        low_risk = re.search(r"^\|\s*`?Low`?\s*\|[^\n]*", document, re.M)
        if not low_risk or f"](#{acceptance})" not in low_risk[0]:
            errors.append(f"{path}：低风险行须链接独立验收规则")
    else:
        reference = ("skills/" if path == "README.md" else "../" * path.count("/")) + delivery
        if f"]({reference}#{acceptance})" not in document:
            errors.append(f"{path}：未链接编排独立验收规则")
        if f"]({reference}#pr-代码审查)" not in document:
            errors.append(f"{path}：未链接 PR 代码审查规则")
    # shortcut: 只匹配已知的逐次派验指令，新增反例时补充样本。
    if re.search(
        r"独立验收(?:照常进行|无需等待代码审查)|每个编排任务都必须独立验收"
        r"|(?<!明确要求时，)(?:每个|各)切片[^。；\n]*(?:均须独立验收|[均须]由[^。；\n]*独立会话验收|派独立会话验收)"
        r"|派发每个切片、返修和集成的验收|(?<!禁止)(?<!不得)(?<!不)再派独立验收(?:者|会话)",
        document,
    ):
        errors.append(f"{path}：日常迭代不得自动派发独立验收")
    # shortcut: 拦截已知的切片自动审查句式，新反例通过样本补充。
    if re.search(
        r"通过后按(?:切片)?风险等级[^。；\n]*(?:派发代码审查|新起独立对抗审查)"
        r"|按切片风险等级[^。；\n]*取席位|按风险安排代码审查，并按",
        document,
    ):
        errors.append(f"{path}：日常切片交付不得自动派发代码审查")
    # shortcut: 只检查同一分句中的初审要求，出现新句式时补样本。
    if re.search(
        r"(?<!不需要)(?<!无需|取消|不设|禁止|不得|严禁)总控"
        r"(?!不需要|无需|取消|不设|禁止|不得|严禁)[^，。；\n]*初审"
        r"|初审通过后|初审通过的切片",
        document,
    ):
        errors.append(f"{path}：日常交付不得要求总控初审")
    # shortcut: 只识别已知的总控代验句式，出现新反例时补样本。
    if re.search(
        r"(?<!严禁)(?<!禁止)(?<!不得)总控"
        r"(?:(?:收回|将)[^。；\n]*[，,]\s*)?(?:再|亲自|自行|分别)*"
        r"(?:在[^，。；\n]*分支|按\s*\[[^\]\n]+\]\([^)\n]+\)\s*)?"
        r"(?:(?:跑|执行|运行)(?:集成)?回归|验证(?:对应)?集成(?:分支|版本)|代签验收结论)",
        document,
    ):
        errors.append(f"{path}：总控被指派执行验收")

versions = {}
for manifest in sorted(repo.glob(".*/plugin.json")) + sorted(repo.glob(".*/marketplace.json")):
    data = json.loads(manifest.read_text(encoding="utf-8"))
    entries = [data] if manifest.name == "plugin.json" else data.get("plugins", [])
    for entry in entries:
        if "version" in entry:
            versions[str(manifest.relative_to(repo))] = entry["version"]
if len(set(versions.values())) > 1:
    listed = ", ".join(f"{path}={version}" for path, version in versions.items())
    errors.append(f"plugin versions differ: {listed}")
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"{len(dirs)} skills ok")
