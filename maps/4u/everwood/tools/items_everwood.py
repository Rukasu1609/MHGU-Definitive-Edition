"""items_everwood.py : the GU item of every 4U item in Everwood's gathering lists (4U m13d_<set> IPL), used by
build_everwood.py (hm.gu_ipl). No item is added: a 4U item GU lacks takes the closest GU item, as the earlier maps did
(maps/4u/heavens_mount/tools/items_heavens_mount.py, the maintainer 2026-11-10), or is dropped where GU has nothing of
its kind (its weight goes to the list's most likely item, hm.gu_ipl).

  items_everwood.py show     print the 4U items of the built set that do not keep their own name

- The same English name in GU (C, GU itemData_eng); the night Dunes' / Heaven's Mount's substitutes.
- SUBSTITUTES below, Everwood's own 4U-only items: the GU item of the same icon and colour (4U and GU share both
  numberings, tools/items4u.py), nearest rarity, then nearest sell price (C: 4U v1.1 item table, GU itemData; listed
  by `show`):
    Power+ Nectar: Fire (r5, icon 82, colour 8)      -> Power Jelly+ (r5)
    Stam+ Nectar: Water (r5, colour 7)               -> Heavy Jelly+ (r5; as Stam Nectar: Dragon+)
    Spd+ Nectar: Thunder, Spd Nectar: Thunder+,
    Speed Nectar: Ice+ (r5, colour 0)                -> Speed Jelly+ (r5; as the night Dunes' Speed Nectar: Ice+)
    Heavenly Crystal (r6, icon 9, colour 0)          -> Novacrystal (r6, the same icon / colour: a GU mining crystal)
    Abrasive / Quality Abrasive (r4 / r5, icon 42,
      colour 11, 4U's relic polish)                  -> Earth Crystal (r4) / Quartz Ore (r5): mining items of the rarity
  (the maintainer, 2026-12-18, community report: Large Snowclod (a Gammoth rare) and Alchemy Whetstone, the earlier
  picks by icon / price, read as wrong drops)
- DROPPED: 4U items of systems GU does not have (G that nothing fits): Cathangea Seed / Cathangea / Cathangea Elixir
  (Everwood's own healing plant and its drink), Battered Weapon / Battered Armor (4U's relics), Torch, Tiny Spall /
  Lucky Spall (4U's Expedition items).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(0, paths.GU_PY)
for _d in ('heavens_mount', 'dunes_night'):
    sys.path.insert(0, os.path.join(ROOT, 'maps', '4u', _d, 'tools'))
import gear4u                                        # noqa: E402
import items_dunes_night                             # noqa: E402
from items4u import text_4u                          # noqa: E402
from romfs import RomFS                              # noqa: E402

SUBSTITUTES = dict(items_dunes_night.SUBSTITUTES)
SUBSTITUTES.update({'Power+ Nectar: Fire': 'Power Jelly+', 'Stam+ Nectar: Water': 'Heavy Jelly+',
                    'Spd+ Nectar: Thunder': 'Speed Jelly+', 'Spd Nectar: Thunder+': 'Speed Jelly+',
                    'Speed Nectar: Water+': 'Speed Jelly+', 'Heavenly Crystal': 'Novacrystal',
                    'Abrasive': 'Earth Crystal', 'Quality Abrasive': 'Quartz Ore'})
# Set X (4U m01021's chain, maps/4u/everwood_wmonoblos; 2026-12-14, the same rule, C: 4U item table / GU itemData):
#   Awesome Abrasive (r6, icon 42, colour 11)        -> Novacrystal (r6, as the Abrasives: a mining item of the rarity)
#   Power++ / Stamina++ / Speed++ Nectar             -> Power / Heavy / Speed Jelly++ (as their + kinds -> Jelly+)
#   Nectar: Fire++ .. Dragon++                       -> Fire .. Dragon Ambrosia+ (as Nectar: Ice+ -> Ice Ambrosia)
#   Great Elder Hornfly (r8, icon 6, colour 5)       -> King Scarab (r6, GU's only item of that icon / colour)
#   Meteor Crystal (r8, icon 9, colour 0, sell 1280) -> Meldspar Ore (r8, sell 1920: the nearest r8 price)
#   Distorted Fragment (r8, icon 45, colour 10, 720) -> Mythical Fragment (r8, sell 720)
#   dropped: Seasoned Weapon / Seasoned Armor (4U relics, as Battered), Miracle Spall (Expedition, as the Spalls)
SUBSTITUTES.update({'Awesome Abrasive': 'Novacrystal', 'Power++ Nectar': 'Power Jelly++',
                    'Stamina++ Nectar': 'Heavy Jelly++', 'Speed++ Nectar': 'Speed Jelly++',
                    'Nectar: Fire++': 'Fire Ambrosia+', 'Nectar: Water++': 'Water Ambrosia+',
                    'Nectar: Thunder++': 'Thunder Ambrosia+', 'Nectar: Ice++': 'Ice Ambrosia+',
                    'Nectar: Dragon++': 'Dragon Ambrosia+', 'Great Elder Hornfly': 'King Scarab',
                    'Meteor Crystal': 'Meldspar Ore', 'Distorted Fragment': 'Mythical Fragment'})
DROPPED = set(items_dunes_night.DROPPED) | {186, 187, 188, 762, 763, 785, 801, 802} | {764, 765, 803}


def item_map(R=None):
    """gu_item(4U id) -> GU item ID, or None for a dropped item; KeyError for a 4U item with no GU item"""
    R = R or RomFS(paths.GU_ROMFS)
    names4u = text_4u('eng')[0]
    by_name = gear4u.gu_item_names(R, [])
    bad = [g for g in SUBSTITUTES.values() if g not in by_name]
    assert not bad, 'substitutes with no GU item of that name: %s' % bad

    def gu_item(k):
        if k in DROPPED: return None
        nm = SUBSTITUTES.get(names4u[k], names4u[k])
        if nm not in by_name: raise KeyError('4U item %d %s: no GU item named %s' % (k, names4u[k], nm))
        return by_name[nm]
    return gu_item


def main():
    import build_everwood as B
    B.unpack_4u()
    B.s4.set_source(B.U4, B.S4)
    names4u = text_4u('eng')[0]
    by_name = gear4u.gu_item_names(RomFS(paths.GU_ROMFS), [])
    path = 'stage\\m13d\\m13d_%s' % B.gathering_set()
    _, secs = B.hm.ipl_sections(B.u4(path, B.T_IPL))
    ks = sorted({k for lists in secs for ents in lists for _, _, k in ents})
    print(path)
    for k in ks:
        nm = SUBSTITUTES.get(names4u[k], names4u[k])
        if k in DROPPED or nm != names4u[k] or nm not in by_name:
            print('  4U %4d %-22s -> %s' % (k, names4u[k], 'dropped' if k in DROPPED else
                                             ('GU %d %s' % (by_name[nm], nm) if nm in by_name else 'NO GU ITEM')))
    print('  (%d items, the others by the same name)' % len(ks))


if __name__ == '__main__':
    if sys.argv[1:] == ['show']: main()
    else: sys.exit(__doc__)
