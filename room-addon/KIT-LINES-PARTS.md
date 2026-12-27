# Lines for the kit: parts of a place that are drawn only when they can be seen (room add-on 1.5.0, not tested)

`kit/place.py`, with `self.parts = []` in `__init__`:
```python
def part(self, things, *views):
    """Draw these things only while the camera is among them, or in one of the boxes `views` from which it can see them: (low, high) in
    the frame of the building."""
    self.parts.append((list(things), views))

def _box(self, low, high):
    x, y, _ = self.building.world((np.asarray(low) + high) / 2)
    z = self.building.position[2]
    return [float(q) for q in (x, y, math.degrees(math.atan2(self.building.rows[0, 1], self.building.rows[0, 0])),
                               (high[0] - low[0]) / 2, (high[1] - low[1]) / 2, z + low[2], z + high[2])]
```
In `save()`, before `data`:
```python
line = lambda t, k: [t.number, *map(float, t.position), int(k)]
hidden, parts = {id(t) for things, _ in self.parts for t in things}, []
for things, views in self.parts:
    v = np.vstack([self.building.local(t.world(q.v)) for t in things for q in t.parts])
    parts.append({'space': self._box(v.min(0), v.max(0)), 'views': [self._box(*w) for w in views],
                  'things': [line(t, k) for t, k in zip(self.room, kinds) if any(t is q for q in things)]})
```
In `data`, replace `'things'` and add `'parts'`:
```python
'things': [line(t, k) for t, k in zip(self.room, kinds) if id(t) not in hidden],
'parts': parts,
```
`kit/build.py`, after `counts`:
```python
parts = [q for p in places for q in p.get('parts', [])]
counts['ROOMS'] += len(parts)
counts['THINGS'] += sum(len(q['things']) for q in parts)
counts['VIEWS'] = sum(len(q['views']) for q in parts)
```
After the loop over the places, so that their numbers stay (cameras and missions use them):
```python
for n, q in enumerate(parts):
    text += '[Room%d]\nSpace=%s\n' % (len(places) + n + 1, ', '.join('%.2f' % v for v in q['space']))
    text += ''.join('View=%s\n' % ', '.join('%.2f' % v for v in w) for w in q['views'])
    text += ''.join('Thing=%d, %.4f, %.4f, %.4f, %d\n' % tuple(t) for t in q['things'])
```
Blueberry needs two View boxes: the store room, and the area of the shop in front of the staff doorway.
