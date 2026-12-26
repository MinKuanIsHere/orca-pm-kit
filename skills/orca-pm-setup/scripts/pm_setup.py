#!/usr/bin/env python3
"""Check, plan and apply an orca-pm-kit setup in the current folder.

  check   report problems, change nothing
  plan    build the merged files in a temporary folder and print the diff
  show    print the diff again after the planned SOUL.md was edited
  apply   back up, write exactly what was last shown, then check

Exit codes: 0 fine, 1 problems found or a decision is needed, 2 cannot run.
"""
import argparse
import difflib
import hashlib
import json
import re
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ROLE_SKILLS = {
    "project-pm": ["handoff-brief", "research-experiment", "legacy-audit"],
    "incubator-pm": ["handoff-brief"],
}
KIT_SKILLS = ROLE_SKILLS["project-pm"]
LANGS = ["zh-TW", "en"]
PLACEHOLDER = re.compile(r"\[(PROJECT_NAME|REPOSITORY_PATH|IDEAS_PATH)\]")
START = re.compile(r"<!-- orca-pm-kit (\S+) (\S+) sha256:(\w+) -->")
END = "<!-- /orca-pm-kit -->"
ESCAPED = re.compile(r"\s*(\\(#|[-*+>|]|`{1,3})|\d+\\\.|#+\s+#+\s)")
FOREIGN_ROLE = re.compile(r"#\s*Role\s*[:：]")


class SetupError(Exception):
    pass


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read(path):
    return path.read_bytes().decode("utf-8")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def template(role, lang):
    return read(ASSETS / "roles" / f"{role}.{lang}.md").strip("\n")


def kit_skill(name, lang):
    return read(ASSETS / "skills" / f"{name}.{lang}.md")


def fill(text, values):
    return PLACEHOLDER.sub(lambda m: values.get(m[1], m[0]), text)


def unescape(line):
    """Undo what a rich-text paste does to one Markdown line."""
    line = re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", line.rstrip())
    return re.sub(r"^#+\s+(?=#+\s)", "", line)


def norm(line):
    line = re.sub(r"\s*\|\s*", "|", unescape(line).strip())
    return "|-|" if re.fullmatch(r"\|[-:|\s]+\|", line) else line


def role_titles():
    return {norm(template(r, l).splitlines()[0]): (r, l) for r in ROLE_SKILLS for l in LANGS}


