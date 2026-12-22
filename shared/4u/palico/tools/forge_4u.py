"""forge_4u.py : the forge4u entry's create rows (allocations.toml [[shared]] forge4u, the palico package's second
entry) -> data file section TBLA of shared/4u/palico/gen/forge4u/ (data file forge4u.bin, tools/portdata.py).
  forge_4u.py          write the section
  forge_4u.py show     print the rows only
FORGE: the ported weapons 4U forges outright (its create table) that their package reaches by upgrading only
(weapons4u forges a line at its first weapon); each row is the weapon's own 4U create recipe, built as a line's first
weapon's (weapons4u.forge_rows). The weapon keeps its package's records and upgrade; the row only adds the forge, as
GU does for weapons it both forges and upgrades. Their packages' shipped create blocks cannot take the rows: one
inserted there would move every later row's listed save bit (module/gear.c). The maintainer's decision, 2026-12-14.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import importlib, portdata, weapons4u
from romfs import RomFS

NAME = 'forge4u'
FORGE = [(10, 'blue_yian_kut_ku', 'gear_weapons_em008_01', 145),     # Blue Kut-Ku Stave III
         (1, 'purple_gypceros', 'gear_weapons_em009_01', 165),       # Gypcer Francisca
         (2, 'purple_gypceros', 'gear_weapons_em009_01', 179),       # Gypcer Rammer
         (1, 'red_khezu', 'gear_weapons_em003_01', 167),             # Thor Rigindora (Rubbery Purple Hide+ in 4U too)
         (2, 'red_khezu', 'gear_weapons_em003_01', 152),             # Bleeding Basher+
         (10, 'red_khezu', 'gear_weapons_em003_01', 128)]            # Bloodcurdler+
MATERIALS = [('blue_yian_kut_ku', 'items_em008_01'), ('purple_gypceros', 'items_em009_01'),
             ('red_khezu', 'items_em003_01')]                        # the recipes' items GU lacks


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(weapons4u.EXE, 'rb').read()
    mats = []
    for pkg, mod in MATERIALS:
        sys.path.insert(0, os.path.join(paths.monster(pkg), 'tools'))
        mats.append(importlib.import_module(mod).materials(R, exe))
    tables, rows = weapons4u.forge_rows(NAME, FORGE, mats)
    for short, no, lvl, name, recipe in rows:
        print('%-6s %3d Lv%d %-24s %s' % (short, no, lvl, name, ', '.join('%s %d' % m for m in recipe)))
    for path, _, _, base, recs in tables:
        print('table %-24s expect %4d n %d' % (path, base, len(recs)))
    if sys.argv[1:] == ['show']:
        return
    secs, _ = weapons4u.sections(tables, [], [], None)
    print('wrote', portdata.write_section(NAME, secs[0]))


if __name__ == '__main__':
    main()
