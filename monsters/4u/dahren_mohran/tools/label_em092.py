"""label_em092.py : the Dragonship's integrity gauge label -> data file section TXTA (gen/TXTA-label.sec,
tools/portdata.py txta).

  label_em092.py          write the section

GU's Fortress gauge reads QuestMsg 10 / 12 ("Front / Main Barricade Integrity"); 4U's ship gauge has no label. Its own
words for the value are the subject of QDialog 17, the integrity call-out ("Dragonship Integrity is down to N%.", C:
4U core_quest.arc, msg\\quest\\QDialog_<lang>), cut before its verb per language. Appended to QuestMsg as entry 14
(GU's QuestMsg holds 14 strings in every language, asserted); module/em092_ship.c points 10 / 12 at it on the Great
Desert (dah_label_tick). Chinese (4U has none): lang/zh_*.toml [text] QuestMsg.14, added by portdata.pack.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/dahren_mohran
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import arc, gmd, portdata
from items4u import LANGS, lmd

NAME, GMD, BASE, DIALOG = 'dahren_mohran', 'QuestMsg', 14, 17
# where the subject ends in QDialog 17 (the verb that follows it)
CUT = {'eng': ' is down to ', 'fre': ' réduite à ', 'ger': ' ist auf ', 'ita': ' ridotta:', 'spa': ' al '}


def main():
    rom = RomFS(paths.GU_ROMFS)
    labels = []
    for lang in LANGS:
        assert len(gmd.gmd_strings(rom.read('/nativeNX/%s/table/QuestMsg_%s.gmd' % (lang, lang)))) == BASE, lang
        d = open(os.path.join(ROOT, 'dump/4u/romfs/%s/data/core_quest.arc' % lang), 'rb').read()
        e = [e for e in arc.arc_entries(d) if e[0].endswith('\\QDialog_' + lang)]
        assert len(e) == 1, (lang, 'QDialog')
        line = lmd(arc.arc_read(d, e[0]))[DIALOG]
        assert CUT[lang] in line, (lang, 'QDialog %d changed' % DIALOG)
        label = line.split(CUT[lang])[0]
        assert label and '\0' not in label and '\n' not in label, (lang, label)
        labels.append(label)
    sec = portdata.txta([(GMD, BASE, [[x] for x in labels])])
    print('wrote', portdata.write_section(NAME, sec, 'label'), '(%s entry %d, %d languages)' % (GMD, BASE, len(labels)))


if __name__ == '__main__':
    main()
