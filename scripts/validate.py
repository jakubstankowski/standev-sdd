import json
import re
import sys
import zipfile
from pathlib import Path

from manifest import (
    BUNDLE_SKILL,
    DIST,
    ROOT,
    SHARED,
    SKILLS,
    SKILLS_DIR,
    VERSION,
    expected_files,
    openai_yaml,
)

NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LOCAL_PATH_PATTERN = re.compile(r"`((?:references|assets)/[^`\s]+)`")
FORBIDDEN_IN_STAGES = ("docs/tasks", "AutoEcom", ".claude/context", "Modules.Contracts", "lerna", "Supabase")
STAGES_THAT_DISCOVER_PATHS = {"init.md"}
ALLOWED_FRONTMATTER = {"name", "description", "disable-model-invocation", "license", "metadata"}
TASK_KEYS = {"id", "title", "status", "risk", "depends_on", "spec_review", "code_review", "source", "created", "updated", "archived_at"}
TASK_STATUSES = {"fetched", "specified", "spec_reviewed", "planned", "plan_reviewed", "implemented", "scaffolded", "code_reviewed", "done", "archived"}
REVIEW_RESULTS = {"null", "PASS", "PASS WITH ISSUES", "FAIL"}
RISKS = {"null", "low", "medium", "high"}
CHECK_RESULTS = {"null", "PASS", "FAIL", "NOT RUN"}
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
MERGE_APPROVAL = re.compile(r'^"([0-9a-f]{40}), [^,"]+, \d{4}-\d{2}-\d{2}"$')
PLAN_APPROVAL = re.compile(r'^"[^,"]+, \d{4}-\d{2}-\d{2}"$')
TASK_ARTIFACTS = ("00-raw-task.md", "02-spec.md", "03-spec-review.md", "04-implementation-plan.md", "05-code-review.md", "06-implementation-done.md")
MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)\)")
CONVENTION_RULE = re.compile(r"^### (C-\d+): \S", re.MULTILINE)
RULE_SEVERITY = re.compile(r"^- Severity: (blocker|issue)$", re.MULTILINE)
RULE_STATUS = re.compile(r"^- Status: (active|retired \(\d{4}-\d{2}-\d{2}: [^)]+\))$", re.MULTILINE)
LOG_DECISIONS = {"accepted", "merged", "rejected", "created", "retired"}


def parse_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        key, separator, value = line.partition(":")
        if not separator:
            return None
        fields[key.strip()] = value.strip()
    return None


def check_frontmatter(text, folder_name):
    fields = parse_frontmatter(text)
    if fields is None:
        return [f"{folder_name}: SKILL.md has no valid frontmatter"]
    errors = []
    name = fields.get("name", "")
    description = fields.get("description", "")
    if name != folder_name:
        errors.append(f"{folder_name}: frontmatter name '{name}' does not match the folder")
    if not NAME_PATTERN.match(name) or len(name) > 64:
        errors.append(f"{folder_name}: name must be lowercase words joined by hyphens, max 64 chars")
    if not description:
        errors.append(f"{folder_name}: description is empty")
    if len(description) > 1024:
        errors.append(f"{folder_name}: description is {len(description)} chars, max 1024")
    for key in fields:
        if key not in ALLOWED_FRONTMATTER:
            errors.append(f"{folder_name}: unsupported frontmatter key '{key}'")
    return errors


def check_skill_dirs(skills_dir):
    errors = []
    present = {path.name for path in skills_dir.iterdir() if path.is_dir()} if skills_dir.exists() else set()
    for missing in sorted(set(SKILLS) - present):
        errors.append(f"{missing}: skill folder is missing")
    for extra in sorted(present - set(SKILLS)):
        errors.append(f"{extra}: skill folder is not listed in scripts/manifest.py")
    return errors


