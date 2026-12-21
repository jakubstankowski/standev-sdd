from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"
SKILLS_DIR = ROOT / "plugins" / "standev-sdd" / "skills"
DIST = ROOT / "dist"
BUNDLE_SKILL = "sdd"
VERSION = "0.3.0"

ALL_STAGES = [
    "init",
    "project-review",
    "task-breakdown",
    "fetch-tasks",
    "spec",
    "review-spec",
    "plan",
    "plan-fullstack",
    "plan-backend",
    "plan-frontend",
    "review-plan",
    "implement",
    "review-code",
    "done",
    "archive",
    "run",
    "conventions",
    "update",
]

ALL_TEMPLATES = [
    "config.yml",
    "task.md",
    "raw-task.md",
    "spec.md",
    "tasks-readme.md",
    "context/role.md",
    "context/rules.md",
    "context/conventions.md",
]

SKILLS = {
    "sdd": {
        "stages": ALL_STAGES,
        "templates": ALL_TEMPLATES,
        "display_name": "SDD",
        "short_description": "Spec-driven development pipeline",
        "default_prompt": "Use $sdd to take task PROJ-12 to the next stage of the spec-driven pipeline.",
        "implicit": True,
    },
    "sdd-init": {
        "stages": ["init", "update"],
        "templates": [
            "config.yml",
            "task.md",
            "tasks-readme.md",
            "context/role.md",
            "context/rules.md",
            "context/conventions.md",
        ],
        "display_name": "SDD: init",
        "short_description": "Set up spec-driven development in a repo",
        "default_prompt": "Use $sdd-init to set up spec-driven development in this repository.",
        "implicit": True,
    },
    "sdd-project-review": {
        "stages": ["project-review"],
        "templates": ["task.md"],
        "display_name": "SDD: project review",
        "short_description": "PASS/FAIL gate for a whole PRD",
        "default_prompt": "Use $sdd-project-review to check whether our PRD is ready to be split into tasks.",
        "implicit": True,
    },
    "sdd-task-breakdown": {
        "stages": ["task-breakdown"],
        "templates": ["task.md"],
        "display_name": "SDD: task breakdown",
        "short_description": "Split a reviewed PRD into a backlog",
        "default_prompt": "Use $sdd-task-breakdown to turn the reviewed PRD into a backlog ready for the tracker.",
        "implicit": True,
    },
    "sdd-fetch-tasks": {
        "stages": ["fetch-tasks"],
        "templates": ["raw-task.md", "task.md"],
        "display_name": "SDD: fetch tasks",
        "short_description": "Pull tickets into the task folder",
        "default_prompt": "Use $sdd-fetch-tasks to fetch PROJ-12 from the tracker.",
        "implicit": True,
    },
    "sdd-spec": {
        "stages": ["spec"],
        "templates": ["spec.md", "task.md"],
        "display_name": "SDD: spec",
        "short_description": "Turn a raw task into a specification",
        "default_prompt": "Use $sdd-spec to write the specification for PROJ-12.",
        "implicit": True,
    },
    "sdd-review-spec": {
        "stages": ["review-spec"],
        "templates": ["task.md"],
        "display_name": "SDD: review spec",
        "short_description": "Gate a task specification",
        "default_prompt": "Use $sdd-review-spec to review the specification of PROJ-12.",
        "implicit": True,
    },
    "sdd-plan": {
        "stages": ["plan", "plan-fullstack", "plan-backend", "plan-frontend"],
        "templates": ["task.md"],
        "display_name": "SDD: plan",
        "short_description": "Turn an approved spec into a plan",
        "default_prompt": "Use $sdd-plan to write the implementation plan for PROJ-12.",
        "implicit": True,
    },
    "sdd-review-plan": {
        "stages": ["review-plan"],
        "templates": ["task.md"],
        "display_name": "SDD: review plan",
        "short_description": "Gate a plan and record its approval",
        "default_prompt": "Use $sdd-review-plan to review the implementation plan of PROJ-12.",
        "implicit": True,
    },
    "sdd-implement": {
        "stages": ["implement"],
        "templates": ["task.md"],
        "display_name": "SDD: implement",
        "short_description": "Implement an approved plan as commits",
        "default_prompt": "Use $sdd-implement to implement the approved plan of PROJ-12.",
        "implicit": True,
    },
    "sdd-review-code": {
        "stages": ["review-code"],
        "templates": ["task.md"],
        "display_name": "SDD: review code",
        "short_description": "Review code against spec and plan",
        "default_prompt": "Use $sdd-review-code to review the implementation of PROJ-12.",
        "implicit": True,
    },
    "sdd-done": {
        "stages": ["done"],
        "templates": ["task.md"],
        "display_name": "SDD: done",
        "short_description": "Record the delivery manifest",
        "default_prompt": "Use $sdd-done to record what was delivered for PROJ-12.",
        "implicit": True,
    },
    "sdd-archive": {
        "stages": ["archive"],
        "templates": ["task.md"],
        "display_name": "SDD: archive",
        "short_description": "Move finished tasks to the archive",
        "default_prompt": "Use $sdd-archive to archive every finished task.",
        "implicit": True,
    },
    "sdd-conventions": {
        "stages": ["conventions"],
        "templates": ["task.md", "context/conventions.md"],
        "display_name": "SDD: conventions",
        "short_description": "Keep numbered project conventions and decide candidates",
        "default_prompt": "Use $sdd-conventions to turn the convention candidates from our reviews into rules.",
        "implicit": True,
    },
    "sdd-update": {
        "stages": ["update"],
        "templates": ["config.yml", "task.md"],
        "display_name": "SDD: update",
        "short_description": "Update a repository to the installed standev-sdd version",
        "default_prompt": "Use $sdd-update to bring this repository up to the installed standev-sdd version.",
        "implicit": True,
    },
    "sdd-run": {
        "stages": ALL_STAGES,
        "templates": ALL_TEMPLATES,
        "display_name": "SDD: run",
        "short_description": "Drive tasks through the pipeline to the next decision",
        "default_prompt": "Use $sdd-run to take PROJ-12 as far as it can go without me.",
        "implicit": True,
    },
}


def expected_files(name):
    spec = SKILLS[name]
    files = {Path("references/core.md"): SHARED / "core.md"}
    for stage in spec["stages"]:
        files[Path("references") / f"{stage}.md"] = SHARED / "stages" / f"{stage}.md"
    for template in spec["templates"]:
        files[Path("assets") / template] = SHARED / "templates" / template
    return files


def openai_yaml(name):
    spec = SKILLS[name]
    implicit = "true" if spec["implicit"] else "false"
    return (
        "interface:\n"
        f'  display_name: "{spec["display_name"]}"\n'
        f'  short_description: "{spec["short_description"]}"\n'
        f'  default_prompt: "{spec["default_prompt"]}"\n'
        "policy:\n"
        f"  allow_implicit_invocation: {implicit}\n"
    )
