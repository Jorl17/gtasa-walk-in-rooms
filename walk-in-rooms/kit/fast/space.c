// The loops of the class Space in kit/checks.py: a place as cells, and where people can stand and walk in it.
// Build: x86_64-w64-mingw32-clang -O2 -shared -o space.dll space.c
#include <math.h>
#include <stdlib.h>
#include <string.h>

#define EXPORT __declspec(dllexport)
#define AT(i, j, k) (((size_t)(i) * ny + (j)) * nz + (k))

static double length(const double *a, const double *b) {
    double x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2];
    return sqrt(x * x + y * y + z * z);
}

static int near_box(const double *t, const double *low, const double *high) {
    for (int q = 0; q < 3; q++) {
        double least = fmin(t[q], fmin(t[3 + q], t[6 + q])), most = fmax(t[q], fmax(t[3 + q], t[6 + q]));
        if (!(most > low[q] && least < high[q])) return 0;
    }
    return 1;
}

static void fill_one(unsigned char *full, int nx, int ny, int nz, const double *t, const double *low, const double *high, double cell) {
    const double *a = t, *b = t + 3, *c = t + 6;
    double ab = length(a, b), bc = length(b, c), ca = length(c, a);
    int n = (int)(fmax(ab, fmax(bc, ca)) / (cell * 0.6)) + 1;
    if (n > 900) {  // cut the longest side in two, and leave out halves that are outside
        const double *p = a, *q = b, *r = c;
        if (bc > ab && bc >= ca) { p = b; q = c; r = a; }
        else if (ca > ab && ca > bc) { p = c; q = a; r = b; }
        double halves[2][9];
        for (int i = 0; i < 3; i++) {
            double middle = (p[i] + q[i]) / 2;
            halves[0][i] = p[i]; halves[0][3 + i] = middle; halves[0][6 + i] = r[i];
            halves[1][i] = middle; halves[1][3 + i] = q[i]; halves[1][6 + i] = r[i];
        }
        for (int h = 0; h < 2; h++)
            if (near_box(halves[h], low, high)) fill_one(full, nx, ny, nz, halves[h], low, high, cell);
        return;
    }
    for (int i = 0; i <= n; i++)
        for (int j = 0; i + j <= n; j++) {
            double u = (double)i / n, v = (double)j / n, at[3];
            for (int q = 0; q < 3; q++) at[q] = floor((a[q] + (b[q] - a[q]) * u + (c[q] - a[q]) * v - low[q]) / cell);
            if (at[0] >= 0 && at[1] >= 0 && at[2] >= 0 && at[0] < nx && at[1] < ny && at[2] < nz)
                full[AT((int)at[0], (int)at[1], (int)at[2])] = 1;
        }
}

EXPORT void fill(unsigned char *full, const int *shape, const double *triangles, int count, const double *low, const double *high, double cell) {
    for (int t = 0; t < count; t++)
        if (near_box(triangles + 9 * t, low, high)) fill_one(full, shape[0], shape[1], shape[2], triangles + 9 * t, low, high, cell);
}

// stand: 1 where something solid has nothing on it, and a body of this height and radius (in cells) has space. Things up to `step` do not
// stop the body. The plan continues at its other side.
EXPORT void standing(const unsigned char *full, unsigned char *stand, const int *shape, int step, int tall, double radius) {
    int nx = shape[0], ny = shape[1], nz = shape[2], r = (int)ceil(radius), count = 0;
    size_t cells = (size_t)nx * ny * nz;
    unsigned char *blocked = calloc(cells, 1);
    int *total = malloc((nz + 1) * sizeof(int)), *round = malloc((2 * r + 1) * (2 * r + 1) * 2 * sizeof(int));
    for (int i = 0; i < nx; i++)
        for (int j = 0; j < ny; j++) {
            const unsigned char *column = full + AT(i, j, 0);
            total[0] = 0;
            for (int k = 0; k < nz; k++) total[k + 1] = total[k] + column[k];
            if (!total[nz]) continue;
            for (int k = 0; k < nz; k++) {
                int from = k + step + 1 < nz ? k + step + 1 : nz, to = k + tall < nz ? k + tall : nz;
                blocked[AT(i, j, k)] = total[to] > total[from];
            }
        }
    for (int i = -r; i <= r; i++)
        for (int j = -r; j <= r; j++)
            if (i * i + j * j <= radius * radius) { round[2 * count] = i; round[2 * count++ + 1] = j; }
    for (int i = 0; i < nx; i++)
        for (int j = 0; j < ny; j++)
            for (int k = 0; k < nz; k++) {
                size_t at = AT(i, j, k);
                stand[at] = 0;
                if (!full[at] || (k + 1 < nz && full[at + 1])) continue;
                int free_ = 1;
                for (int q = 0; q < count && free_; q++) {
                    int x = ((i + round[2 * q]) % nx + nx) % nx, y = ((j + round[2 * q + 1]) % ny + ny) % ny;
                    free_ = !blocked[AT(x, y, k)];
                }
                stand[at] = free_;
            }
    free(blocked); free(total); free(round);
}

// Adds to `reached` every cell that someone can walk to from the cells in `starts` (i, j, k for each).
EXPORT void walk(const unsigned char *stand, unsigned char *reached, const int *shape, const int *starts, int count, int up, int down) {
    static const int sides[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    int nx = shape[0], ny = shape[1], nz = shape[2];
    size_t room = 1024 + count, used = 0;
    int *stack = malloc(room * 3 * sizeof(int));
    for (int s = 0; s < count; s++) {
        reached[AT(starts[3 * s], starts[3 * s + 1], starts[3 * s + 2])] = 1;
        memcpy(stack + 3 * used++, starts + 3 * s, 3 * sizeof(int));
    }
    while (used) {
        used--;
        int i = stack[3 * used], j = stack[3 * used + 1], k = stack[3 * used + 2];
        for (int q = 0; q < 4; q++) {
            int x = i + sides[q][0], y = j + sides[q][1];
            if (x < 0 || y < 0 || x >= nx || y >= ny) continue;
            for (int z = k + up < nz - 1 ? k + up : nz - 1; z >= (k - down > 0 ? k - down : 0); z--) {
                size_t at = AT(x, y, z);
                if (!stand[at]) continue;
                if (!reached[at]) {
                    reached[at] = 1;
                    if (used == room) stack = realloc(stack, (room *= 2) * 3 * sizeof(int));
                    stack[3 * used] = x; stack[3 * used + 1] = y; stack[3 * used++ + 2] = z;
                }
                break;
            }
        }
    }
    free(stack);
}