def check_skill(skills_dir, name):
    skill_dir = skills_dir / name
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"{name}: SKILL.md is missing"]
    errors = check_frontmatter(skill_md.read_text(encoding="utf-8"), name)
    expected = expected_files(name)
    for relative, source in expected.items():
        target = skill_dir / relative
        if not target.is_file():
            errors.append(f"{name}: {relative.as_posix()} is missing, run scripts/build.py")
        elif target.read_bytes() != source.read_bytes():
            errors.append(f"{name}: {relative.as_posix()} differs from shared/, run scripts/build.py")
    for folder in ("references", "assets"):
        for path in sorted((skill_dir / folder).rglob("*")) if (skill_dir / folder).exists() else []:
            relative = path.relative_to(skill_dir)
            if path.is_file() and relative not in expected:
                errors.append(f"{name}: {relative.as_posix()} is not produced by the build")
    agents_yaml = skill_dir / "agents" / "openai.yaml"
    if not agents_yaml.is_file() or agents_yaml.read_text(encoding="utf-8") != openai_yaml(name):
        errors.append(f"{name}: agents/openai.yaml is missing or stale, run scripts/build.py")
    for document in [skill_md, *[skill_dir / relative for relative in expected if relative.suffix == ".md"]]:
        if not document.is_file():
            continue
        for reference in LOCAL_PATH_PATTERN.findall(document.read_text(encoding="utf-8")):
            if not (skill_dir / reference).is_file():
                errors.append(f"{name}: {document.relative_to(skill_dir).as_posix()} points at missing {reference}")
    return errors


def check_stages(shared_dir):
    errors = []
    for stage in sorted((shared_dir / "stages").glob("*.md")):
        if stage.name in STAGES_THAT_DISCOVER_PATHS:
            continue
        text = stage.read_text(encoding="utf-8")
        for forbidden in FORBIDDEN_IN_STAGES:
            if forbidden in text:
                errors.append(f"shared/stages/{stage.name}: contains project-specific '{forbidden}'")
    return errors


def load_json(path, errors):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"{path.relative_to(ROOT).as_posix()}: {error}")
        return None


def short_version(version):
    return ".".join(version.split(".")[:2])


def check_versions(shared_dir):
    errors = []
    current = short_version(VERSION)
    core = (shared_dir / "core.md").read_text(encoding="utf-8")
    marker = re.search(r"These rules are standev-sdd \*\*(\d+\.\d+)\*\*", core)
    if not marker or marker.group(1) != current:
        errors.append(f"shared/core.md: the Versions section must say standev-sdd **{current}**")
    config = (shared_dir / "templates" / "config.yml").read_text(encoding="utf-8")
    setting = re.search(r"^sdd_version: (\S+)$", config, re.MULTILINE)
    if not setting or setting.group(1) != current:
        errors.append(f"shared/templates/config.yml: sdd_version must be {current}")
    update = shared_dir / "stages" / "update.md"
    if update.is_file() and not re.search(rf"^\| {re.escape(current)} \|", update.read_text(encoding="utf-8"), re.MULTILINE):
        errors.append(f"shared/stages/update.md: no row for {current} in the table of changes")
    return errors


