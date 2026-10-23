import shutil
import sys
import zipfile
from pathlib import Path

from manifest import BUNDLE_SKILL, DIST, SKILLS, SKILLS_DIR, expected_files, openai_yaml

GENERATED_DIRS = ("references", "assets", "agents")


def sync_skill(skills_dir, name):
    skill_dir = skills_dir / name
    if not (skill_dir / "SKILL.md").is_file():
        raise SystemExit(f"error: {skill_dir / 'SKILL.md'} is missing")
    for generated in GENERATED_DIRS:
        shutil.rmtree(skill_dir / generated, ignore_errors=True)
    for relative, source in expected_files(name).items():
        target = skill_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    agents = skill_dir / "agents"
    agents.mkdir(exist_ok=True)
    (agents / "openai.yaml").write_bytes(openai_yaml(name).encode("utf-8"))


def bundle(skills_dir, name, out_file):
    root = skills_dir / name
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_file, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(root.rglob("*")):
            if path.is_file() and path.name != ".DS_Store":
                archive.write(path, path.relative_to(skills_dir).as_posix())
    return out_file


def build(skills_dir=SKILLS_DIR, dist=DIST):
    for name in SKILLS:
        sync_skill(skills_dir, name)
        print(f"  synced  {name}")
    for stale in dist.glob("*.skill") if dist.exists() else []:
        stale.unlink()
    out_file = bundle(skills_dir, BUNDLE_SKILL, dist / f"{BUNDLE_SKILL}.skill")
    print(f"  bundled {out_file.relative_to(dist.parent).as_posix()}")
    return out_file


if __name__ == "__main__":
    build()
    sys.exit(0)
