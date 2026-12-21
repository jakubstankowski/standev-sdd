import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build
import validate
from manifest import BUNDLE_SKILL, ROOT, SHARED, SKILLS, SKILLS_DIR


class BuiltSkillsTestCase(unittest.TestCase):
    def setUp(self):
        self.workdir = Path(tempfile.mkdtemp())
        self.skills_dir = self.workdir / "skills"
        shutil.copytree(SKILLS_DIR, self.skills_dir)
        self.dist = self.workdir / "dist"
        build.build(self.skills_dir, self.dist)

    def tearDown(self):
        shutil.rmtree(self.workdir, ignore_errors=True)

    def errors(self):
        return validate.collect_errors(ROOT, self.skills_dir, SHARED, self.dist)


class RepositoryTest(BuiltSkillsTestCase):
    def test_fresh_build_is_valid(self):
        self.assertEqual(self.errors(), [])

    def test_bundle_contains_only_the_router_skill(self):
        with zipfile.ZipFile(self.dist / f"{BUNDLE_SKILL}.skill") as archive:
            names = archive.namelist()
        self.assertIn(f"{BUNDLE_SKILL}/SKILL.md", names)
        self.assertIn(f"{BUNDLE_SKILL}/references/core.md", names)
        self.assertIn(f"{BUNDLE_SKILL}/assets/config.yml", names)
        self.assertTrue(all(name.startswith(f"{BUNDLE_SKILL}/") for name in names))

    def test_every_skill_carries_core_rules(self):
        for name in SKILLS:
            self.assertTrue((self.skills_dir / name / "references" / "core.md").is_file(), name)

    def test_drift_from_shared_is_reported(self):
        target = self.skills_dir / "sdd-spec" / "references" / "spec.md"
        target.write_text(target.read_text(encoding="utf-8") + "\nedited by hand\n", encoding="utf-8")
        self.assertTrue(any("sdd-spec: references/spec.md differs" in error for error in self.errors()))

    def test_unbuilt_extra_file_is_reported(self):
        (self.skills_dir / "sdd-plan" / "references" / "notes.md").write_text("stray", encoding="utf-8")
        self.assertTrue(any("notes.md is not produced by the build" in error for error in self.errors()))

    def test_missing_local_reference_is_reported(self):
        skill_md = self.skills_dir / "sdd-done" / "SKILL.md"
        skill_md.write_text(skill_md.read_text(encoding="utf-8") + "\nSee `references/nowhere.md`.\n", encoding="utf-8")
        self.assertTrue(any("missing references/nowhere.md" in error for error in self.errors()))

    def test_scaffold_skill_is_gone(self):
        self.assertNotIn("sdd-scaffold", SKILLS)
        self.assertFalse((self.skills_dir / "sdd-scaffold").exists())


class FrontmatterTest(unittest.TestCase):
    def test_valid(self):
        text = "---\nname: sdd-spec\ndescription: Writes a spec.\n---\nbody\n"
        self.assertEqual(validate.check_frontmatter(text, "sdd-spec"), [])

    def test_name_must_match_folder(self):
        text = "---\nname: spec\ndescription: Writes a spec.\n---\n"
        self.assertTrue(validate.check_frontmatter(text, "sdd-spec"))

    def test_rejects_uppercase_name(self):
        text = "---\nname: SDD-Spec\ndescription: Writes a spec.\n---\n"
        self.assertTrue(validate.check_frontmatter(text, "SDD-Spec"))

    def test_rejects_long_description(self):
        text = "---\nname: sdd-spec\ndescription: " + "x" * 1025 + "\n---\n"
        self.assertTrue(validate.check_frontmatter(text, "sdd-spec"))

    def test_rejects_unknown_key(self):
        text = "---\nname: sdd-spec\ndescription: Writes a spec.\nargument-hint: <id>\n---\n"
        self.assertTrue(validate.check_frontmatter(text, "sdd-spec"))

    def test_rejects_missing_frontmatter(self):
        self.assertTrue(validate.check_frontmatter("# no frontmatter\n", "sdd-spec"))


