#!/usr/bin/env python3
"""
VR-Style viewer (no headset needed)

Shows a 3D scene as two side-by-side images (one per eye), the same layout
VR headsets use, and lets you look around with the mouse.

This is a standalone demo. It does NOT run Roblox in VR.

Controls
  Mouse .............. look around
  W A S D ............ move
  Space / Shift ...... up / down
  R .................. reset view
  F .................. toggle mouse capture
  Esc ................ quit
"""

import math
import sys

import pygame

# ---- Settings ---------------------------------------------------------------
EYE_W, EYE_H = 640, 720          # size of one eye image
IPD = 0.064                      # distance between eyes, meters
FOV_DEG = 90.0
MOUSE_SENS = 0.0025
MOVE_SPEED = 3.0
FPS = 60

# ---- Scene: list of colored boxes (x, y, z, sx, sy, sz, color) --------------
BOXES = [
    (0, 0.5, -4, 1, 1, 1, (220, 70, 70)),
    (-2.5, 0.75, -6, 1.5, 1.5, 1.5, (70, 160, 230)),
    (2.5, 0.5, -5, 1, 1, 1, (240, 200, 60)),
    (0, 1.5, -9, 2, 3, 2, (150, 110, 230)),
    (-5, 1, -3, 1, 2, 1, (80, 200, 120)),
    (5, 1, -2, 1, 2, 1, (240, 130, 60)),
]
GRID_HALF = 12
GRID_STEP = 1.0


class Camera:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x, self.y, self.z = 0.0, 1.6, 2.0
        self.yaw = 0.0      # left/right
        self.pitch = 0.0    # up/down

    def basis(self):
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        forward = (-sy * cp, sp, -cy * cp)
        right = (cy, 0.0, -sy)
        # up = right x forward (gives +Y when looking level)
        up = (
            right[1] * forward[2] - right[2] * forward[1],
            right[2] * forward[0] - right[0] * forward[2],
            right[0] * forward[1] - right[1] * forward[0],
        )
        return forward, right, up


def world_to_cam(p, cam_pos, fwd, right, up):
    dx = p[0] - cam_pos[0]
    dy = p[1] - cam_pos[1]
    dz = p[2] - cam_pos[2]
    return (
        dx * right[0] + dy * right[1] + dz * right[2],
        dx * up[0] + dy * up[1] + dz * up[2],
        dx * fwd[0] + dy * fwd[1] + dz * fwd[2],
    )


def project(c, focal):
    x, y, z = c
    if z <= 0.05:
        return None
    return (EYE_W / 2 + x / z * focal, EYE_H / 2 - y / z * focal)


def box_faces(x, y, z, sx, sy, sz):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    v = [
        (x - hx, y - hy, z - hz), (x + hx, y - hy, z - hz),
        (x + hx, y + hy, z - hz), (x - hx, y + hy, z - hz),
        (x - hx, y - hy, z + hz), (x + hx, y - hy, z + hz),
        (x + hx, y + hy, z + hz), (x - hx, y + hy, z + hz),
    ]
    return [
        (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4),
        (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4),
    ], v


