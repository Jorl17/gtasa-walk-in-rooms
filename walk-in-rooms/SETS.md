# Sets for walk-in rooms

A set is a ready part of a room, for example a counter or a window. The code is in `kit/sets.py`. Use these sets in a
new place file instead of copying code from another place.

## How to call a set

```python
import sets
sets.counter(p, (x, y, FLOOR), facing, width=3.0, seed=4)
```

- `p` is the `Place`.
- The point is on the floor, in the frame of the building, in the middle of the back of the set. For most sets it is on a
  wall. For `counter` and `front_desk` it is where the clerk or worker is. For `stools` it is on the front of the counter.
- `facing` is the direction from that point into the room, in degrees in the frame of the building. 0 is +x, 90 is +y.
- `seed` moves small things a little. Give two places different seeds, colours, textures and numbers of parts.

After all the sets, add this to the checks of the place:

```python
for problem in sets.clashes(p) + p.check(EYES):
    print(problem)
```

`clashes` lists sets that are in each other, and sets that are in the floor another set must keep free. A rack in front
of a window is one of them. It also lists a changing corner with less than 1.2 m behind the door.

## Models

What we build for all the sets of a place goes into one model for the solid things and one for the glass of the windows.
Faces with the same texture are drawn together, whatever their colour. The furniture of the game stays as it is. So a
place needs one of its 20 model numbers for the sets, two with a window, and one more for the lamps of the style 'bulb'.

## The sets

All pictures are in one sheet, `out/_sets/catalogue.png`.

| Name | Picture | Options | Example |
|---|---|---|---|
| `counter` | ![](out/_sets/counter/shop.png) | `width`, `height`, `front`, `front_colour`, `top`, `top_colour`, `style` ('panels', 'slats', 'plain'), `till`, `items` ('bell', 'papers', 'coffee', 'donuts', 'jar') | `sets.counter(p, at, 270, width=3.0, style='slats', items=('jar',))` |
| `front_desk` | ![](out/_sets/front_desk/worker%20side.png) | `width`, `wood`, `colour`, `panel`, `chair`, `items` ('screen', 'phone', 'papers', 'tray') | `sets.front_desk(p, at, 270, panel=(125, 70, 55))` |
| `shelves` | ![](out/_sets/shelves/grocery.png) | `units` (1 m each), `levels`, `height`, `goods` ('tins', 'cans', 'jars', 'sauces', 'bottles', 'cereal', 'soap', 'parcels', and our own goods 'soup', 'preserves', 'paper', 'cleaning', 'tools', 'paint', 'bread', 'sweets'), `double`, `frame`, `colour`, `empty` | `sets.shelves(p, at, 0, units=3, goods=('tins', 'jars'))` |
| `drinks_machine` | ![](out/_sets/drinks_machine/sprunk%20and%20snacks.png) | `kinds` ('sprunk', 'snacks', 'soda'), `gap`, `waste_bin` | `sets.drinks_machine(p, at, 180, kinds=('soda', 'snacks'))` |
| `booth` | ![](out/_sets/booth/teal.png) | `colour` (None is the booth of the game), `table`, `plates` (0 to 2) | `sets.booth(p, at, 270, colour=(70, 165, 160))` |
| `stools` | ![](out/_sets/stools/own%20low.png) | `count`, `spacing`, `colour` (None is the stool of the game), `high` | `sets.stools(p, at, 270, count=5)` |
| `washers` | ![](out/_sets/washers/washers.png) | `count`, `dryers`, `colour`, `baskets` | `sets.washers(p, at, 270, count=5)` |
| `bathroom` | ![](out/_sets/bathroom/tub%20and%20mirror.png) | `width` (1.8 m, 3.4 m with a tub), `mirror` ('real', 'cabinet'), `basin` (2523, with taps), `tiles`, `tile_colour`, `towel`, `tub` | `sets.bathroom(p, at, 270, mirror='real', width=2.2)` |
| `kitchen` | ![](out/_sets/kitchen/green.png) | `style` ('steel', 'green', 'marble'), `units` (names in `sets.KITCHENS`), `splash`, `splash_colour`, `wall_shelf`, `things` | `sets.kitchen(p, at, 270, style='marble', units=('fridge', 'sink', 'unit'))` |
| `bed` | ![](out/_sets/bed/plaid.png) | `model` (1794, 2302, 1745, 2299, 1700), `stands` (0 to 2), `lamp`, `rug`, `shade` | `sets.bed(p, at, 270, model=2302, rug='ah_bantisto')` |
| `changing_corner` | ![](out/_sets/changing_corner/painted,%20the%20clothes.png) | `width` (2.6 m or more), `behind`, `height`, `wall`, `colour`, `door_frame`, `clothes`, `zone`, `floor` | `sets.changing_corner(p, at, 0, width=2.9, height=CEILING - FLOOR)` |
| `window` | ![](out/_sets/window/drapes.png) | `width`, `sill`, `height`, `wall`, `panes`, `frame`, `drapes` ('open', 'half', 'closed', 'blind', None), `cloth`, `cloth_colour`, `full_length`, `glass`, `opening` | `sets.window(p, at, 270, width=1.6, sill=0.9, height=1.3, wall=0.22)` |
| `picture` | ![](out/_sets/picture/photo%20and%20cat.png) | `image` or `game`, `name`, `width`, `height`, `z`, `frame`, `border`, `mount` | `sets.picture(p, at, 270, image=pictures.photo(eye, target))` |
| `trim` | ![](out/_sets/trim/wainscot.png) | `width`, `depth`, `height`, `skirting`, `cornice`, `wainscot`, `gaps`, `colour` | `sets.trim(p, at, 270, 6.0, 4.5, 2.7, gaps=(('front', -0.5, 0.5, 2.1),))` |
| `ceiling_lamps` | ![](out/_sets/ceiling_lamps/shade.png) | `ceiling`, `rows`, `columns`, `spacing`, `style` ('panel', 'shade', 'bulb'), `colour` | `sets.ceiling_lamps(p, at, 270, 2.7, columns=2, style='panel')` |

