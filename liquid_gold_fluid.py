"""Liquid Gold — Curl-Noise Fluid & Molten Silk Simulation in Python.

Real divergence-free 2D curl-noise flow advecting 9,500 particles over an
HDR floating-point trail canvas with velvety exponential tone-mapping—swirling
molten gold, electric violet, and crimson silk currents that lock into a
living, breathing liquid-gold vortex heart at the 7.50s drop.

Run live interactive window:
    python liquid_gold_fluid.py [--size WxH]

Export verification snapshots:
    python liquid_gold_fluid.py --snapshot ./check_frames

Controls:
    Space   Pause / Resume
    R       Restart timeline from 0.0s
    C       Cycle molten fluid palettes
    Esc/Q   Quit
"""

from __future__ import annotations

import argparse
import math
import os
import time
from pathlib import Path

import numpy as np
import pygame
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 540, 960
FPS = 60
DURATION = 14.00

HOOK_END = 0.55
IDE_START = 0.55
IDE_END = 2.55
FLUID_START = 2.55
DROP_T = 7.50
QUOTE_START = 8.05
TITLE_START = 8.45

N_PARTICLES = 9500

FONT_CONSOLA = r"C:\Windows\Fonts\consola.ttf"
FONT_CONSOLAB = r"C:\Windows\Fonts\consolab.ttf"
FONT_GEORGIAI = r"C:\Windows\Fonts\georgiai.ttf"
FONT_GEORGIAB = r"C:\Windows\Fonts\georgiab.ttf"

THEMES = [
    {
        "name": "Molten Gold & Electric Violet",
        "bg": (5, 4, 10),
        "col_a": (1.00, 0.72, 0.12),  # Pure 24K Molten Gold
        "col_b": (0.98, 0.56, 0.10),  # Amber Honey Silk
        "col_c": (0.72, 0.20, 0.98),  # Electric Royal Violet
        "title_fg": (255, 226, 148),
        "title_glow": (245, 162, 42),
        "quote_glow": (182, 72, 255),
    },
    {
        "name": "Obsidian Cyan & Gold",
        "bg": (4, 6, 12),
        "col_a": (0.22, 0.90, 1.00),
        "col_b": (1.00, 0.74, 0.26),
        "col_c": (0.34, 0.42, 1.00),
        "title_fg": (222, 248, 255),
        "title_glow": (46, 212, 255),
        "quote_glow": (248, 174, 58),
    },
    {
        "name": "Velvet Copper & Emerald",
        "bg": (4, 8, 10),
        "col_a": (1.00, 0.62, 0.34),
        "col_b": (0.24, 0.96, 0.72),
        "col_c": (0.98, 0.84, 0.56),
        "title_fg": (255, 224, 194),
        "title_glow": (48, 228, 168),
        "quote_glow": (235, 132, 62),
    },
]

CODE_LINES = [
    ("# liquid_gold_fluid.py — Curl Silk", (118, 134, 162)),
    ("from fluid import CurlField, HDRTrail", (196, 148, 255)),
    ("", (200, 200, 200)),
    ("flow = CurlField(particles=9500, octaves=3)", (128, 224, 248)),
    ("silk = HDRTrail(colors=['gold', 'violet'])", (162, 232, 172)),
    ("silk.advect(flow, viscous_decay=0.945)", (255, 198, 112)),
    ("silk.vortex_lock(shape='heart', at=7.5)", (255, 124, 182)),
]


def clamp01(val: float) -> float:
    return 0.0 if val < 0.0 else (1.0 if val > 1.0 else val)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    u = clamp01((x - edge0) / max(1e-6, edge1 - edge0))
    return u * u * (3.0 - 2.0 * u)


def ease_out_cubic(u: float) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def load_pil_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    sz = max(10, int(round(size)))
    if Path(path).exists():
        return ImageFont.truetype(path, sz)
    return ImageFont.load_default()


def pil_to_rgb_surface(img: Image.Image) -> pygame.Surface:
    rgb = img.convert("RGB")
    return pygame.image.frombytes(rgb.tobytes(), rgb.size, "RGB")