class Block:
    """The kit's role text inside a SOUL.md; lines[begin:end] of the file."""

    def __init__(self, text):
        self.lines = text.splitlines(keepends=True)
        self.role = self.lang = None
        self.begin = self.end = len(self.lines)
        self.marked = self.edited = False
        self.body, self.values = [], {}
        self._find()

    def _find(self):
        starts = [i for i, l in enumerate(self.lines) if START.fullmatch(l.strip())]
        ends = [i for i, l in enumerate(self.lines) if l.strip() == END]
        titles = role_titles()
        heads = [i for i, l in enumerate(self.lines) if norm(l) in titles]
        if len(heads) > 1:
            where = ", ".join(str(i + 1) for i in heads)
            raise SetupError(f"SOUL.md holds more than one PM role (lines {where}). Ask the owner which one stays.")
        if starts or ends:
            if len(starts) != 1 or len(ends) != 1 or starts[0] > ends[0]:
                raise SetupError("The orca-pm-kit marker comments in SOUL.md are damaged. Ask the owner before repairing them.")
            self.marked = True
            self.begin, self.end = starts[0], ends[0] + 1
            self.role, self.lang, sha = START.fullmatch(self.lines[self.begin].strip()).groups()
            if self.role not in ROLE_SKILLS or self.lang not in LANGS:
                raise SetupError(f"Unknown role in the orca-pm-kit marker: {self.role} {self.lang}")
            self.body = [l.rstrip("\r\n") for l in self.lines[self.begin + 1:self.end - 1]]
            self.edited = digest("\n".join(self.body))[:12] != sha
        elif heads:
            self.begin = heads[0]
            self.role, self.lang = titles[norm(self.lines[self.begin])]
            known = {norm(l) for l in template(self.role, self.lang).splitlines()} - {"", "```"}
            self.end = self.begin + 1
            for i in range(self.begin + 1, len(self.lines)):
                if norm(self.lines[i]) == "## Never":
                    break
                if norm(self.lines[i]) in known:
                    self.end = i + 1
            self.body = [l.rstrip("\r\n") for l in self.lines[self.begin:self.end]]
        if self.role:
            self._read_values()
            if not self.marked:
                self.edited = any(self.differences())

    def _read_values(self):
        for raw in template(self.role, self.lang).splitlines():
            match = PLACEHOLDER.search(raw)
            if not match or raw.startswith("["):
                continue
            prefix = raw[:match.start()]
            for line in self.body:
                line = line.strip() if self.marked else unescape(line).strip()
                value = line[len(prefix):].strip()
                if line.startswith(prefix.strip()) and value and not PLACEHOLDER.search(value):
                    self.values.setdefault(match[1], value)

    def _compare(self):
        kit = template(self.role, self.lang).splitlines()
        kit_at = [i for i, l in enumerate(kit) if l.strip()]
        own = [l for l in self.body if l.strip()]
        kit_norm = [norm(fill(kit[i], self.values)) for i in kit_at]
        own_norm = [norm(fill(unescape(l), self.values)) for l in own]
        return kit, kit_at, own, difflib.SequenceMatcher(None, kit_norm, own_norm, autojunk=False).get_opcodes()

    def differences(self):
        kit, kit_at, own, ops = self._compare()
        only_own = [unescape(l) for op, _, _, a, b in ops if op != "equal" for l in own[a:b]]
        only_kit = [kit[i] for op, a, b, _, _ in ops if op != "equal" for i in kit_at[a:b]]
        return only_own, only_kit

    def kept_body(self, values):
        """The owner's edited wording on the kit's undamaged layout."""
        kit, kit_at, own, ops = self._compare()
        out = []
        for op, a, b, c, d in ops:
            if op == "equal":
                for n in range(a, b):
                    first = kit_at[n - 1] + 1 if n else 0
                    out += kit[first:kit_at[n] + 1]
            else:
                out += [l if self.marked else unescape(l) for l in own[c:d]]
        return fill("\n".join(out), values)

    def outside(self):
        return "".join(self.lines[:self.begin]), "".join(self.lines[self.end:])


def wrap(role, lang, body, values):
    pristine = fill(template(role, lang), values)
    return f"<!-- orca-pm-kit {role} {lang} sha256:{digest(pristine)[:12]} -->\n{body}\n{END}\n"


def merge(text, block, new):
    newline = "\r\n" if "\r\n" in text else "\n"
    new = new.replace("\n", newline)
    before, after = block.outside()
    if block.role:
        return before + new + after
    gap = "" if not text else newline if text.endswith("\n") else newline * 2
    return text + gap + new


def never_section(text):
    """Every line of the `## Never` section, or None when there is none."""
    found, fenced, inside = [], False, False
    for line in "".join(Block(text).outside()).splitlines():
        plain = unescape(line).strip()
        if plain.startswith("```"):
            fenced = not fenced
        if not fenced and re.match(r"#{1,2}\s", plain):
            inside = plain == "## Never"
        if inside:
            found.append(line)
    return "\n".join(found).rstrip() or None


def find_root(need_bot):
    root = Path.cwd().resolve()
    if need_bot and not ((root / "bot.json").is_file() and (root / "SOUL.md").is_file()):
        raise SetupError(f"{root} is not an Orca bot folder (it needs bot.json and SOUL.md).")
    return root


def safe_target(root, relative):
    path = root / relative
    if path.is_symlink() or root not in path.resolve().parents:
        raise SetupError(f"{relative} is a link or leads outside {root}; not touching it.")
    return path


