# Liquid Gold — Curl-Noise Fluid Silk

> Divergence-free 2D curl-noise fluid simulation advecting 9,500 HDR molten-gold & electric-violet particles into a breathing heart vortex in Python.

![Python](https://img.shields.io/badge/Python-3.15-3776AB?style=flat-square&logo=python&logoColor=white)
![Pygame-CE](https://img.shields.io/badge/Pygame--CE-2.5.8-00D4FF?style=flat-square)
[![Instagram](https://img.shields.io/badge/Instagram-%40shubham.devlog-E4405F?style=flat-square&logo=instagram&logoColor=white)](https://www.instagram.com/shubham.devlog/)

---

## Highlights

- **Divergence-Free Curl Flow:** Computes multi-octave 2D stream-function curl velocities to advect `9,500` vectorized NumPy fluid particles with silky liquid turbulence.
- **HDR Trail Tone-Mapping:** Accumulates particle ribbons onto a `float32` HDR RGB trail buffer rendered smoothly with exponential curve `1 - exp(-trail)`.
- **Vortex Heart Attractor (`7.50s`):** Locks 24K molten-gold currents into a living, breathing heart rim while electric-violet silk streams continue swirling around it (`--snapshot` & `--size WxH` supported).

---

## Tech Stack

- **Python 3.15** · **Pygame-CE 2.5.8** · **NumPy** · **Pillow (PIL)**

## Quick Start

```bash
git clone https://github.com/shubham-bramhane/liquid_gold_fluid.git
cd liquid_gold_fluid
pip install pygame-ce numpy pillow
```

### Run Live Preview

```bash
python liquid_gold_fluid.py
```

---

## Keyboard Controls

| Key | Action |
| --- | --- |
| `C` | Cycle molten fluid palettes |
| `Space` | Pause / Resume animation |
| `R` | Restart timeline from `0.0s` |
| `Esc` / `Q` | Quit live preview |

## Project Files

| File | Purpose |
| --- | --- |
| `liquid_gold_fluid.py` | Curl-noise particle advection engine, HDR tone-mapper & IDE intro sequence |

---

## Connect

Built by **Shubham Bramhane** — follow **[@shubham.devlog](https://www.instagram.com/shubham.devlog/)** on Instagram and **[@shubham.devlog](https://www.youtube.com/@shubham.devlog)** on YouTube for more Python creative coding & 3D particle reels.