class ExampleTaskTest(unittest.TestCase):
    def setUp(self):
        self.task_dir = Path(tempfile.mkdtemp()) / "example-task"
        shutil.copytree(ROOT / "examples" / "example-task", self.task_dir)

    def tearDown(self):
        shutil.rmtree(self.task_dir.parent, ignore_errors=True)

    def replace_in_task_md(self, old, new):
        task_md = self.task_dir / "task.md"
        task_md.write_text(task_md.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")

    def test_example_is_consistent(self):
        self.assertEqual(validate.check_task_folder(self.task_dir), [])

    def test_review_result_mismatch_is_reported(self):
        self.replace_in_task_md("spec_review: PASS WITH ISSUES", "spec_review: FAIL")
        self.assertTrue(any("does not match 03-spec-review.md" in error for error in validate.check_task_folder(self.task_dir)))

    def test_unknown_status_is_reported(self):
        self.replace_in_task_md("status: done", "status: finished")
        self.assertTrue(any("unknown status" in error for error in validate.check_task_folder(self.task_dir)))

    def test_short_candidate_is_reported(self):
        self.replace_in_task_md("candidate: 8b1e4d7a0c3f6b9e2d5a8c1f4b7e0d3a6c9f2b5e", "candidate: 8b1e4d7")
        self.assertTrue(any("not a full commit SHA" in error for error in validate.check_task_folder(self.task_dir)))

    def test_candidate_must_match_the_reviewed_commit(self):
        self.replace_in_task_md("candidate: 8b1e4d7a0c3f6b9e2d5a8c1f4b7e0d3a6c9f2b5e", "candidate: " + "0" * 40)
        self.assertTrue(any("does not match the reviewed commit" in error for error in validate.check_task_folder(self.task_dir)))

    def test_unknown_checks_result_is_reported(self):
        self.replace_in_task_md("checks: NOT RUN", "checks: GREEN")
        self.assertTrue(any("unknown checks" in error for error in validate.check_task_folder(self.task_dir)))

    def test_task_without_candidate_keys_is_valid(self):
        self.replace_in_task_md("candidate: 8b1e4d7a0c3f6b9e2d5a8c1f4b7e0d3a6c9f2b5e\n", "")
        self.replace_in_task_md("checks: NOT RUN\n", "")
        self.assertEqual(validate.check_task_folder(self.task_dir), [])

    def test_plan_review_mismatch_is_reported(self):
        self.replace_in_task_md("plan_review: PASS WITH ISSUES", "plan_review: PASS")
        self.assertTrue(any("does not match 04-plan-review.md" in error for error in validate.check_task_folder(self.task_dir)))

    def test_done_task_needs_plan_review(self):
        (self.task_dir / "04-plan-review.md").unlink()
        self.assertTrue(any("04-plan-review.md is missing" in error for error in validate.check_task_folder(self.task_dir)))

    def test_malformed_plan_approval_is_reported(self):
        self.replace_in_task_md('plan_approval: "Ola Nowak, 2026-10-14"', "plan_approval: yes")
        self.assertTrue(any("plan_approval must be" in error for error in validate.check_task_folder(self.task_dir)))

    def test_merge_approval_needs_a_full_sha(self):
        self.replace_in_task_md("8b1e4d7a0c3f6b9e2d5a8c1f4b7e0d3a6c9f2b5e, Ola", "8b1e4d7, Ola")
        self.assertTrue(any("merge_approval must be" in error for error in validate.check_task_folder(self.task_dir)))

    def test_merge_approval_for_another_commit_is_reported(self):
        self.replace_in_task_md('merge_approval: "8b1e4d7a0c3f6b9e2d5a8c1f4b7e0d3a6c9f2b5e', 'merge_approval: "' + "1" * 40)
        self.assertTrue(any("not the candidate" in error for error in validate.check_task_folder(self.task_dir)))

    def test_merge_approval_without_plan_approval_is_reported(self):
        self.replace_in_task_md('plan_approval: "Ola Nowak, 2026-10-14"', "plan_approval: null")
        self.assertTrue(any("plan was never approved" in error for error in validate.check_task_folder(self.task_dir)))

    def test_folder_from_before_plan_review_is_valid(self):
        (self.task_dir / "04-plan-review.md").unlink()
        for line in ("plan_review: PASS WITH ISSUES\n", 'plan_approval: "Ola Nowak, 2026-10-14"\n', 'merge_approval: "8b1e4d7a0c3f6b9e2d5a8c1f4b7e0d3a6c9f2b5e, Ola Nowak, 2026-10-21"\n'):
            self.replace_in_task_md(line, "")
        self.assertEqual(validate.check_task_folder(self.task_dir), [])

    def test_implemented_status_is_known(self):
        self.replace_in_task_md("status: done", "status: implemented")
        self.assertFalse(any("unknown status" in error for error in validate.check_task_folder(self.task_dir)))

    def test_run_and_implement_skills_are_registered(self):
        for name in ("sdd-implement", "sdd-run"):
            self.assertIn(name, SKILLS)
        self.assertIn("implement", SKILLS["sdd"]["stages"])
        self.assertIn("run", SKILLS["sdd"]["stages"])

    def test_bad_convention_candidate_id_is_reported(self):
        review = self.task_dir / "05-code-review.md"
        review.write_text(review.read_text(encoding="utf-8").replace("| K-1 |", "| C-9 |"), encoding="utf-8")
        self.assertTrue(any("is not K-<number>" in error for error in validate.check_task_folder(self.task_dir)))

    def test_conventions_skill_is_registered(self):
        self.assertIn("sdd-conventions", SKILLS)
        self.assertIn("conventions", SKILLS["sdd"]["stages"])
        self.assertIn("conventions", SKILLS["sdd-run"]["stages"])

    def test_done_manifest_needs_ui_test_scenarios(self):
        done = self.task_dir / "06-implementation-done.md"
        done.write_text(done.read_text(encoding="utf-8").replace("## UI Test Scenarios", "## Scenarios"), encoding="utf-8")
        self.assertTrue(any("UI Test Scenarios" in error for error in validate.check_task_folder(self.task_dir)))

    def test_done_task_needs_every_artifact(self):
        (self.task_dir / "05-code-review.md").unlink()
        self.assertTrue(any("05-code-review.md is missing" in error for error in validate.check_task_folder(self.task_dir)))

    def split_into_parts(self, second_result="PASS"):
        plan = self.task_dir / "04-implementation-plan.md"
        review = self.task_dir / "05-code-review.md"
        plan.rename(self.task_dir / "04-implementation-plan-a.md")
        (self.task_dir / "04-implementation-plan-b.md").write_text("# Plan b\n", encoding="utf-8")
        review.rename(self.task_dir / "05-code-review-a.md")
        (self.task_dir / "05-code-review-b.md").write_text(f"- Overall result: {second_result}\n", encoding="utf-8")
        self.replace_in_task_md("parts: []", "parts: [a, b]")

    def test_split_task_is_valid(self):
        self.split_into_parts()
        self.assertEqual(validate.check_task_folder(self.task_dir), [])

    def test_split_task_takes_the_weakest_code_review(self):
        self.split_into_parts(second_result="FAIL")
        self.assertTrue(any("code_review 'PASS WITH ISSUES' does not match" in error for error in validate.check_task_folder(self.task_dir)))

    def test_split_part_without_review_is_reported(self):
        self.split_into_parts()
        (self.task_dir / "05-code-review-b.md").unlink()
        self.assertTrue(any("part b has a plan but no code review" in error for error in validate.check_task_folder(self.task_dir)))

    def test_unsuffixed_file_next_to_parts_is_reported(self):
        self.split_into_parts()
        (self.task_dir / "04-implementation-plan.md").write_text("# Plan\n", encoding="utf-8")
        self.assertTrue(any("sits next to part files" in error for error in validate.check_task_folder(self.task_dir)))

    def test_declared_parts_must_match_files(self):
        self.split_into_parts()
        self.replace_in_task_md("parts: [a, b]", "parts: [a, b, c]")
        self.assertTrue(any("do not match the plan files" in error for error in validate.check_task_folder(self.task_dir)))


class StagesTest(unittest.TestCase):
    def test_project_specific_terms_are_reported(self):
        workdir = Path(tempfile.mkdtemp())
        try:
            (workdir / "stages").mkdir()
            (workdir / "stages" / "spec.md").write_text("Write to docs/tasks/x\n", encoding="utf-8")
            self.assertTrue(validate.check_stages(workdir))
        finally:
            shutil.rmtree(workdir, ignore_errors=True)

    def test_shared_stages_are_project_neutral(self):
        self.assertEqual(validate.check_stages(SHARED), [])


if __name__ == "__main__":
    unittest.main()


class ConventionsTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        shutil.copy(ROOT / "examples" / "conventions.md", self.dir / "conventions.md")
        shutil.copy(ROOT / "examples" / "conventions-log.md", self.dir / "conventions-log.md")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def edit(self, name, old, new):
        path = self.dir / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def errors(self):
        return validate.check_conventions(self.dir / "conventions.md", self.dir / "conventions-log.md")

    def test_example_is_valid(self):
        self.assertEqual(self.errors(), [])

    def test_reused_rule_number_is_reported(self):
        self.edit("conventions.md", "### C-5:", "### C-4:")
        self.assertTrue(any("used twice: C-4" in error for error in self.errors()))

    def test_unknown_severity_is_reported(self):
        self.edit("conventions.md", "- Severity: issue", "- Severity: nice to have")
        self.assertTrue(any("needs '- Severity" in error for error in self.errors()))

    def test_retired_rule_needs_date_and_reason(self):
        self.edit("conventions.md", "- Status: active", "- Status: retired")
        self.assertTrue(any("needs '- Status" in error for error in self.errors()))
        self.edit("conventions.md", "- Status: retired", "- Status: retired (2026-11-02: replaced by C-6)")
        self.assertEqual(self.errors(), [])

    def test_log_must_point_at_an_existing_rule(self):
        self.edit("conventions-log.md", "| accepted | C-5 |", "| accepted | C-9 |")
        self.assertTrue(any("C-9 is not a rule" in error for error in self.errors()))

    def test_log_candidate_needs_task_and_number(self):
        self.edit("conventions-log.md", "| PROJ-12 K-1 |", "| K-1 |")
        self.assertTrue(any("is not '<TASK-ID> K-<number>'" in error for error in self.errors()))

    def test_file_without_rules_is_reported(self):
        path = self.dir / "conventions.md"
        path.write_text(path.read_text(encoding="utf-8").split("## Rules")[0], encoding="utf-8")
        self.assertTrue(any("no '## Rules' section" in error for error in self.errors()))


class VersionTest(unittest.TestCase):
    def setUp(self):
        self.shared = Path(tempfile.mkdtemp()) / "shared"
        shutil.copytree(SHARED, self.shared)

    def tearDown(self):
        shutil.rmtree(self.shared.parent, ignore_errors=True)

    def edit(self, rel, old, new):
        path = self.shared / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_versions_agree(self):
        self.assertEqual(validate.check_versions(self.shared), [])

    def test_core_version_must_match_the_manifest(self):
        self.edit("core.md", "standev-sdd **0.3**", "standev-sdd **0.2**")
        self.assertTrue(any("core.md" in error for error in validate.check_versions(self.shared)))

    def test_config_template_version_must_match(self):
        self.edit("templates/config.yml", "sdd_version: 0.3", "sdd_version: 0.2")
        self.assertTrue(any("config.yml" in error for error in validate.check_versions(self.shared)))

    def test_update_stage_needs_a_row_for_this_version(self):
        self.edit("stages/update.md", "| 0.3 |", "| 0.2 |")
        self.assertTrue(any("update.md" in error for error in validate.check_versions(self.shared)))

    def test_update_skill_is_registered(self):
        self.assertIn("sdd-update", SKILLS)
        self.assertIn("update", SKILLS["sdd-init"]["stages"])
        self.assertIn("update", SKILLS["sdd"]["stages"])
