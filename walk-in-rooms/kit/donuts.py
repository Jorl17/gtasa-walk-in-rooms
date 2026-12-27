"""The counter of a doughnut shop, with the shop script of the game and the doughnut menu of Open San Andreas.

    counter = donuts.Counter(p, vendor=(x, y), look=(dx, dy), floor=F)
    p.ini = counter.ini + '''[Indoor.<name of the place>] ...'''

Open San Andreas (OSA) runs the junk food script JFUD of the game at Jim's Sticky Ring in Market. It turns the pizza counter, for which
the script was made, into a doughnut counter: the vendor, the three meals of Rusty Brown, their prices and the doughnuts on the tray.
We copy the settings of that zone from the installed OSA and give it our place, so no script is copied or changed.

OSA does this only in a zone with one of the names in ZONES. The names are written in its program. OSA uses the first one in its own
settings, and a name can be in our file as well, because OSA keeps every zone and chooses by the box around CJ. Within one file each
name works once.

JFUD puts the customer 2.5 m in front of the vendor. It serves only a customer on foot, and never during a mission."""
import configparser
import math
import os

import numpy as np

import assets

OSA = 'modloader/OSA/'
ZONES = {'DoughnutsFortCarson': 'DonutsMarket', 'TuffNutDonuts': 'DonutsFierro'}  # our place, and the name of its zone
MODEL_OF_OSA = 'DonutsMarket'  # the zone of OSA whose settings we use
COPIED = ('Interior', 'Area', 'Shop', 'Virtual', 'Aware', 'PreviewRadius')

# The points of JFUD at the pizza counter, seen from the vendor: metres to the left, to the front and up.
CUSTOMER = (0.0, 2.5, 0.0)
CAMERAS = (((0.0, 2.046, 1.480), (-0.047, 1.048, 1.436)),    # at the counter: the camera, and the point that it looks at
           ((0.717, 5.409, 2.033), (0.599, 4.467, 1.717)))   # when CJ has eaten too much


def _heading(look):
    """The heading of the game for a direction in the world."""
    return math.degrees(math.atan2(-look[0], look[1])) % 360


def osa_zone(game=None):
    """The settings of the doughnut counter of the installed OSA. Stop when this version of OSA does it in another way."""
    folder = (game or assets.GAME) + OSA
    settings = configparser.ConfigParser(strict=False, interpolation=None, delimiters=('=',), comment_prefixes=(';', '#'))
    settings.optionxform = str
    settings.read(folder + 'OSAScripts.ini', encoding='latin1')
    with open(folder + 'OSAScripts.asi', 'rb') as f:
        program = f.read()
    zone = settings['Zone.' + MODEL_OF_OSA] if settings.has_section('Zone.' + MODEL_OF_OSA) else {}
    assert all(name.encode() + b'\0' in program for name in ZONES.values()) and b'Donut Sampler\0' in program and 'JFUD' in zone.get('Virtual', '') \
        and zone.get('Interior') == 'FDPIZA' and 'Preview1' in zone, 'this version of OSA has no doughnut counter that we know'
    for name in ZONES.values():
        assert name == MODEL_OF_OSA or not settings.has_section('Zone.' + name), 'OSA now has its own shop %s, so ours has to go' % name
    return zone


class Counter:
    """vendor: where the vendor stands, in the frame of the building. look: the direction to the customers. floor: the height."""

    def __init__(self, place, vendor, look, floor):
        assert place.name in ZONES, 'give this place a zone in donuts.ZONES. A third shop needs a second folder with an OSAAddon.ini'
        assert len(set(ZONES.values())) == len(ZONES), 'two shops have the same zone'
        zone = osa_zone()
        front = np.asarray(look, float) / np.linalg.norm(look)
        left = np.array((-front[1], front[0]))
        at = lambda q: (*(np.asarray(vendor, float) + q[0] * left + q[1] * front), floor + q[2])
        self.vendor, self.customer = at((0, 0, 0)), at(CUSTOMER)
        self.cameras = [(at(eye), at(target)) for eye, target in CAMERAS]
        self.name = ZONES[place.name]
        # The stand-in of OSA is exactly where the script puts the vendor.
        model, x, y, z, heading = (float(v) for v in zone['Preview1'].split(','))
        ours, ahead = place.world(self.vendor)[0], place.world(self.customer)[0]
        self.turn = (_heading((ahead - ours)[:2]) - heading) % 360
        low, high = place.box()
        lines = ['%s=%s' % (key, zone[key]) for key in COPIED if key in zone]
        lines += ['Room=' + place.name, 'Box=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1))),
                  'Rotation=%.3f' % self.turn, 'Anchor=%.3f,%.3f,%.3f, %.4f,%.4f,%.4f' % (x, y, z, *ours),
                  'Preview1=' + zone['Preview1']]
        self.ini = '; The doughnut counter of %s. OSA knows only this name for it.\n[Zone.%s]\n%s\n\n' % (place.name, self.name, '\n'.join(lines))
