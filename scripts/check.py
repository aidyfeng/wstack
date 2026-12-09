"""Assert every skill folder is a loadable SKILL.md whose name matches the folder,
and every client manifest declares the same plugin version."""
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