def check_manifests(root):
    errors = []
    claude_plugin = load_json(root / ".claude-plugin" / "plugin.json", errors)
    claude_market = load_json(root / ".claude-plugin" / "marketplace.json", errors)
    codex_plugin = load_json(root / "plugins" / "standev-sdd" / ".codex-plugin" / "plugin.json", errors)
    codex_market = load_json(root / ".agents" / "plugins" / "marketplace.json", errors)
    if claude_plugin is not None:
        listed = [Path(entry).name for entry in claude_plugin.get("skills", [])]
        if sorted(listed) != sorted(SKILLS):
            errors.append(".claude-plugin/plugin.json: skills list does not match scripts/manifest.py")
        for entry in claude_plugin.get("skills", []):
            if not (root / entry).is_dir():
                errors.append(f".claude-plugin/plugin.json: {entry} does not exist")
    versions = {
        ".claude-plugin/plugin.json": claude_plugin and claude_plugin.get("version"),
        ".claude-plugin/marketplace.json": claude_market and claude_market.get("metadata", {}).get("version"),
        ".claude-plugin/marketplace.json plugins[0]": claude_market and claude_market.get("plugins", [{}])[0].get("version"),
        "plugins/standev-sdd/.codex-plugin/plugin.json": codex_plugin and codex_plugin.get("version"),
    }
    for where, version in versions.items():
        if version != VERSION:
            errors.append(f"{where}: version {version} does not match {VERSION}")
    if codex_plugin is not None:
        skills_path = root / "plugins" / "standev-sdd" / codex_plugin.get("skills", "")
        if not skills_path.is_dir():
            errors.append("plugins/standev-sdd/.codex-plugin/plugin.json: skills path does not exist")
    if codex_market is not None:
        for plugin in codex_market.get("plugins", []):
            path = plugin.get("source", {}).get("path", "")
            if not (root / path / ".codex-plugin" / "plugin.json").is_file():
                errors.append(f".agents/plugins/marketplace.json: {path} has no .codex-plugin/plugin.json")
    return errors


def check_bundle(bundle_file, skills_dir):
    if not bundle_file.is_file():
        return []
    errors = []
    with zipfile.ZipFile(bundle_file) as archive:
        names = set(archive.namelist())
    expected = {
        path.relative_to(skills_dir).as_posix()
        for path in (skills_dir / BUNDLE_SKILL).rglob("*")
        if path.is_file() and path.name != ".DS_Store"
    }
    if names != expected:
        errors.append(f"dist/{bundle_file.name}: contents differ from the skill folder, run scripts/build.py")
    return errors


def review_result(text, label):
    match = re.search(rf"{label}:\s*(PASS WITH ISSUES|PASS|FAIL)", text)
    return match.group(1) if match else None


def weakest(results):
    for result in ("FAIL", "PASS WITH ISSUES", "PASS"):
        if result in results:
            return result
    return None


def part_letters(task_dir, stem):
    pattern = re.compile(rf"^{re.escape(stem)}-([a-z])\.md$")
    return sorted(match.group(1) for path in task_dir.glob(f"{stem}-*.md") if (match := pattern.match(path.name)))


def check_parts(task_dir, where, status):
    errors = []
    plan_parts = part_letters(task_dir, "04-implementation-plan")
    review_parts = part_letters(task_dir, "05-code-review")
    for stem, parts in (("04-implementation-plan", plan_parts), ("05-code-review", review_parts)):
        if parts and (task_dir / f"{stem}.md").is_file():
            errors.append(f"{where}: {stem}.md sits next to part files {stem}-*.md")
    for part in review_parts:
        if part not in plan_parts:
            errors.append(f"{where}: 05-code-review-{part}.md has no 04-implementation-plan-{part}.md")
    if status in {"code_reviewed", "done", "archived"}:
        for part in plan_parts:
            if part not in review_parts:
                errors.append(f"{where}: part {part} has a plan but no code review")
    return plan_parts, review_parts, errors