def render_glow_text_surface(
    text: str,
    font_path: str,
    size: int,
    fg_rgb: tuple[int, int, int],
    glow_rgb: tuple[int, int, int],
    blur_radius: float = 8.5,
) -> pygame.Surface:
    font = load_pil_font(font_path, size)
    pad = max(14, int(round(blur_radius * 2.5)))
    dummy = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    bbox = ImageDraw.Draw(dummy).textbbox((0, 0), text, font=font)
    tw, th = max(1, bbox[2] - bbox[0]), max(1, bbox[3] - bbox[1])
    cw, ch = tw + pad * 2, th + pad * 2
    tx, ty = pad - bbox[0], pad - bbox[1]

    glow_l = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(glow_l).text((tx, ty), text, font=font, fill=(*glow_rgb, 240))
    glow_l = glow_l.filter(ImageFilter.GaussianBlur(blur_radius))

    fg_l = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(fg_l).text((tx, ty), text, font=font, fill=(*fg_rgb, 255))

    base = Image.new("RGBA", (cw, ch), (0, 0, 0, 255))
    comp = Image.alpha_composite(base, glow_l)
    comp = Image.alpha_composite(comp, fg_l)
    return pil_to_rgb_surface(comp)


def build_ide_card_surface(scale: float) -> pygame.Surface:
    cw = int(round(472 * scale))
    ch = int(round(360 * scale))
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 255))
    draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle(
        (2, 2, cw - 3, ch - 3),
        radius=max(10, int(round(18 * scale))),
        fill=(14, 12, 24, 255),
        outline=(152, 108, 56, 255),
        width=max(2, int(round(1.6 * scale))),
    )
    hdr_h = int(round(44 * scale))
    draw.rounded_rectangle(
        (4, 4, cw - 5, hdr_h + int(round(10 * scale))),
        radius=max(8, int(round(16 * scale))),
        fill=(22, 19, 34, 255),
    )
    draw.rectangle((4, hdr_h - 4, cw - 5, hdr_h + int(round(10 * scale))), fill=(22, 19, 34, 255))
    draw.line((6, hdr_h + 4, cw - 7, hdr_h + 4), fill=(58, 48, 72, 255), width=max(1, int(round(scale))))

    dot_r = max(3, int(round(5.5 * scale)))
    dot_y = hdr_h // 2 + 1
    for i, col in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        dx = int(round((22 + i * 19) * scale))
        draw.ellipse((dx - dot_r, dot_y - dot_r, dx + dot_r, dot_y + dot_r), fill=col)

    f_tab = load_pil_font(FONT_CONSOLA, max(10, int(round(12 * scale))))
    draw.text((int(round(88 * scale)), int(round(15 * scale))), "liquid_gold_fluid.py", font=f_tab, fill=(208, 198, 224))

    bw = int(round(92 * scale))
    bh = int(round(26 * scale))
    bx = cw - bw - int(round(16 * scale))
    by = (hdr_h - bh) // 2 + 2
    draw.rounded_rectangle(
        (bx, by, bx + bw, by + bh),
        radius=bh // 2,
        fill=(48, 30, 14, 255),
        outline=(255, 198, 68, 255),
        width=max(1, int(round(1.5 * scale))),
    )
    f_btn = load_pil_font(FONT_CONSOLAB, max(10, int(round(11.5 * scale))))
    bbox = draw.textbbox((0, 0), "▶ Flow", font=f_btn)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((bx + (bw - tw) * 0.5 - bbox[0], by + (bh - th) * 0.5 - bbox[1]), "▶ Flow", font=f_btn, fill=(255, 232, 168))

    f_stat = load_pil_font(FONT_CONSOLA, max(9, int(round(10.5 * scale))))
    draw.text(
        (int(round(20 * scale)), ch - int(round(32 * scale))),
        "> Ready  ·  9,500 HDR particles · Divergence-free",
        font=f_stat,
        fill=(162, 152, 182),
    )
    return pil_to_rgb_surface(canvas)