## Goods of the shelves

'soup', 'preserves', 'paper', 'cleaning', 'tools', 'paint', 'bread' and 'sweets' are our own goods, without brands: see [food](out/_sets/shelves/food.png) and [household](out/_sets/shelves/household.png). All their pictures are on one texture, so any mix of them costs one draw call. Each shop should choose its own mix, so that the shops do not all look the same. The other names use textures of the game, which many shops already show.

## Which side is the front

The chairs of the game do not all have their front on the same side. The front of a chair is where a person on it looks. The front of a
till is the side with the keys, and it faces the seller.

| Front of the model, before you turn it | Models of the game |
| --- | --- |
| -y | nearly all sofas and armchairs (1702 to 1713, 1735, 1755 to 1769), rocking chair 2096, chairs 1720 and 2121, folding chair 1810, office chairs 1663, 1714 and 1715, booth bench 2748, televisions |
| **-x** | **dining chairs 1739, 1811, 2079, 2120, 2122, 2123, 2124, 2310, 2636, 2788 and 2807**, stone and park benches 1256 and 1280 |
| **+y** | **office chairs 1806, 2309 and 2356, steel chairs 1721 and 1722, booth benches 2639 and 2808** |
| +x | barber chair 2343 |
| keys at **+y** | **tills 1514, 2369, 2422, 2753 and 2771** |
| keys at -y | the checkout 1984 |
| screen at -y | computers 2008, 2190 and 2604 |
| screen at +x | the police desk 2605 |

For another model, run `python kit/seats.py <model number>`. We find the front in the shape of the model: the back of a chair rises above
its seat on one side. The check `seats` looks at every seat, till and computer of a place, also in your own merged models.

## Small fittings

Some models of the game lack these parts. The cooker of the game in the kitchen styles looks like a cupboard, so `sets.kitchen` adds rings and knobs to it. A basin of the game without a tap is 2739, so use 2523. Ray or look at the model to find the height of a rim.