def check_task_folder(task_dir):
    where = task_dir.as_posix()
    task_md = task_dir / "task.md"
    if not task_md.is_file():
        return [f"{where}: task.md is missing"]
    fields = parse_frontmatter(task_md.read_text(encoding="utf-8"))
    if fields is None:
        return [f"{where}/task.md: no valid frontmatter"]
    errors = []
    missing = TASK_KEYS - set(fields)
    if missing:
        errors.append(f"{where}/task.md: missing keys {sorted(missing)}")
    if fields.get("status") not in TASK_STATUSES:
        errors.append(f"{where}/task.md: unknown status '{fields.get('status')}'")
    if fields.get("risk") not in RISKS:
        errors.append(f"{where}/task.md: unknown risk '{fields.get('risk')}'")
    candidate = fields.get("candidate", "null")
    if candidate != "null" and not FULL_SHA.match(candidate):
        errors.append(f"{where}/task.md: candidate '{candidate}' is not a full commit SHA")
    if fields.get("checks", "null") not in CHECK_RESULTS:
        errors.append(f"{where}/task.md: unknown checks '{fields.get('checks')}'")
    plan_approval = fields.get("plan_approval", "null")
    if plan_approval != "null" and not PLAN_APPROVAL.match(plan_approval):
        errors.append(f"{where}/task.md: plan_approval must be \"who, YYYY-MM-DD\" or null")
    merge_approval = fields.get("merge_approval", "null")
    approved = MERGE_APPROVAL.match(merge_approval)
    if merge_approval != "null" and not approved:
        errors.append(f"{where}/task.md: merge_approval must be \"full SHA, who, YYYY-MM-DD\" or null")
    if approved and fields.get("plan_review", "null") != "null" and plan_approval == "null":
        errors.append(f"{where}/task.md: merge_approval is set but the plan was never approved")
    status = fields.get("status")
    plan_parts, review_parts, part_errors = check_parts(task_dir, where, status)
    errors.extend(part_errors)
    declared = fields.get("parts", "[]").strip("[]").replace(" ", "")
    if "parts" in fields and declared and sorted(declared.split(",")) != plan_parts:
        errors.append(f"{where}/task.md: parts [{declared}] do not match the plan files {plan_parts}")
    review_files = {
        "spec_review": ["03-spec-review.md"],
        "plan_review": ["04-plan-review.md"],
        "code_review": [f"05-code-review-{part}.md" for part in review_parts] or ["05-code-review.md"],
    }
    for key, label in (("spec_review", "Overall assessment"), ("plan_review", "Overall assessment"), ("code_review", "Overall result")):
        value = fields.get(key, "null")
        if value not in REVIEW_RESULTS:
            errors.append(f"{where}/task.md: unknown {key} '{value}'")
        paths = [task_dir / name for name in review_files[key] if (task_dir / name).is_file()]
        if value not in (None, "null") and paths:
            actual = weakest([review_result(path.read_text(encoding="utf-8"), label) for path in paths])
            if actual != value:
                errors.append(f"{where}/task.md: {key} '{value}' does not match {', '.join(path.name for path in paths)}")
    if status in {"done", "archived"}:
        for artifact in TASK_ARTIFACTS:
            stem = artifact.removesuffix(".md")
            if stem in ("04-implementation-plan", "05-code-review") and part_letters(task_dir, stem):
                continue
            if not (task_dir / artifact).is_file():
                errors.append(f"{where}: {artifact} is missing for a {status} task")
        if "plan_review" in fields and not (task_dir / "04-plan-review.md").is_file():
            errors.append(f"{where}: 04-plan-review.md is missing for a {status} task")
    single_review = task_dir / "05-code-review.md"
    if candidate != "null" and single_review.is_file():
        reviewed = re.search(r"Reviewed commit:\s*([0-9a-f]{40})", single_review.read_text(encoding="utf-8"))
        if not reviewed or reviewed.group(1) != candidate:
            errors.append(f"{where}/task.md: candidate does not match the reviewed commit in 05-code-review.md")
    if approved and candidate != "null" and approved.group(1) != candidate:
        errors.append(f"{where}/task.md: merge_approval is for {approved.group(1)[:12]}, not the candidate; ask for a new approval")
    for review in sorted(task_dir.glob("05-code-review*.md")):
        errors.extend(check_candidates(review, where))
    done_md = task_dir / "06-implementation-done.md"
    if done_md.is_file() and "\n## UI Test Scenarios" not in done_md.read_text(encoding="utf-8"):
        errors.append(f"{where}: 06-implementation-done.md has no '## UI Test Scenarios' section")
    return errors


def section(text, heading):
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else None


def table_rows(body):
    rows = [line for line in body.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in row.strip("|").split("|")] for row in rows[2:]]