def check_skills(root, names, folder):
    problems, notes = [], []
    for name in names:
        path = root / folder / name / "SKILL.md"
        if not path.is_file() or not read(path).strip():
            problems.append(f"missing skill: {folder}/{name}/SKILL.md")
        elif read(path) not in [kit_skill(name, l) for l in LANGS]:
            notes.append(f"{folder}/{name}/SKILL.md differs from the kit's version")
        if (Path.home() / ".claude" / "skills" / name).exists():
            notes.append(f"~/.claude/skills/{name} exists; Claude Code uses it instead of this folder's copy")
    return problems, notes


def check(root):
    text = read(root / "SOUL.md")
    block = Block(text)
    problems, notes = [], []
    if not block.role:
        problems.append("SOUL.md has no PM role from this kit")
    else:
        notes.append(f"role: {block.role}, language: {block.lang}")
        notes += [f"{key} = {value}" for key, value in block.values.items()]
        if block.edited:
            notes.append("the role text differs from the kit's wording (edited, or from another version)")
        if not block.marked:
            notes.append("the role was pasted by hand (no kit markers)")
    for number, line in enumerate(text.splitlines(), 1):
        for match in PLACEHOLDER.finditer(unescape(line)):
            problems.append(f"SOUL.md:{number} placeholder not filled in: {match[0]}")
    escaped = [n for n, l in enumerate(text.splitlines()) if ESCAPED.match(l)]
    in_role = [n + 1 for n in escaped if block.begin <= n < block.end]
    in_own = [n + 1 for n in escaped if not block.begin <= n < block.end]
    if in_role:
        problems.append(f"escaped Markdown in the role text: {len(in_role)} lines, first at SOUL.md:{in_role[0]}")
    if in_own:
        notes.append(f"escaped Markdown in the owner's own text (left alone): lines {', '.join(map(str, in_own))}")
    for number, line in enumerate("".join(block.outside()).splitlines(), 1):
        if FOREIGN_ROLE.search(unescape(line)):
            notes.append(f"another role description outside the kit's text: {line.strip()[:70]}")
    named = [s for s in KIT_SKILLS if s in text or s in ROLE_SKILLS.get(block.role, [])]
    more_problems, more_notes = check_skills(root, named, "skills")
    return problems + more_problems, notes + more_notes


def report(problems, notes):
    print("CHECK: " + (f"{len(problems)} problem(s)" if problems else "OK"))
    for line in problems:
        print(f"  problem: {line}")
    for line in notes:
        print(f"  note: {line}")
    return 1 if problems else 0


def parse_pairs(items, allowed, option):
    pairs = {}
    for item in items:
        key, sep, value = item.partition("=")
        if not sep or key not in allowed:
            raise SetupError(f"{option} takes NAME=VALUE with NAME one of: {', '.join(allowed)}")
        pairs[key] = value.strip()
    return pairs


def plan_soul(root, args):
    """Return the merged SOUL.md, or None when a decision is missing."""
    text = read(safe_target(root, "SOUL.md"))
    block = Block(text)
    role = args.role or block.role
    if not role:
        raise SetupError("Say which role: --role project-pm or --role incubator-pm")
    lang = args.lang or block.lang or "zh-TW"
    given = parse_pairs(args.set, ["PROJECT_NAME", "REPOSITORY_PATH", "IDEAS_PATH"], "--set")
    values = {**block.values, **given}
    needed = list(dict.fromkeys(PLACEHOLDER.findall(template(role, lang))))
    missing = [k for k in needed if not values.get(k)]
    if missing:
        raise SetupError("Ask the owner for: " + ", ".join(missing))
    for key in needed:
        if re.search(r"[\r\n]|<!--|-->", values[key]) or PLACEHOLDER.search(values[key]):
            raise SetupError(f"{key} must be one line of plain text")
        if key.endswith("_PATH"):
            state = "exists" if Path(values[key]).expanduser().exists() else "does not exist"
            print(f"note: {key} {state} on this computer: {values[key]}")
    if block.role and block.role != role:
        print(f"note: this replaces the {block.role} role with {role}")
    body = fill(template(role, lang), values)
    if block.edited and "\n".join(block.body) != body:
        if not args.edits:
            own, kit = block.differences()
            print("DECISION NEEDED: the role text in SOUL.md is not the kit's wording.")
            for line in own:
                print(f"  only in SOUL.md: {line}")
            for line in kit:
                print(f"  only in the kit: {line}")
            print("Ask the owner, then add --edits keep (their wording stays) or --edits replace (kit wording).")
            return None
        if args.edits == "keep":
            if (block.role, block.lang) != (role, lang):
                raise SetupError("Edits cannot be kept when the role or language changes. Ask the owner.")
            body = block.kept_body(values)
    return merge(text, block, wrap(role, lang, body, values)), role, lang


