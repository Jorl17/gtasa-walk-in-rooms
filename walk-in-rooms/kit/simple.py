"""Leave out points of a model that hardly change its shape. For small things of the game with very many triangles, like plates."""
import heapq

import numpy as np


def simpler(part, most_error, colour_error=40):
    """The faces of a mesh with fewer triangles, as (n, 4): three points of the mesh and the material. No point is more than about
    most_error (metres) from the original surfaces next to it. Points move only onto other points, so textures and colours stay in place."""
    keys = np.round(np.asarray(part.v, float), 5)
    points, corner = np.unique(keys, axis=0, return_inverse=True)
    corner = corner.reshape(-1)
    faces = [tuple(t) for t in part.t.tolist()]  # numbers of points of the part, which differ where the texture is cut
    normal = np.cross(points[corner[part.t[:, 1]]] - points[corner[part.t[:, 0]]], points[corner[part.t[:, 2]]] - points[corner[part.t[:, 0]]])
    length = np.linalg.norm(normal, axis=1)
    alive = length > 1e-10
    normal[alive] /= length[alive, None]
    height = np.einsum('ij,ij->i', normal, points[corner[part.t[:, 0]]])
    around = [set() for _ in points]
    for f, t in enumerate(faces):
        for p in t:
            if alive[f]:
                around[corner[p]].add(f)
    planes = [set(s) for s in around]
    # An upright plane on every open edge, so that a sheet like a curtain keeps its outline. A sheet can have a front and a back.
    sides = {}
    for f in np.flatnonzero(alive):
        for k in range(3):
            a, b = corner[faces[f][k]], corner[faces[f][(k + 1) % 3]]
            sides.setdefault((min(a, b), max(a, b)), []).append(f)
    extra = [(a, b, np.cross(points[b] - points[a], normal[at[0]])) for (a, b), at in sides.items()
             if len(at) == 1 or len(at) == 2 and normal[at[0]] @ normal[at[1]] < -0.9]
    for a, b, n in extra:
        planes[a].add(len(normal))
        planes[b].add(len(normal))
        normal = np.vstack([normal, n / max(np.linalg.norm(n), 1e-12)])
        height = np.append(height, normal[-1] @ points[a])
    colour = None if part.day is None else np.asarray(part.day, float)

    def edges(u):
        """The points next to u, with the number of faces at each edge."""
        out = {}
        for f in around[u]:
            for p in faces[f]:
                if corner[p] != u:
                    out[corner[p]] = out.get(corner[p], 0) + 1
        return out

    def move(u, v):
        """(error, which point of the part each one at u becomes) for moving u onto v, or None when that is not possible."""
        near = edges(u)
        if near.get(v, 0) not in (1, 2) or any(n > 2 for n in near.values()) or near[v] == 2 and 1 in near.values():
            return None  # the edge of an open surface moves only along itself
        becomes = {}
        for f in around[u]:
            if any(corner[p] == v for p in faces[f]):
                a, b = next(p for p in faces[f] if corner[p] == u), next(p for p in faces[f] if corner[p] == v)
                if becomes.setdefault((a, part.mat[f]), b) != b:
                    return None
        for f in around[u]:
            a = next(p for p in faces[f] if corner[p] == u)
            if (a, part.mat[f]) not in becomes:
                return None  # u is on a cut in the texture, and v is not on the same one
            if any(corner[p] == v for p in faces[f]):
                continue
            q = [points[v] if corner[p] == u else points[corner[p]] for p in faces[f]]
            n = np.cross(q[1] - q[0], q[2] - q[0])
            size = np.linalg.norm(n)
            if size < 1e-9 or n @ normal[f] < 0.5 * size:
                return None
        index = list(planes[u])
        error = float(abs(normal[index] @ points[v] - height[index]).max())
        if colour is not None:
            error = max(error, most_error * max(abs(colour[a] - colour[b]).max() for (a, _), b in becomes.items()) / colour_error)
        return error, becomes

    def best(u):
        found = [(m[0] + 0.02 * float(np.linalg.norm(points[u] - points[v])) * most_error, v) for v in edges(u) if (m := move(u, v)) and m[0] <= most_error]
        return min(found) if found else None

    queue, version = [], [0] * len(points)
    for u in range(len(points)):
        b = best(u)
        if b:
            heapq.heappush(queue, (b[0], u, b[1], 0))
    while queue:
        _, u, v, then = heapq.heappop(queue)
        if then != version[u] or not around[u]:
            continue
        m = move(u, v)
        if not m or m[0] > most_error:
            continue
        for f in list(around[u]):
            t = faces[f]
            if any(corner[p] == v for p in t):
                alive[f] = False
                for p in t:
                    around[corner[p]].discard(f)
                continue
            faces[f] = tuple(m[1][p, part.mat[f]] if corner[p] == u else p for p in t)
            around[v].add(f)
        planes[v] |= planes[u]
        around[u] = set()
        for w in {v, *edges(v)}:
            version[w] += 1
            b = best(w)
            if b:
                heapq.heappush(queue, (b[0], w, b[1], version[w]))
    return np.hstack([np.array(faces), np.asarray(part.mat)[:, None]])[alive]
