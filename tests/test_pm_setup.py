"""Run from the repository root: python3 -m unittest discover tests"""
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SETUP = REPO / "skills" / "orca-pm-setup"
SCRIPT = SETUP / "scripts" / "pm_setup.py"
SKILLS = ["handoff-brief", "research-experiment", "legacy-audit"]

FRESH = """# Teapot Lead

Looks after the teapot catalogue.

## How I work

- Where I look: the teapot repository.

## Never

- Change anything until my owner says I can. I start by reading and reporting only.
"""
OWN = """# 茶壺負責人

負責茶壺目錄的進度。

## How I work

- 每週五整理一次摘要。
- 路徑寫成 `C:\\teapots\\_new`。

## Never

- 不要寄信給供應商。

```
## Never 範例
```

- 不要碰 `prices.csv`。

## Notes

- 茶壺有三種顏色。
"""


def role_text(role, lang, **values):
    text = (SETUP / "assets" / "roles" / f"{role}.{lang}.md").read_text(encoding="utf-8").strip("\n")
    for key, value in values.items():
        text = text.replace(f"[{key}]", value)
    return text


def rich_text_paste(text):
    """The damage seen in real bots: escaped marks, `# #`, a blank line after every line."""
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.startswith("# "):
            line = "# " + line
        line = re.sub(r"^(#{2,}|-|```)", lambda m: "".join("\\" + c for c in m[1]) if m[1] == "```" else "\\" + m[1], line)
        line = re.sub(r"^(\d+)\.", r"\1\\.", line)
        out += [line.replace("-*", r"-\*"), ""]
    return "\n".join(out)


class BotCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="orca pm kit test ")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.bot = self.base / "bots" / "teapot bot"
        self.home = self.base / "home"
        self.repo = self.base / "my repos" / "teapots"
        for folder in (self.bot / "skills", self.bot / ".claude", self.home, self.repo):
            folder.mkdir(parents=True)
        (self.bot / ".claude" / "skills").symlink_to(self.bot / "skills")
        (self.bot / "bot.json").write_text('{"name": "teapot"}\n')
        (self.bot / "AGENTS.md").write_text("managed\n")
        self.soul(FRESH)

    def soul(self, text):
        (self.bot / "SOUL.md").write_bytes(text.encode("utf-8"))

    def soul_now(self):
        return (self.bot / "SOUL.md").read_bytes().decode("utf-8")

    def run_script(self, *args, cwd=None, code=0):
        env = {**os.environ, "HOME": str(self.home), "TMPDIR": str(self.base)}
        done = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd or self.bot, env=env,
                              capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def plan(self, *args, role="project-pm", code=0, cwd=None):
        values = ["--set", "PROJECT_NAME=Teapots", "--set", f"REPOSITORY_PATH={self.repo}"]
        if role == "incubator-pm":
            values = ["--set", f"IDEAS_PATH={self.repo}"]
        return self.run_script("plan", "--role", role, *values, *args, code=code, cwd=cwd)

    def apply(self, planned, code=0):
        return self.run_script("apply", re.search(r"^PLAN (.+)$", planned, re.M)[1], code=code)

    def snapshot(self):
        return {str(p.relative_to(self.bot)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(self.bot.rglob("*")) if p.is_file()}

    def skill(self, name):
        return self.bot / "skills" / name / "SKILL.md"

    def add_skills(self, lang="zh-TW", names=SKILLS):
        for name in names:
            self.skill(name).parent.mkdir()
            self.skill(name).write_bytes((SETUP / "assets" / "skills" / f"{name}.{lang}.md").read_bytes())


class Setup(BotCase):
    def test_fresh_bot(self):
        planned = self.plan()
        self.assertIn("Never section: unchanged", planned)
        self.assertIn("CHECK: OK", self.apply(planned))
        self.assertTrue(self.soul_now().startswith(FRESH))
        self.assertIn(role_text("project-pm", "zh-TW", PROJECT_NAME="Teapots", REPOSITORY_PATH=str(self.repo)), self.soul_now())
        for name in SKILLS:
            self.assertEqual(self.skill(name).read_bytes(), (REPO / "skills" / name / "SKILL.md").read_bytes())
        self.assertEqual((self.bot / "AGENTS.md").read_text(), "managed\n")
        self.assertEqual((self.bot / "bot.json").read_text(), '{"name": "teapot"}\n')

    def test_plan_without_apply_writes_nothing(self):
        before = self.snapshot()
        self.plan()
        self.assertEqual(self.snapshot(), before)

    def test_own_text_is_kept_byte_for_byte_and_backed_up(self):
        self.soul(OWN)
        self.apply(self.plan())
        self.assertTrue(self.soul_now().startswith(OWN))
        backups = list((self.bot / "backups").rglob("SOUL.md"))
        self.assertEqual([b.read_text(encoding="utf-8") for b in backups], [OWN])
        self.assertRegex(str(backups[0]), r"\d{4}-\d\d-\d\d-\d{6}")

    def test_second_run_changes_nothing(self):
        self.apply(self.plan())
        before = self.snapshot()
        self.assertIn("NOTHING TO CHANGE", self.plan())
        self.assertIn("NOTHING TO CHANGE", self.run_script("plan"))
        self.assertEqual(self.snapshot(), before)

    def test_english(self):
        self.apply(self.plan("--lang", "en"))
        self.assertIn("# Role: Project PM\n", self.soul_now())
        for name in SKILLS:
            self.assertEqual(self.skill(name).read_bytes(), (REPO / "skills" / name / "SKILL.en.md").read_bytes())
        self.assertIn("NOTHING TO CHANGE", self.run_script("plan"))

    def test_incubator(self):
        self.apply(self.plan(role="incubator-pm"))
        self.assertIn(f"{self.repo}/\n├── IDEAS.md", self.soul_now())
        self.assertEqual([p.name for p in (self.bot / "skills").iterdir()], ["handoff-brief"])

    def test_changed_value(self):
        self.apply(self.plan())
        other = self.repo.parent / "other"
        other.mkdir()
        self.apply(self.run_script("plan", "--set", f"REPOSITORY_PATH={other}"))
        self.assertIn(f"Repository: {other}\n", self.soul_now())
        self.assertNotIn(f"Repository: {self.repo}\n", self.soul_now())
        self.assertEqual(self.soul_now().count("# Role:"), 1)

    def test_role_change(self):
        self.apply(self.plan(role="incubator-pm"))
        planned = self.plan()
        self.assertIn("replaces the incubator-pm role with project-pm", planned)
        self.apply(planned)
        self.assertNotIn("孵化 PM（Incubator PM）", self.soul_now())
        self.assertTrue(self.soul_now().startswith(FRESH))

    def test_crlf(self):
        self.soul(FRESH.replace("\n", "\r\n"))
        self.apply(self.plan())
        self.assertTrue(self.soul_now().startswith(FRESH.replace("\n", "\r\n")))
        self.assertNotRegex(self.soul_now(), r"[^\r]\n")
        self.assertIn("NOTHING TO CHANGE", self.run_script("plan"))

    def test_missing_values_are_asked_for(self):
        self.assertIn("Ask the owner for: PROJECT_NAME, REPOSITORY_PATH", self.run_script("plan", "--role", "project-pm", code=2))


class Pasted(BotCase):
    def paste(self, text=None, never_last=True):
        text = text or role_text("project-pm", "zh-TW", PROJECT_NAME="Teapots", REPOSITORY_PATH="/srv/tea pots")
        head, never = FRESH.split("## Never")
        self.soul(head + rich_text_paste(text) + "\n## Never" + never)

    def test_check_reports_damage(self):
        self.paste()
        before = self.snapshot()
        out = self.run_script("check", code=1)
        self.assertIn("escaped Markdown in the role text", out)
        self.assertEqual(out.count("missing skill:"), 3)
        self.assertIn("REPOSITORY_PATH = /srv/tea pots", out)
        self.assertEqual(self.snapshot(), before)

    def test_repair_uses_the_values_already_there(self):
        for lang in ("zh-TW", "en"):
            with self.subTest(lang):
                clean = role_text("project-pm", lang, PROJECT_NAME="Tea_pots", REPOSITORY_PATH="/srv/tea pots")
                self.paste(clean)
                self.assertIn("CHECK: OK", self.apply(self.run_script("plan", "--skill", "handoff-brief=replace",
                              "--skill", "research-experiment=replace", "--skill", "legacy-audit=replace")))
                head, never = FRESH.split("## Never")
                self.assertTrue(self.soul_now().startswith(head))
                self.assertIn(clean, self.soul_now())
                self.assertTrue(self.soul_now().endswith("## Never" + never))

    def test_pasted_incubator(self):
        self.paste(role_text("incubator-pm", "en", IDEAS_PATH="/srv/ideas"))
        self.apply(self.run_script("plan"))
        self.assertIn(role_text("incubator-pm", "en", IDEAS_PATH="/srv/ideas"), self.soul_now())

    def test_leftover_placeholder(self):
        self.paste(role_text("project-pm", "zh-TW", PROJECT_NAME="Teapots"))
        self.assertIn("placeholder not filled in: [REPOSITORY_PATH]", self.run_script("check", code=1))
        self.assertIn("Ask the owner for: REPOSITORY_PATH", self.run_script("plan", code=2))
        self.assertIn("CHECK: OK", self.apply(self.run_script("plan", "--set", f"REPOSITORY_PATH={self.repo}")))

    def test_edited_paste_needs_a_decision(self):
        kit_line = "- 本專案預設同時 1 個 Worker，最多 2 個，而且不能修改同一個檔案。"
        own_line = "- 本專案同時最多 3 個 Worker。"
        self.paste(role_text("project-pm", "zh-TW", PROJECT_NAME="T", REPOSITORY_PATH="/srv/t").replace(kit_line, own_line))
        before = self.snapshot()
        out = self.run_script("plan", code=1)
        self.assertIn("only in SOUL.md: " + own_line, out)
        self.assertIn("only in the kit: " + kit_line, out)
        self.assertEqual(self.snapshot(), before)
        self.apply(self.run_script("plan", "--edits", "keep"))
        self.assertIn(own_line + "\n", self.soul_now())
        self.assertNotIn(kit_line, self.soul_now())
        self.assertIn("\n| 要回答的問題 | 模式 | 使用 |\n|---|---|---|\n", self.soul_now())
        self.assertIn("NOTHING TO CHANGE", self.run_script("plan", "--edits", "keep"))
        self.apply(self.run_script("plan", "--edits", "replace"))
        self.assertIn(kit_line, self.soul_now())

    def test_edit_after_setup_needs_a_decision(self):
        self.apply(self.plan())
        self.soul(self.soul_now().replace("- 壞消息先講。", "- 好消息也要講。\n- 壞消息先講。"))
        self.assertIn("only in SOUL.md: - 好消息也要講。", self.plan(code=1))
        self.assertIn("CHECK: OK", self.run_script("check"))

    def test_two_roles_stop(self):
        self.soul(FRESH + "\n# Role: Project PM\n\n# Role: Incubator PM\n")
        self.assertIn("more than one PM role", self.plan(code=2))

    def test_other_role_text_is_pointed_out(self):
        self.soul(FRESH.replace("Looks after", "# Role: Technical Project Manager Looks after"))
        self.apply(self.plan())
        self.assertIn("another role description outside", self.run_script("check"))


class Skills(BotCase):
    def test_missing_skill_only(self):
        self.apply(self.plan())
        self.skill("handoff-brief").unlink()
        self.assertIn("missing skill: skills/handoff-brief/SKILL.md", self.run_script("check", code=1))
        planned = self.run_script("plan")
        self.assertNotIn("change SOUL.md", planned)
        self.assertIn("backup: not needed", self.apply(planned))

    def test_differing_skill_is_never_overwritten_silently(self):
        self.add_skills(names=["handoff-brief"])
        self.skill("handoff-brief").write_text("---\nname: handoff-brief\ndescription: mine\n---\nmine\n")
        before = self.snapshot()
        self.assertIn("DECISION NEEDED: skills/handoff-brief/SKILL.md", self.plan(code=1))
        self.assertEqual(self.snapshot(), before)
        self.assertIn("differs from the kit", self.apply(self.plan("--skill", "handoff-brief=keep")))
        self.assertIn("mine", self.skill("handoff-brief").read_text())
        self.apply(self.plan("--skill", "handoff-brief=replace"))
        self.assertNotIn("mine", self.skill("handoff-brief").read_text(encoding="utf-8"))
        self.assertTrue(any("mine" in p.read_text(encoding="utf-8") for p in (self.bot / "backups").rglob("handoff-brief/SKILL.md")))

    def test_global_copy_is_pointed_out(self):
        (self.home / ".claude" / "skills" / "handoff-brief").mkdir(parents=True)
        self.assertIn("Claude Code uses it instead", self.apply(self.plan()))


class Safety(BotCase):
    def plan_dir(self, planned):
        return Path(re.search(r"^PLAN (.+)$", planned, re.M)[1])

    def test_not_a_bot_folder(self):
        for command in (["check"], ["plan", "--role", "project-pm"]):
            self.assertIn("not an Orca bot folder", self.run_script(*command, cwd=self.repo, code=2))

    def test_outside_orca_three_skills_only(self):
        planned = self.run_script("plan", "--skills-only", "--lang", "en", cwd=self.repo)
        self.assertEqual(list(self.repo.iterdir()), [])
        self.run_script("apply", str(self.plan_dir(planned)), cwd=self.repo)
        self.assertEqual(sorted(p.name for p in (self.repo / ".claude" / "skills").iterdir()), sorted(SKILLS))
        self.assertIn("NOTHING TO CHANGE", self.run_script("plan", "--skills-only", "--lang", "en", cwd=self.repo))

    def test_plan_belongs_to_one_folder(self):
        folder = self.plan_dir(self.plan())
        self.assertIn("not for the current folder", self.run_script("apply", str(folder), cwd=self.repo, code=2))

    def test_file_changed_after_plan(self):
        planned = self.plan()
        self.soul(FRESH + "\nnew line\n")
        self.assertIn("changed after the plan", self.apply(planned, code=2))
        self.assertEqual(self.soul_now(), FRESH + "\nnew line\n")

    def test_edited_plan_must_be_shown_again(self):
        planned = self.plan()
        soul = self.plan_dir(planned) / "files" / "SOUL.md"
        soul.write_text(soul.read_text(encoding="utf-8").replace("the teapot repository", "two repositories"), encoding="utf-8")
        self.assertIn("edited after it was shown", self.apply(planned, code=2))
        self.assertIn("CHANGED", self.run_script("show", str(self.plan_dir(planned))))
        self.apply(planned)
        self.assertIn("two repositories", self.soul_now())

    def test_never_section_cannot_change(self):
        planned = self.plan()
        soul = self.plan_dir(planned) / "files" / "SOUL.md"
        soul.write_text(soul.read_text(encoding="utf-8").replace("- Change anything", "- Change some things"), encoding="utf-8")
        self.assertIn("changes the `## Never` section", self.run_script("show", str(self.plan_dir(planned)), code=2))
        self.apply(planned, code=2)
        self.assertEqual(self.soul_now(), FRESH)

    def test_links_leading_outside_are_refused(self):
        outside = self.base / "another bot"
        outside.mkdir()
        (self.bot / "skills" / "handoff-brief").symlink_to(outside)
        self.assertIn("leads outside", self.plan(code=2))
        self.assertEqual(list(outside.iterdir()), [])


class Bundle(unittest.TestCase):
    def test_bundled_skills_match_the_standalone_ones(self):
        for name in SKILLS:
            for lang, file in (("zh-TW", "SKILL.md"), ("en", "SKILL.en.md")):
                self.assertEqual((REPO / "skills" / name / file).read_bytes(),
                                 (SETUP / "assets" / "skills" / f"{name}.{lang}.md").read_bytes())

    def test_one_skill_per_name(self):
        names = [re.search(r"^name: (.+)$", p.read_text(encoding="utf-8"), re.M)[1] for p in REPO.glob("skills/**/SKILL.md")]
        self.assertEqual(sorted(names), sorted(SKILLS + ["orca-pm-setup"]))


class Pages(unittest.TestCase):
    FOLDER = SETUP / "assets" / "pages"
    NAMES = ["orca-intro.html", "orca-usage.html"]
    CV = "https://minkuanishere.github.io/min-kuan-cv/"

    def setUp(self):
        self.pages = {name: (self.FOLDER / name).read_text(encoding="utf-8") for name in self.NAMES}

    def views(self, name):
        chinese, english = self.pages[name].split('<div id="en" lang="en"')
        return {"zh": chinese[chinese.index('<div id="zh" lang="zh-Hant"'):], "en": english}

    def test_both_languages_have_the_same_sections_and_links_to_them(self):
        for name in self.NAMES:
            found = {}
            for lang, view in self.views(name).items():
                found[lang] = re.findall(r'<section id="([^"]+)"', view)
                places = re.search(r'<nav class="places".*?</nav>', view, re.S)[0]
                self.assertEqual(re.findall(r'href="#([^"]+)"', places), found[lang], name)
            self.assertEqual(len(found["zh"]), 6, name)
            self.assertEqual(found["en"], ["en-" + section for section in found["zh"]], name)

    def test_nothing_is_loaded_from_outside(self):
        for page in self.pages.values():
            loaded = re.findall(r'<(?:link|script|img|iframe|source)\b[^>]*?(?:href|src)="([^"]+)"', page)
            self.assertEqual({file for file in loaded if not (self.FOLDER / file).is_file()}, {"data:,"})
        for file in ("pages.css", "pages.js"):
            self.assertNotRegex((self.FOLDER / file).read_text(encoding="utf-8"), r"@import|url\(|fetch\(|XMLHttpRequest|https?:")

    def test_links_resolve_and_keep_the_language(self):
        repo = "https://github.com/MinKuanIsHere/orca-pm-kit"
        for name in self.NAMES:
            for lang, view in self.views(name).items():
                for link in re.findall(r'<a [^>]*?href="([^"]+)"', view):
                    file, _, target = link.partition("#")
                    if link.startswith(repo):
                        self.assertTrue((REPO / re.sub(r"^/?((blob|tree)/main/)?", "", link[len(repo):])).exists(), link)
                    elif file in self.NAMES:
                        self.assertEqual(target, "en" if lang == "en" else "", link)
                    elif not link.startswith("https://"):
                        self.assertEqual(file, "")
                        self.assertIn(f' id="{target}"', self.pages[name])

    def test_prompts_match_their_sources_in_both_languages(self):
        for lang, view in self.views("orca-usage.html").items():
            suffix = {"zh": "zh-TW", "en": "en"}[lang]
            wanted = [f"roles/{role}.{suffix}.md" for role in ("project-pm", "incubator-pm")]
            wanted += [f"skills/{skill}.{suffix}.md" for skill in SKILLS]
            self.assertEqual(re.findall(r'data-source="([^"]+)"', view), wanted)
        run = subprocess.run([sys.executable, REPO / "tools" / "sync_prompts.py", "--check"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("10 prompts", run.stdout)

    def test_author_line(self):
        for name in self.NAMES:
            for lang, author in (("zh", "陳旻寬 Min-Kuan Chen"), ("en", "Min-Kuan Chen")):
                footer = re.search(r"<footer>.*?</footer>", self.views(name)[lang], re.S)[0]
                self.assertIn(f'<a href="{self.CV}">{author}</a>', footer)
                self.assertIn("MIT License", footer)
        for file in ("README.md", "README.zh-TW.md"):
            self.assertIn(self.CV, (REPO / file).read_text(encoding="utf-8").splitlines()[-1])

    def test_skill_and_readmes_point_to_both_pages(self):
        base = "https://minkuanishere.github.io/orca-pm-kit/skills/orca-pm-setup/assets/pages/"
        for file, hashes in ((SETUP / "SKILL.md", ("", "#en")), (REPO / "README.md", ("#en",)), (REPO / "README.zh-TW.md", ("",))):
            text = file.read_text(encoding="utf-8")
            for name in self.NAMES:
                for end in hashes:
                    self.assertRegex(text, re.escape(base + name + end) + r"(?![#\w])", file.name)


if __name__ == "__main__":
    unittest.main()