def check_candidates(path, where):
    body = section(path.read_text(encoding="utf-8"), "Convention Candidates")
    if body is None:
        return []
    errors = []
    ids = [row[0] for row in table_rows(body)]
    for candidate in ids:
        if not re.fullmatch(r"K-\d+", candidate):
            errors.append(f"{where}/{path.name}: convention candidate '{candidate}' is not K-<number>")
    if len(ids) != len(set(ids)):
        errors.append(f"{where}/{path.name}: duplicate convention candidate IDs")
    return errors


def check_conventions(path, log=None):
    where = path.as_posix()
    rules_text = section(path.read_text(encoding="utf-8"), "Rules")
    if rules_text is None:
        return [f"{where}: no '## Rules' section"]
    errors = []
    blocks = re.split(r"^(?=### )", rules_text, flags=re.MULTILINE)
    ids = []
    for block in blocks:
        match = CONVENTION_RULE.match(block)
        if not match:
            continue
        rule = match.group(1)
        ids.append(rule)
        if not RULE_SEVERITY.search(block):
            errors.append(f"{where}: {rule} needs '- Severity: blocker' or '- Severity: issue'")
        if not RULE_STATUS.search(block):
            errors.append(f"{where}: {rule} needs '- Status: active' or '- Status: retired (YYYY-MM-DD: reason)'")
    if not ids:
        errors.append(f"{where}: '## Rules' has no C-<number> rule")
    duplicates = sorted({rule for rule in ids if ids.count(rule) > 1})
    if duplicates:
        errors.append(f"{where}: rule numbers used twice: {', '.join(duplicates)}")
    if log is not None and log.is_file():
        body = log.read_text(encoding="utf-8")
        for row in table_rows(body):
            if len(row) != 5:
                errors.append(f"{log.as_posix()}: row '{' | '.join(row)}' needs 5 columns")
                continue
            _, candidate, decision, rule, _ = row
            if decision not in LOG_DECISIONS:
                errors.append(f"{log.as_posix()}: unknown decision '{decision}'")
            if rule != "—" and rule not in ids:
                errors.append(f"{log.as_posix()}: {rule} is not a rule in {path.name}")
            if candidate != "—" and not re.fullmatch(r"\S+ K-\d+", candidate):
                errors.append(f"{log.as_posix()}: candidate '{candidate}' is not '<TASK-ID> K-<number>'")
    return errors


def check_examples(root):
    examples = root / "examples"
    if not examples.is_dir():
        return ["examples/: folder is missing"]
    errors = []
    conventions = examples / "conventions.md"
    if conventions.is_file():
        errors.extend(error.replace(examples.as_posix(), "examples") for error in check_conventions(conventions, examples / "conventions-log.md"))
    for task_dir in sorted(path for path in examples.iterdir() if path.is_dir()):
        errors.extend(error.replace(task_dir.as_posix(), task_dir.relative_to(root).as_posix()) for error in check_task_folder(task_dir))
    return errors


def check_readme_links(root):
    errors = []
    for readme in ("README.md", "README.pl.md"):
        path = root / readme
        if not path.is_file():
            errors.append(f"{readme}: file is missing")
            continue
        for target in MARKDOWN_LINK.findall(path.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            if not (root / target.split("#")[0]).exists():
                errors.append(f"{readme}: link to missing {target}")
    return errors


def collect_errors(root=ROOT, skills_dir=SKILLS_DIR, shared_dir=SHARED, dist=DIST):
    errors = check_skill_dirs(skills_dir)
    for name in SKILLS:
        if (skills_dir / name).is_dir():
            errors.extend(check_skill(skills_dir, name))
    errors.extend(check_stages(shared_dir))
    errors.extend(check_versions(shared_dir))
    errors.extend(check_manifests(root))
    errors.extend(check_bundle(dist / f"{BUNDLE_SKILL}.skill", skills_dir))
    errors.extend(check_examples(root))
    errors.extend(check_readme_links(root))
    return errors


if __name__ == "__main__":
    found = collect_errors()
    for error in found:
        print(f"error: {error}")
    if found:
        sys.exit(1)
    print(f"OK: {len(SKILLS)} skills valid")
