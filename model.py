"""model.py - standalone path tracer. Python standard library only."""
import math, os, random, struct, sys, time, zlib
from multiprocessing import Pool

W, H, SPP, MAX_DEPTH = 320, 180, 16, 6

# cx, cy, cz, radius, albedo r,g,b, emission r,g,b, mirror probability
SPHERES = [
    (0, -1000.5, -1, 1000, 0.55, 0.55, 0.55, 0, 0, 0, 0.0),
    (0, 0, -1, 0.5, 0.80, 0.30, 0.30, 0, 0, 0, 0.0),
    (-1.1, 0, -1, 0.5, 0.90, 0.90, 0.90, 0, 0, 0, 0.95),
    (1.1, 0, -1, 0.5, 0.30, 0.50, 0.80, 0, 0, 0, 0.0),
    (0, 2.5, -1, 0.7, 0, 0, 0, 9.0, 8.5, 7.5, 0.0),
]

CAM = (0.0, 0.5, 1.6)
LOOK = (0.0, 0.0, -1.0)

def norm(v):
    l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
    return (v[0]/l, v[1]/l, v[2]/l)

def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def trace(ox, oy, oz, dx, dy, dz, rng):
    Lr = Lg = Lb = 0.0
    tr = tg = tb = 1.0
    for _ in range(MAX_DEPTH):
        best, bi = 1e30, -1
        for i, s in enumerate(SPHERES):
            cx = ox - s[0]; cy = oy - s[1]; cz = oz - s[2]
            b = cx*dx + cy*dy + cz*dz
            disc = b*b - (cx*cx + cy*cy + cz*cz - s[3]*s[3])
            if disc > 0.0:
                sq = math.sqrt(disc)
                t = -b - sq
                if t < 1e-4:
                    t = -b + sq
                if 1e-4 < t < best:
                    best, bi = t, i
        if bi < 0:
            k = 0.5 * (dy + 1.0)
            Lr += tr * ((1-k) + k*0.5) * 0.6
            Lg += tg * ((1-k) + k*0.7) * 0.6
            Lb += tb * ((1-k) + k*1.0) * 0.6
            break
        s = SPHERES[bi]
        px = ox + dx*best; py = oy + dy*best; pz = oz + dz*best
        nx = (px - s[0]) / s[3]; ny = (py - s[1]) / s[3]; nz = (pz - s[2]) / s[3]
        Lr += tr*s[7]; Lg += tg*s[8]; Lb += tb*s[9]
        if s[7] + s[8] + s[9] > 0:
            break
        if rng.random() < s[10]:
            k = 2.0 * (dx*nx + dy*ny + dz*nz)
            dx -= k*nx; dy -= k*ny; dz -= k*nz
        else:
            gx, gy, gz = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
            gl = math.sqrt(gx*gx + gy*gy + gz*gz) or 1.0
            dx = nx + gx/gl; dy = ny + gy/gl; dz = nz + gz/gl
            dl = math.sqrt(dx*dx + dy*dy + dz*dz) or 1.0
            dx /= dl; dy /= dl; dz /= dl
        tr *= s[4]; tg *= s[5]; tb *= s[6]
        ox = px + nx*1e-4; oy = py + ny*1e-4; oz = pz + nz*1e-4
    return Lr, Lg, Lb

def render_row(y):
    rng = random.Random(y * 7919 + 1)
    fwd = norm((LOOK[0]-CAM[0], LOOK[1]-CAM[1], LOOK[2]-CAM[2]))
    right = norm(cross(fwd, (0, 1, 0)))
    up = cross(right, fwd)
    fov = math.tan(math.radians(40) / 2)
    aspect = W / H
    row = bytearray([0])                       # PNG filter byte
    for x in range(W):
        r = g = b = 0.0
        for _ in range(SPP):
            u = ((x + rng.random()) / W * 2 - 1) * fov * aspect
            v = (1 - (y + rng.random()) / H * 2) * fov
            d = norm((fwd[0]+u*right[0]+v*up[0],
                      fwd[1]+u*right[1]+v*up[1],
                      fwd[2]+u*right[2]+v*up[2]))
            lr, lg, lb = trace(CAM[0], CAM[1], CAM[2], d[0], d[1], d[2], rng)
            r += lr; g += lg; b += lb
        for c in (r, g, b):
            c /= SPP
            c = c / (1.0 + c)                  # tone map
            row.append(min(255, int((c ** (1/2.2)) * 255 + 0.5)))   # gamma
    return y, bytes(row)

def write_png(path, rows):
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)
    raw = b"".join(rows)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

if __name__ == "__main__":
    if len(sys.argv) >= 4:
        W, H, SPP = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    t0 = time.time()
    with Pool(os.cpu_count()) as pool:
        results = dict(pool.imap_unordered(render_row, range(H)))
    write_png("render.png", [results[y] for y in range(H)])
    print(f"{W}x{H} @ {SPP} spp on {os.cpu_count()} cores: {time.time()-t0:.1f}s")