| Call | What it makes | `at` |
| --- | --- | --- |
| `sets.tap(p, at, facing, reach=0.16, high=0.17)` | a chrome tap with a red and a blue handle, for a sink without one | the point on the rim behind the bowl; `facing` is where the spout points |
| `sets.cooker(p, at, facing, colour, splash=True, width=0.66)` | a cooker with rings, knobs and an oven door, in place of the grey blocks of the game | the floor point at the wall behind it |
| `sets.cup(p, at, facing, colour, mug=False)` | a paper cup of 11 cm with a lid, or a mug. The cup of the game is 30 cm high | the point under its middle |
| `s.mesh.vessel(at, height, radius, rim, level, colour, filling)` | an open bowl, mug, pot or bucket with soup, coffee or glaze in it. The filling is as wide as the inner side at its own height. `s` is a `sets.Set` | the point under its middle, in the frame of the set |
| `sets.drinks(p, at, facing, width, levels)` | rows of bottles for an empty cooler of the game | the floor point under the middle of the front row; `levels` are the heights of the shelves |
| `sets.telephone(p, at, facing, colour)` | a desk telephone with keys, a handset and a cord | the point under its middle; the keys look to `facing` |
| `sets.glass(p, name)` | the clear glass, under the name of the glass of the game. `sets.window` uses it by itself | |

## What the place file still has to do

- **Window:** cut the hole in the wall of the room and in the building. The hole is `width` x `height`, from `sill`.
- **Changing corner:** keep the floor in front of the screen free, 3.2 m deep and as wide as the screen. When the free
  floor of the room is different, pass it as `floor=(from x, to x, depth)`, so that the wardrobe zone covers it and does
  not reach another room. Use `height=` to close the screen up to the ceiling. The set returns `.spot`, where the scene
  starts. Add it to `p.goals`, and test the wardrobe in the game.
- **Trim:** pass every door and window that reaches into the bands in `gaps`.

## More variety

| Name | Looks like | Fits where |
|---|---|---|
| `ceiling_lamps` `globe` / `tube` / `dish` / `dome` | opal ball on rod / bare twin fluorescent / wide green enamel shade / flush frosted glass dome | diners, barbers / garages, laundry / workshops, warehouses / halls, baths |
| `ceiling_lamps` `cage` / `lantern` | exposed bulb in wire guard / four-sided iron and amber glass | cellars, docks, storage / taverns, chapels, porches |
| `wall_lamp` `sconce` / `bulkhead` / `lantern` | brass shade sconce / caged iron bulkhead / bracketed iron lantern | motels, parlours / cellars, back doors / taverns, chapels |
| `standard_lamp` `shade` / `uplight` | turned pole with fabric shade / tall iron torchere bowl | homes, motels, offices / waiting rooms, lounges |
| `ceiling` `boards` / `beams` / `tin` | timber planks with battens / cream plaster with dark beams / embossed pressed-metal squares | cabins, diners / taverns, farms / bars, barbers, bakeries |
| `ceiling` `trusses` / `concrete` / `plaster` | open pitched timber king-post roof / concrete with ribs, duct and pipes / plaster with moulding and rose | barns, workshops, chapels / garages, basements / parlours, lobbies |
| `wall_finish` `paper` (`damask`, `stripe`, `floral`) | vintage olive damask, tan stripe or dusty rose floral wallpaper | homes, motels, parlours, barbers |
| `wall_finish` `brick` / `boards` (`upright`) / `tiles` | warm red-brown brick / honey planks (lying or vertical) / aged seafoam ceramic tiles | lofts, taverns / cabins, sheds, diners / kitchens, baths, butchers |
| `wall_finish` `block` / `clay` | painted porous concrete blocks / hand-troweled adobe clay plaster | garages, depots, back rooms / desert homes, roadside diners |
| `counter` `glass_case` / `bar` / `hatch` | glass display case with trays / dark wood bar with brass footrail / wall hatch with shutter | delis, bakeries, pawn / pubs, bars / takeaways, canteens |
| `counter` `steel_kitchen` / `post_office` / `low_desk` | stainless prep table with pans / walnut desk with brass grille / low sit-down desk with knee-space | kitchens, diners / post offices, banks / offices, motels |
| `till` `pos` / `retro` / `brass` / `cash_box` | model 2422 POS terminal / compact beige `till1` register / antique crank brass register / steel lockbox | diners, burger shops / groceries / bars, post offices / hatches, desks |

## Test

`python kit/test_sets.py` builds every set in a test room, runs `p.check` on it and draws the pictures. Give set names
to run only those. It saves nothing for `build.py`.