def plan_skills(root, names, lang, folder, choices):
    files, blocked = {}, False
    for name in names:
        relative = f"{folder}/{name}/SKILL.md"
        path = safe_target(root, relative)
        new = kit_skill(name, lang)
        old = read(path) if path.is_file() else None
        if old == new or (old is not None and choices.get(name) == "keep"):
            continue
        if old is not None and old.strip() and choices.get(name) != "replace":
            blocked = True
            print(f"DECISION NEEDED: {relative} already exists and differs from the kit's {lang} version.")
            print(diff_text(relative, old, new))
            print(f"Ask the owner, then add --skill {name}=keep or --skill {name}=replace.")
            continue
        files[relative] = new
    return files, blocked


def diff_text(name, old, new):
    lines = difflib.unified_diff(old.splitlines(), new.splitlines(), f"now/{name}", f"planned/{name}", lineterm="")
    return "\n".join(lines)


def command_plan(args):
    root = find_root(need_bot=not args.skills_only)
    choices = parse_pairs(args.skill, KIT_SKILLS, "--skill")
    if set(choices.values()) - {"keep", "replace"}:
        raise SetupError("--skill takes NAME=keep or NAME=replace")
    files, blocked = {}, False
    if args.skills_only:
        names, lang, folder = KIT_SKILLS, args.lang or "zh-TW", args.skills_dir
    else:
        folder = "skills"
        result = plan_soul(root, args)
        blocked = result is None
        if blocked:
            role = args.role or Block(read(root / "SOUL.md")).role
            lang = args.lang or Block(read(root / "SOUL.md")).lang or "zh-TW"
        else:
            soul, role, lang = result
            if soul != read(root / "SOUL.md"):
                files["SOUL.md"] = soul
        names = ROLE_SKILLS[role]
    skill_files, skills_blocked = plan_skills(root, names, lang, folder, choices)
    if blocked or skills_blocked:
        print("No plan was made and nothing was written.")
        return 1
    files.update(skill_files)
    if not files:
        print("NOTHING TO CHANGE")
        return report(*(check_skills(root, names, folder) if args.skills_only else check(root)))
    folder_path = Path(tempfile.mkdtemp(prefix="orca-pm-plan-"))
    entries = {}
    for relative, new in files.items():
        write(folder_path / "files" / relative, new)
        path = root / relative
        entries[relative] = {"old": digest(read(path)) if path.is_file() else None}
    plan = {"root": str(root), "skills": names, "skills_dir": folder, "skills_only": args.skills_only, "files": entries}
    return show(folder_path, plan)


