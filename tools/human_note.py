"""human_note.py : an issue's or PR's description must have a Human note (CONTRIBUTING.md, Human note and AI notes):
a heading "Human note" with text under it, up to the next heading of its level or higher. Run by the Human note
workflow (.github/workflows/human_note.yml) when an issue or PR is opened and when its description is edited; exit 1
and print the comment it posts when the note is missing or empty.

  python3 tools/human_note.py FILE      FILE: the description, as Markdown
"""
import re, sys

HEADING = re.compile(r'^(#{1,6})\s+(.*?)[\s#:]*$')
# what the PR template and the issue forms leave when nothing was written
UNWRITTEN = re.compile(r'<!--.*?-->|_No response_', re.S)

# the marker tells the workflow this comment was posted already
MISSING = """<!-- human-note -->
Thanks for opening this! One thing is missing: a **Human note**.

Every issue and pull request here has a section headed `Human note`, written by you, not by an AI: a few lines in \
your own words. AI tools are welcome, but anything an AI wrote goes under its own `AI notes` heading.

Please edit the description and add it \
([CONTRIBUTING.md](https://github.com/Scrimas/MHGU-Definitive-Edition/blob/main/CONTRIBUTING.md\
#human-note-and-ai-notes)).
"""


def human_note(text):
    """the text under the first "Human note" heading, None when there is no such heading"""
    lines = UNWRITTEN.sub('', text).splitlines()
    for i, line in enumerate(lines):
        m = HEADING.match(line)
        if m and re.fullmatch(r'human notes?', m.group(2), re.I):
            note = []
            for nxt in lines[i + 1:]:
                n = HEADING.match(nxt)
                if n and len(n.group(1)) <= len(m.group(1)):
                    break
                note.append(nxt)
            return '\n'.join(note)
    return None


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    note = human_note(open(sys.argv[1], encoding='utf-8').read())
    if not (note or '').strip():
        print(MISSING, end='')
        sys.exit(1)
