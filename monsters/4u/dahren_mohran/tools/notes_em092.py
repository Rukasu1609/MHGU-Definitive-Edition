"""notes_em092.py : Dah'ren Mohran in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format; as Dalamadur's notes_em090.py).

  notes_em092.py          write the sections
  notes_em092.py show     print it only

4U text: description = emExp[46] (C). No tips page: no 4U HunterNote / HunterNoteEQ string names Dah'ren Mohran (C,
scan of the eng tables 2026-12-10). Choices (G, as Dalamadur): elder dragon list type, threat 7 (Lao-Shan Lung's, the
other colossal elder), not capturable, no size records (4U has no crowns for em046: size table 0xf32008 row 46 =
11446.5 / -1 / -1 / -1, C); listed after Lao-Shan Lung (list entry 119; module/notes.c anchors on any placed entry),
unlocked by clearing its first quest (648, 4U m00608).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/dahren_mohran
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME, EM4U = 'dahren_mohran', 46
TYPE_ELDER = 13
THREAT = 7                               # Lao-Shan Lung's (GU list entry 119: threat 7, C)
AFTER = 119                              # Lao-Shan Lung's list entry (name entry 116, em 0xc; asserted)


def main():
    secs = notes4u.sections(NAME, TYPE_ELDER, THREAT, AFTER, alloc.monster(NAME)['quests'][0],
                            desc=lambda t: t['emExp'][EM4U], tips=None, check_after=(116, 0xc))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
