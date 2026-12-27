/* Draws triangles for scene.py. The rules are those of the Python version in scene._draw, which it replaces.
 *
 * n triangles: c[n][3][3] in the camera (right, up, forward), uv[n][3][2], light[n][3][3] or NULL, tint[4] or, with tints, one per triangle.
 * texture: size x size RGBA, or NULL. depth and colour are the picture. colour may be NULL when only the distance matters. */
#include <math.h>
#include <stdint.h>
#include <stddef.h>

typedef struct { double x, y, z, w[3]; } Point;
#define NEAR_PLANE 0.05

static int clip(const double *p, Point *out) {
    int n = 0;
    for (int i = 0; i < 3; i++) {
        int j = (i + 1) % 3;
        const double *a = p + 3 * i, *b = p + 3 * j;
        int in = a[2] >= NEAR_PLANE, next = b[2] >= NEAR_PLANE;
        if (in) { Point q = {a[0], a[1], a[2], {i == 0, i == 1, i == 2}}; out[n++] = q; }
        if (in != next) {
            double t = (NEAR_PLANE - a[2]) / (b[2] - a[2]);
            Point q = {a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), a[2] + t * (b[2] - a[2]), {0, 0, 0}};
            q.w[i] = 1 - t; q.w[j] += t; out[n++] = q;
        }
    }
    return n;
}

__declspec(dllexport) void draw(int n, const double *c, const double *uv, const double *light, const double *tint, int tints, const uint8_t *texture,
                                int size, int width, int height, double focal, double *depth, float *colour) {
    for (int i = 0; i < n; i++) {
        Point p[4];
        int count = clip(c + 9 * i, p);
        const double *own = tint + (tints ? 3 * i : 0);
        for (int k = 1; k < count - 1; k++) {
            const Point *q[3] = {&p[0], &p[k], &p[k + 1]};
            double X[3], Y[3], Z[3];
            for (int m = 0; m < 3; m++) { X[m] = width / 2.0 + focal * q[m]->x / q[m]->z; Y[m] = height / 2.0 - focal * q[m]->y / q[m]->z; Z[m] = 1 / q[m]->z; }
            double left = fmin(X[0], fmin(X[1], X[2])), right = fmax(X[0], fmax(X[1], X[2])), top = fmin(Y[0], fmin(Y[1], Y[2])), low = fmax(Y[0], fmax(Y[1], Y[2]));
            if (right < 0 || left > width || low < 0 || top > height) continue;
            int x0 = left > 0 ? (int)left : 0, x1 = right + 2 < width ? (int)right + 2 : width, y0 = top > 0 ? (int)top : 0, y1 = low + 2 < height ? (int)low + 2 : height;
            double area = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2]);
            if (x1 <= x0 || y1 <= y0 || fabs(area) < 1e-9) continue;
            for (int y = y0; y < y1; y++)
                for (int x = x0; x < x1; x++) {
                    double gx = x + 0.5, gy = y + 0.5;
                    double l0 = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / area;
                    double l1 = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / area, l2 = 1 - l0 - l1;
                    if (l0 < 0 || l1 < 0 || l2 < 0) continue;
                    double iz = l0 * Z[0] + l1 * Z[1] + l2 * Z[2], far = 1 / (iz > 1e-9 ? iz : 1e-9);
                    double *d = depth + (size_t)y * width + x;
                    if (!(far < *d)) continue;
                    double w[3];
                    for (int m = 0; m < 3; m++) w[m] = (l0 * Z[0] * q[0]->w[m] + l1 * Z[1] * q[1]->w[m] + l2 * Z[2] * q[2]->w[m]) / iz;
                    double rgb[3], alpha;
                    if (texture) {
                        const double *t = uv + 6 * i;
                        double u = w[0] * t[0] + w[1] * t[2] + w[2] * t[4], v = w[0] * t[1] + w[1] * t[3] + w[2] * t[5];
                        if (!isfinite(u) || !isfinite(v)) u = v = 0;
                        int a = (int)fmod(trunc(u * size), size), b = (int)fmod(trunc(v * size), size);
                        if (a < 0) a += size;
                        if (b < 0) b += size;
                        const uint8_t *pixel = texture + 4 * ((size_t)b * size + a);
                        for (int m = 0; m < 3; m++) rgb[m] = pixel[m] * tint[m] / 255;
                        alpha = pixel[3] * tint[3] / 65025;
                    } else {
                        for (int m = 0; m < 3; m++) rgb[m] = own[m];
                        alpha = tints ? 1 : tint[3] / 255;
                    }
                    if (colour && alpha > 0.1) {
                        float *to = colour + 3 * ((size_t)y * width + x);
                        for (int m = 0; m < 3; m++) {
                            double shade = 1;
                            if (light) { const double *g = light + 9 * i; shade = 0.35 + 0.65 * (w[0] * g[m] + w[1] * g[3 + m] + w[2] * g[6 + m]) / 255 * 1.4; }
                            to[m] = (float)(to[m] * (1 - alpha) + rgb[m] * shade * alpha);
                        }
                    }
                    if (alpha > 0.9) *d = far;
                }
        }
    }
}
