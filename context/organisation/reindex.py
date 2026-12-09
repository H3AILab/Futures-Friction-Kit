"""Rebuild organisation/index.md after a file there was added or changed.

In a copy of the whole kit it indexes its own folder, context/organisation/:  python3 context/organisation/reindex.py
In the skill it indexes organisation/ in the folder the person works in; run it there:  python3 <this skill's folder>/reindex.py

It reads the header of every .md file in organisation/ and writes organisation/index.md, one line per
file. A file whose header lacks what the kit needs stops it, with what to put right; nothing is indexed
until every file is right. A file that is not .md, such as a PDF or a Word document, is listed as not yet
written down until an .md file in the folder names it, in the line that says where its material came from.

It uses Python's standard library only, so it runs wherever python3 does. build/release.py copies it
into the skill package and tests it there and in the whole kit; build/update.py takes INTRO and FOR_PEOPLE from it.
"""
import pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
IN_KIT = HERE.name == "organisation" and HERE.parent.name == "context"  # the copy in the whole kit, as against the skill's
ORG = HERE if IN_KIT else pathlib.Path.cwd() / "organisation"
LINK = "/context/organisation/" if IN_KIT else ""  # the kit's own index lines use bundle paths
INTRO = "In a copy of the whole kit, /context/organisation/README.md says how to add files here."
FOR_PEOPLE = ("README.md", "reindex.py")  # in the kit's folder, for people; never indexed, never written down
NEEDS = ("type", "title", "description", "status")
FILENAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*\.md")
HEADER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def header(text):
    """The header's keys and values, one per line; a value that runs over several lines is not read."""
    match = HEADER.match(text.lstrip("﻿").replace("\r\n", "\n"))  # also files saved with a BOM or Windows line ends
    if not match:
        return {}
    return {key: value.strip().strip("\"'") for key, value in re.findall(r"^(\w+):[ \t]*(.*)$", match.group(1), re.M)}


def main():
    if not ORG.is_dir():
        sys.exit("no organisation/ folder here; run this in the folder the person works in")
    entries, problems, texts = [], [], []
    for f in sorted(ORG.glob("*.md")):
        if f.name == "index.md" or f.name in FOR_PEOPLE:
            continue
        text = f.read_text(encoding="utf-8")
        texts.append(text)
        fm = header(text)
        missing = [key for key in NEEDS if not fm.get(key)]
        if missing:
            problems.append(f"{f.name}: missing {', '.join(missing)}")
        elif fm["type"] != "Context":
            problems.append(f"{f.name}: type must be Context")
        elif not FILENAME.fullmatch(f.name):
            problems.append(f"{f.name}: the name must be lowercase words joined by hyphens, ending .md")
        else:
            use = f" Use when {fm['use_when']}." if fm.get("use_when") else ""
            entries.append(f"- [{fm['title']}]({LINK}{f.name}): {fm['description']}{use}")
    unread = [f.name for f in sorted(ORG.iterdir())
              if f.is_file() and f.suffix != ".md" and not f.name.startswith(".") and f.name not in FOR_PEOPLE and not any(f.name in t for t in texts)]
    note = ("\nnot yet written down; read each and keep what it holds as .md files whose last line names it:\n"
            + "\n".join(unread)) if unread else ""
    if problems:
        sys.exit("nothing indexed; put these right first:\n" + "\n".join(problems) + note)
    (ORG / "index.md").write_text("\n".join(["# Organisation", "", *([INTRO, ""] if IN_KIT else []), *entries]).rstrip() + "\n", encoding="utf-8")
    print(f"indexed {len(entries)} file(s) in organisation/{note}")


if __name__ == "__main__":
    main()