def show(folder, plan):
    root = Path(plan["root"])
    print(f"PLAN {folder}\nFolder: {root}")
    for relative, entry in plan["files"].items():
        new = read(folder / "files" / relative)
        path = root / relative
        state = "change" if path.is_file() else "create"
        print(f"  {state} {relative} ({len(new.splitlines())} lines)")
    for relative, entry in plan["files"].items():
        new = read(folder / "files" / relative)
        path = root / relative
        if path.is_file():
            old = read(path)
            print(diff_text(relative, old, new))
            if relative == "SOUL.md":
                validate_soul(old, new)
        entry["shown"] = digest(new)
    write(folder / "plan.json", json.dumps(plan, ensure_ascii=False, indent=2))
    print("Nothing has been written to the folder yet. Show this to the owner and wait for a yes, then run: apply " + str(folder))
    return 0


def validate_soul(old, new):
    if never_section(old) != never_section(new):
        raise SetupError("The planned SOUL.md changes the `## Never` section. That is not allowed; restore it.")
    before = [p.strip() for p in Block(old).outside()]
    after = [p.strip() for p in Block(new).outside()]
    same = "\n".join(before).strip() == "\n".join(after).strip()
    print("Never section: " + ("none found" if never_section(old) is None else "unchanged"))
    print("Owner's other text: " + ("unchanged" if same else "CHANGED, only right if the owner asked for it"))


def load_plan(folder):
    folder = Path(folder)
    if not (folder / "plan.json").is_file():
        raise SetupError(f"No plan in {folder}")
    plan = json.loads(read(folder / "plan.json"))
    if Path(plan["root"]) != Path.cwd().resolve():
        raise SetupError(f"This plan is for {plan['root']}, not for the current folder.")
    return folder, plan


def command_apply(args):
    folder, plan = load_plan(args.plan)
    root = find_root(need_bot=not plan["skills_only"])
    planned = {}
    for relative, entry in plan["files"].items():
        path = safe_target(root, relative)
        now = digest(read(path)) if path.is_file() else None
        if now != entry["old"]:
            raise SetupError(f"{relative} changed after the plan was shown. Plan again.")
        planned[relative] = read(folder / "files" / relative)
        if digest(planned[relative]) != entry["shown"]:
            raise SetupError("The plan was edited after it was shown. Run `show`, and ask the owner again.")
    if "SOUL.md" in planned:
        validate_soul(read(root / "SOUL.md"), planned["SOUL.md"])
    changed = [r for r, e in plan["files"].items() if e["old"]]
    stamp = datetime.now().strftime("%Y-%m-%d-%H%M%S-%f")
    backup = safe_target(root, f"backups/orca-pm-setup/{stamp}")
    for relative in changed:
        write(backup / relative, read(root / relative))
    try:
        for relative, new in planned.items():
            write(root / relative, new)
    except OSError as error:
        for relative in planned:
            if relative in changed:
                write(root / relative, read(backup / relative))
            else:
                (root / relative).unlink(missing_ok=True)
        raise SetupError(f"Writing failed and the old files were put back: {error}")
    for relative in planned:
        print(f"wrote {relative}")
    print(f"backup: {backup.relative_to(root)}" if changed else "backup: not needed, only new files")
    shutil.rmtree(folder)
    if plan["skills_only"]:
        return report(*check_skills(root, plan["skills"], plan["skills_dir"]))
    return report(*check(root))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check")
    plan = commands.add_parser("plan")
    plan.add_argument("--role", choices=list(ROLE_SKILLS))
    plan.add_argument("--lang", choices=LANGS)
    plan.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    plan.add_argument("--edits", choices=["keep", "replace"])
    plan.add_argument("--skill", action="append", default=[], metavar="NAME=keep|replace")
    plan.add_argument("--skills-only", action="store_true", help="outside Orca: only the three work skills")
    plan.add_argument("--skills-dir", default=".claude/skills", help="with --skills-only")
    for name in ("show", "apply"):
        commands.add_parser(name).add_argument("plan")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        if args.command == "check":
            return report(*check(find_root(need_bot=True)))
        if args.command == "plan":
            return command_plan(args)
        if args.command == "show":
            return show(*load_plan(args.plan))
        return command_apply(args)
    except (SetupError, UnicodeDecodeError, OSError) as error:
        print(f"STOP: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