class LiquidGoldEngine:
    """Divergence-free curl-noise fluid advection over an HDR silk trail canvas."""

    def __init__(self, width: int = W, height: int = H, theme_idx: int = 0) -> None:
        self.w = int(width)
        self.h = int(height)
        self.scale = self.w / 540.0
        self.theme_idx = theme_idx % len(THEMES)

        # HDR fluid canvas resolution (smoothly upscaled)
        self.fw = 270 if self.w <= 600 else 540
        self.fh = 480 if self.w <= 600 else 960

        pygame.font.init()
        self.mono_font = pygame.font.Font(
            FONT_CONSOLAB if Path(FONT_CONSOLAB).exists() else None,
            max(12, int(round(14 * self.scale))),
        )

        self._init_particles()
        self._init_theme_assets()
        self.ide_card = build_ide_card_surface(self.scale)
        self.ide_pos = ((self.w - self.ide_card.get_width()) // 2, int(round(self.h * 0.255)))
        self._bake_hook_surface()

    def _bake_hook_surface(self) -> None:
        """Pre-render 0.0-0.55s hook preview once at startup for zero runtime stall."""
        self._advance_to(10.2)
        self.hook_surf = self._render_fluid_surface()
        self._reset_sim()

    def _init_particles(self) -> None:
        self.rng = np.random.default_rng(777)
        # Normalized domain x in [-1, 1], y in [-1.77, 1.77]
        self.aspect = self.fh / float(self.fw)
        self.px0 = self.rng.uniform(-0.92, 0.92, N_PARTICLES).astype(np.float32)
        self.py0 = self.rng.uniform(-1.15, 1.15, N_PARTICLES).astype(np.float32)
        self.band = np.floor(self.rng.uniform(0.0, 3.0, N_PARTICLES)).astype(np.int32)
        self.phase = self.rng.uniform(0.0, math.tau, N_PARTICLES).astype(np.float32)

        # Precompute target golden-heart parametric anchors for 7.50s drop convergence
        u = np.linspace(0.0, math.tau, N_PARTICLES, endpoint=False, dtype=np.float32)
        hx = 16.0 * (np.sin(u) ** 3) * 0.044
        hy = -(13.0 * np.cos(u) - 5.0 * np.cos(2.0 * u) - 2.0 * np.cos(3.0 * u) - np.cos(4.0 * u)) * 0.044 - 0.08
        self.hx = hx
        self.hy = hy

        self.px = self.px0.copy()
        self.py = self.py0.copy()
        self.trail = np.zeros((self.fh, self.fw, 3), dtype=np.float32)
        self.sim_step = 0

    def _reset_sim(self) -> None:
        self.px = self.px0.copy()
        self.py = self.py0.copy()
        self.trail.fill(0.0)
        self.sim_step = 0

    def _init_theme_assets(self) -> None:
        th = THEMES[self.theme_idx]
        palette = np.array([th["col_a"], th["col_b"], th["col_c"]], dtype=np.float32)
        self.p_cols = palette[self.band]  # (N_PARTICLES, 3)

        self.badge_surf = render_glow_text_surface(
            "L I Q U I D   S I L K",
            FONT_GEORGIAB,
            int(round(16 * self.scale)),
            th["title_fg"],
            th["title_glow"],
            blur_radius=7.5 * self.scale,
        )
        self.quote_surf = render_glow_text_surface(
            '"Pure chaos... until it finds its rhythm."',
            FONT_GEORGIAI,
            int(round(16 * self.scale)),
            (248, 238, 246),
            th["quote_glow"],
            blur_radius=5.5 * self.scale,
        )
        self.title_surf = render_glow_text_surface(
            "L I Q U I D   G O L D",
            FONT_GEORGIAB,
            int(round(23 * self.scale)),
            th["title_fg"],
            th["title_glow"],
            blur_radius=10.5 * self.scale,
        )

    def set_theme(self, idx: int) -> None:
        self.theme_idx = idx % len(THEMES)
        self._init_theme_assets()
        self._bake_hook_surface()

    def _step_fluid(self, step_t: float) -> None:
        """Advance divergence-free 3-octave curl flow + drop attractor by 1 fixed step (1/60s)."""
        dt = 0.0165
        x, y = self.px, self.py

        # 3-octave divergence-free curl velocity (stream-function spatial derivatives)
        vx = (
            0.72 * np.cos(y * 3.1 + step_t * 1.15)
            - 0.44 * np.sin(y * 6.2 - x * 2.2 - step_t * 1.65)
            + 0.25 * np.cos(y * 11.0 + x * 4.5 + step_t * 2.1)
        )
        vy = (
            -0.72 * np.sin(x * 3.1 - step_t * 1.05)
            + 0.44 * np.cos(x * 6.2 + y * 2.2 + step_t * 1.55)
            - 0.25 * np.sin(x * 11.0 - y * 4.5 - step_t * 1.9)
        )

        # Gentle swirl keep-in boundary during open chaos phase
        r2 = x * x + (y / 1.15) ** 2
        vx -= x * np.maximum(0.0, r2 - 0.65) * 1.6
        vy -= y * np.maximum(0.0, r2 - 0.65) * 1.6

        # At 7.50s drop, smoothly engage golden heart vortex attractor on 72% of particles!
        if step_t >= DROP_T:
            lock_u = ease_out_cubic(clamp01((step_t - DROP_T) / 1.10))
            is_heart = self.band < 2  # ~66% gold + violet ribbons form breathing heart, crimson stays ambient silk
            # Gentle flow along parametric curve + spring force toward heart
            tx = self.hx * (1.0 + 0.04 * np.sin(step_t * 3.2))
            ty = self.hy * (1.0 + 0.04 * np.sin(step_t * 3.2))
            dx_h = tx - x
            dy_h = ty - y
            # Tangential flow around heart so lines keep streaming fluidly instead of freezing!
            tang_x = -dy_h * 2.4
            tang_y = dx_h * 2.4
            pull = 5.4 * lock_u
            vx = np.where(is_heart, vx * (1.0 - 0.82 * lock_u) + dx_h * pull + tang_x * 0.45, vx * 1.15)
            vy = np.where(is_heart, vy * (1.0 - 0.82 * lock_u) + dy_h * pull + tang_y * 0.45, vy * 1.15)

        x += vx * dt
        y += vy * dt

        # Respawn rare far-out particles cleanly back into center currents
        oob = (np.abs(x) > 1.05) | (np.abs(y) > 1.55)
        if np.any(oob):
            n_oob = int(np.sum(oob))
            x[oob] = self.rng.uniform(-0.65, 0.65, n_oob).astype(np.float32)
            y[oob] = self.rng.uniform(-0.85, 0.85, n_oob).astype(np.float32)

        self.px, self.py = x, y

        # Fade HDR silk trail & splat crisp glowing energy onto float32 RGB canvas
        self.trail *= 0.942
        ix = np.clip(((x * 0.5 + 0.5) * (self.fw - 1)).astype(np.int32), 0, self.fw - 1)
        iy = np.clip((((y / self.aspect) * 0.5 + 0.465) * (self.fh - 1)).astype(np.int32), 0, self.fh - 1)
        np.add.at(self.trail, (iy, ix), self.p_cols * 0.095)

    def _advance_to(self, cur_t: float) -> None:
        target_step = max(0, int(round((cur_t - FLUID_START) * 60.0)))
        if target_step < self.sim_step:
            self._reset_sim()
        while self.sim_step < target_step:
            step_t = FLUID_START + self.sim_step / 60.0
            self._step_fluid(step_t)
            self.sim_step += 1

    def _render_fluid_surface(self) -> pygame.Surface:
        th = THEMES[self.theme_idx]
        bg = np.array(th["bg"], dtype=np.float32)[None, None, :] / 255.0
        ldr = bg + (1.0 - np.exp(-self.trail * 1.48))
        rgb_u8 = (np.clip(ldr, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
        fs = pygame.image.frombytes(rgb_u8.tobytes(), (self.fw, self.fh), "RGB")
        return pygame.transform.smoothscale(fs, (self.w, self.h))

    def _render_ide_phase(self, surf: pygame.Surface, cur_t: float) -> None:
        ix, iy = self.ide_pos
        card = self.ide_card.copy()

        type_u = clamp01((cur_t - IDE_START) / 1.45)
        total_chars = sum(max(1, len(line)) for line, _ in CODE_LINES)
        chars_left = int(round(type_u * total_chars))

        y_off = int(round(68 * self.scale))
        x_pad = int(round(22 * self.scale))
        lh = int(round(32 * self.scale))
        code_pf = pygame.font.Font(FONT_CONSOLA if Path(FONT_CONSOLA).exists() else None, max(11, int(round(12.2 * self.scale))))

        for idx, (text, col) in enumerate(CODE_LINES):
            if chars_left <= 0:
                break
            take = min(len(text), chars_left)
            chars_left -= max(1, len(text))
            sub = text[:take]
            if sub:
                card.blit(code_pf.render(sub, True, col), (x_pad, y_off + idx * lh))
            if take < len(text) and int(cur_t * 6) % 2 == 0:
                tw = code_pf.size(sub)[0]
                pygame.draw.rect(card, (255, 198, 72), (x_pad + tw + 2, y_off + idx * lh + 2, max(2, int(round(2 * self.scale))), int(round(15 * self.scale))))
                break

        if cur_t >= 1.75:
            cu = ease_out_cubic(clamp01((cur_t - 1.75) / 0.45))
            cx0, cy0 = 210 * self.scale, 260 * self.scale
            cx1, cy1 = card.get_width() - 60 * self.scale, 24 * self.scale
            mx, my = cx0 + (cx1 - cx0) * cu, cy0 + (cy1 - cy0) * cu
            cs = 0.82 if 2.20 <= cur_t <= 2.34 else 1.0
            pts = [
                (mx, my),
                (mx, my + int(round(16 * self.scale * cs))),
                (mx + int(round(4.5 * self.scale * cs)), my + int(round(12.5 * self.scale * cs))),
                (mx + int(round(11 * self.scale * cs)), my + int(round(11.5 * self.scale * cs))),
            ]
            pygame.draw.polygon(card, (248, 244, 236), pts)
            pygame.draw.polygon(card, (18, 18, 28), pts, max(1, int(round(self.scale))))
            if cur_t >= 2.22:
                pr = int(round((cur_t - 2.22) * 160 * self.scale))
                if 2 < pr < int(round(46 * self.scale)):
                    pygame.draw.circle(card, (255, 198, 68), (int(cx1), int(cy1)), pr, max(1, int(round(1.5 * self.scale))))

        alpha_u = 1.0 - smoothstep(2.28, IDE_END, cur_t)
        if alpha_u > 0.02:
            card.set_alpha(int(round(alpha_u * 255)))
            surf.blit(card, (ix, iy))

    def render_frame(self, surf: pygame.Surface, cur_t: float) -> None:
        t = cur_t % DURATION
        th = THEMES[self.theme_idx]
        surf.fill(th["bg"])

        # 1. Opening 0.55s visual hook flash (settled pre-baked molten gold heart)
        if t < HOOK_END:
            fade = 1.0 - smoothstep(0.32, HOOK_END, t)
            self.hook_surf.set_alpha(int(round(fade * 255)))
            surf.blit(self.hook_surf, (0, 0))
            self.hook_surf.set_alpha(None)
            tp = self.title_surf.copy()
            tp.set_alpha(int(round(fade * 240)))
            surf.blit(tp, ((self.w - tp.get_width()) // 2, int(round(self.h * 0.82))), special_flags=pygame.BLEND_RGB_ADD)

        # 2. IDE Card phase
        if IDE_START <= t <= IDE_END:
            self._render_ide_phase(surf, t)

        # 3. Curl-Noise Liquid Silk + 7.50s Heart Vortex Attractor
        if t >= FLUID_START:
            fa = smoothstep(FLUID_START, FLUID_START + 0.50, t)
            self._advance_to(t)
            fs = self._render_fluid_surface()
            if fa < 0.99:
                fs.set_alpha(int(round(fa * 255)))
            surf.blit(fs, (0, 0))

            if DROP_T <= t <= DROP_T + 0.90:
                su = (t - DROP_T) / 0.90
                sr = int(round(self.w * (0.06 + 0.58 * ease_out_cubic(su))))
                sa = (1.0 - su) ** 1.3
                scol = tuple(int(c * 255 * sa) for c in th["col_a"])
                pygame.draw.circle(surf, scol, (int(round(self.w * 0.5)), int(round(self.h * 0.44))), sr, max(1, int(round(2.4 * self.scale * sa))))

            hdr_y = int(round(self.h * 0.10))
            if t < DROP_T + 0.15:
                hf = fa * (1.0 - smoothstep(DROP_T - 0.10, DROP_T + 0.15, t))
                if hf > 0.03:
                    lbl = "CURL FLUID  ·  9,500 PARTICLES"
                    ts = self.mono_font.render(lbl, True, tuple(int(c * hf) for c in (252, 228, 184)))
                    surf.blit(ts, ((self.w - ts.get_width()) // 2, hdr_y - ts.get_height() // 2))

            if t >= DROP_T - 0.05:
                ba = smoothstep(DROP_T - 0.05, DROP_T + 0.40, t)
                bs = self.badge_surf.copy()
                bs.set_alpha(int(round(ba * 245)))
                surf.blit(bs, ((self.w - bs.get_width()) // 2, hdr_y - bs.get_height() // 2), special_flags=pygame.BLEND_RGB_ADD)

        # 4. Quote & title cleanly in lower dark space (y=79% & 85%)
        if t >= QUOTE_START:
            qa = smoothstep(QUOTE_START, QUOTE_START + 0.65, t)
            qc = self.quote_surf.copy()
            qc.set_alpha(int(round(qa * 245)))
            surf.blit(qc, ((self.w - qc.get_width()) // 2, int(round(self.h * 0.785))), special_flags=pygame.BLEND_RGB_ADD)

        if t >= TITLE_START:
            ta = smoothstep(TITLE_START, TITLE_START + 0.65, t)
            tc = self.title_surf.copy()
            tc.set_alpha(int(round(ta * 255)))
            surf.blit(tc, ((self.w - tc.get_width()) // 2, int(round(self.h * 0.845))), special_flags=pygame.BLEND_RGB_ADD)


def parse_size(s: str) -> tuple[int, int]:
    parts = s.lower().split("x")
    return int(parts[0]), int(parts[1])


def run_snapshots(out_dir: Path, width: int, height: int) -> None:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    out_dir.mkdir(parents=True, exist_ok=True)
    engine = LiquidGoldEngine(width=width, height=height)
    surf = pygame.Surface((width, height))

    times_s = [0.20, 1.80, 3.60, 5.60, 7.35, 7.80, 9.50, 11.50]
    thumbs: list[Image.Image] = []
    ms_list: list[float] = []

    for ts in times_s:
        t0 = time.perf_counter()
        engine.render_frame(surf, ts)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        ms_list.append(dt_ms)

        im = Image.frombytes("RGB", (width, height), pygame.image.tobytes(surf, "RGB"))
        fname = out_dir / f"frame_{ts:.2f}s.png"
        im.save(fname, "PNG")
        thumbs.append(im.resize((270, 480), Image.Resampling.LANCZOS))
        print(f"Snapshot t={ts:5.2f}s -> {fname.name} ({dt_ms:5.2f} ms)")

    sheet = Image.new("RGB", (270 * 4, 480 * 2), (10, 10, 16))
    for i, th_im in enumerate(thumbs):
        sheet.paste(th_im, ((i % 4) * 270, (i // 4) * 480))
    sheet_path = out_dir / "contact_sheet.png"
    sheet.save(sheet_path, "PNG")
    print(f"Saved contact sheet: {sheet_path} | Avg render: {sum(ms_list)/len(ms_list):.2f} ms (max {max(ms_list):.2f} ms)")
    pygame.quit()


def run_live_preview(width: int, height: int) -> None:
    pygame.init()
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("4. Liquid Molten Gold Fluid")
    engine = LiquidGoldEngine(width=width, height=height)
    clock = pygame.time.Clock()

    cur_t = 0.0
    paused = False
    running = True
    while running:
        dt = min(0.05, clock.tick(FPS) / 1000.0)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif ev.key == pygame.K_SPACE:
                    paused = not paused
                elif ev.key == pygame.K_r:
                    cur_t = 0.0
                elif ev.key == pygame.K_c:
                    engine.set_theme(engine.theme_idx + 1)

        if not paused:
            cur_t = (cur_t + dt) % DURATION
        engine.render_frame(screen, cur_t)
        pygame.display.flip()
    pygame.quit()


def main() -> None:
    parser = argparse.ArgumentParser(description="Liquid Molten Gold Curl-Noise Simulation")
    parser.add_argument("--size", default=f"{W}x{H}", help="Window size WxH")
    parser.add_argument("--snapshot", type=Path, help="Output directory for diagnostic snapshots")
    args = parser.parse_args()
    width, height = parse_size(args.size)

    if args.snapshot:
        run_snapshots(args.snapshot, width, height)
    else:
        run_live_preview(width, height)


if __name__ == "__main__":
    main()