def shade(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


def draw_eye(surface, cam, eye_offset, focal):
    fwd, right, up = cam.basis()
    # Eye position is shifted along the camera's right vector.
    eye = (
        cam.x + right[0] * eye_offset,
        cam.y + right[1] * eye_offset,
        cam.z + right[2] * eye_offset,
    )
    surface.fill((30, 34, 48))
    # Sky gradient
    for i in range(0, EYE_H // 2, 4):
        t = i / (EYE_H / 2)
        col = (int(40 + 30 * t), int(60 + 40 * t), int(100 + 60 * t))
        pygame.draw.rect(surface, col, (0, i, EYE_W, 4))

    # Floor grid
    n = int(GRID_HALF / GRID_STEP)
    for i in range(-n, n + 1):
        a = i * GRID_STEP
        for p1, p2 in (
            ((a, 0, -GRID_HALF), (a, 0, GRID_HALF)),
            ((-GRID_HALF, 0, a), (GRID_HALF, 0, a)),
        ):
            c1 = world_to_cam(p1, eye, fwd, right, up)
            c2 = world_to_cam(p2, eye, fwd, right, up)
            s1 = project(c1, focal) if c1[2] > 0.05 else None
            s2 = project(c2, focal) if c2[2] > 0.05 else None
            if s1 and s2:
                pygame.draw.line(surface, (90, 100, 120), s1, s2, 1)

    # Boxes, far to near
    items = []
    for bx, by, bz, sx, sy, sz, col in BOXES:
        faces, verts = box_faces(bx, by, bz, sx, sy, sz)
        cam_verts = [world_to_cam(v, eye, fwd, right, up) for v in verts]
        items.append((cam_verts, faces, col))
    items.sort(key=lambda it: -sum(v[2] for v in it[0]) / 8)

    light = (0.4, 0.8, 0.5)
    for cam_verts, faces, col in items:
        for f in faces:
            pts3 = [cam_verts[i] for i in f]
            if any(p[2] <= 0.05 for p in pts3):
                continue
            pts = [project(p, focal) for p in pts3]
            # Simple flat shading from face normal (approximate)
            a, b, c = pts3[0], pts3[1], pts3[2]
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            d = abs((nx * light[0] + ny * light[1] + nz * light[2]) / ln)
            pygame.draw.polygon(surface, shade(col, 0.45 + 0.55 * d), pts)
            pygame.draw.polygon(surface, shade(col, 0.3), pts, 1)


def main():
    pygame.init()
    screen = pygame.display.set_mode((EYE_W * 2, EYE_H))
    pygame.display.set_caption("VR-Style (no headset)")
    clock = pygame.time.Clock()
    eye_surf = pygame.Surface((EYE_W, EYE_H))
    font = pygame.font.SysFont(None, 24)

    cam = Camera()
    capture = True
    pygame.event.set_grab(True)
    pygame.mouse.set_visible(False)
    focal = (EYE_W / 2) / math.tan(math.radians(FOV_DEG) / 2)
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    cam.reset()
                elif event.key == pygame.K_f:
                    capture = not capture
                    pygame.event.set_grab(capture)
                    pygame.mouse.set_visible(not capture)
            elif event.type == pygame.MOUSEMOTION and capture:
                cam.yaw -= event.rel[0] * MOUSE_SENS
                cam.pitch -= event.rel[1] * MOUSE_SENS
                cam.pitch = max(-math.pi / 2 + 0.05, min(math.pi / 2 - 0.05, cam.pitch))

        keys = pygame.key.get_pressed()
        fwd, right, _ = cam.basis()
        fx, fz = fwd[0], fwd[2]
        flen = math.hypot(fx, fz) or 1.0
        fx, fz = fx / flen, fz / flen
        rx, rz = right[0], right[2]
        mx = mz = my = 0.0
        if keys[pygame.K_w]:
            mx += fx; mz += fz
        if keys[pygame.K_s]:
            mx -= fx; mz -= fz
        if keys[pygame.K_d]:
            mx += rx; mz += rz
        if keys[pygame.K_a]:
            mx -= rx; mz -= rz
        if keys[pygame.K_SPACE]:
            my += 1
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            my -= 1
        step = MOVE_SPEED * dt
        cam.x += mx * step
        cam.z += mz * step
        cam.y += my * step

        draw_eye(eye_surf, cam, -IPD / 2, focal)
        screen.blit(eye_surf, (0, 0))
        draw_eye(eye_surf, cam, IPD / 2, focal)
        screen.blit(eye_surf, (EYE_W, 0))
        hint = font.render("Mouse: look | WASD: move | F: mouse on/off | R: reset | Esc: quit", True, (255, 255, 255))
        screen.blit(hint, (12, EYE_H - 28))
        pygame.display.flip()

    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
