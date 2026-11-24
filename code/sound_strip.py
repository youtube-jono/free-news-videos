"""Draws the track strip for step 6: graphics, the SFX blip under each, the music bed and the voice.
Run after rendering: python3 code/sound_strip.py   ->  outputs/media/sound-tracks.svg"""
import subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "projects/animations"))
import build  # noqa: E402  (timings and the SFX list live in the build script)

OUT = ROOT / "outputs/media/sound-tracks.svg"
W, LABEL, LANE, GAP = 1000, 112, 64, 18
PX = (W - LABEL - 10) / build.DUR
GRAPHICS = [(0.0, 0.5, "card in"), (build.T_SWAP, 0.45, "swap"), (build.T_CIRCLE, 0.6, "circle"),
            (build.T_HOVER, 0.55, "hover"), (build.T_HL, 0.75, "highlight")]
COLORS = {"Graphics": "#f7512f", "SFX": "#111111", "Music": "#3b6ffd", "Voice": "#1e9e5a"}


def pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def envelope(sig: np.ndarray, y: float, color: str, peak: float) -> str:
    bins = int(W - LABEL - 10)
    chunks = np.array_split(sig[: int(build.DUR * 8000)], bins)
    bars = []
    for i, c in enumerate(chunks):
        h = max(1.0, float(np.abs(c).max()) / peak * (LANE / 2 - 4))
        bars.append(f'<rect x="{LABEL + i:.0f}" y="{y + LANE / 2 - h:.1f}" width="1" height="{2 * h:.1f}"/>')
    return f'<g fill="{color}">{"".join(bars)}</g>'


def main():
    sound = ROOT / "projects/sound/assets"
    voice, music = pcm(ROOT / "outputs/media/animations-9x16.mp4"), pcm(sound / "music-bed.mp3")
    lanes = ["Graphics", "SFX", "Music", "Voice"]
    H = 40 + len(lanes) * (LANE + GAP)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Inter,system-ui,sans-serif">',
             f'<rect width="{W}" height="{H}" rx="14" fill="#fbfaf7"/>']
    for s in range(0, int(build.DUR) + 1, 2):
        x = LABEL + s * PX
        parts.append(f'<line x1="{x:.1f}" y1="8" x2="{x:.1f}" y2="{H - 30}" stroke="#e5e5e5"/>'
                     f'<text x="{x:.1f}" y="{H - 10}" font-size="15" fill="#6b6b6b" text-anchor="middle">{s}s</text>')
    for i, name in enumerate(lanes):
        y = 10 + i * (LANE + GAP)
        parts.append(f'<text x="12" y="{y + LANE / 2 + 5}" font-size="20" font-weight="700" fill="#111">{name}</text>')
        if name == "Graphics":
            for t, d, lab in GRAPHICS:
                parts.append(f'<rect x="{LABEL + t * PX:.1f}" y="{y + 8}" width="{max(d * PX, 14 + 8.6 * len(lab)):.1f}" height="{LANE - 16}" rx="8" fill="{COLORS[name]}"/>'
                             f'<text x="{LABEL + t * PX + 6:.1f}" y="{y + LANE / 2 + 5}" font-size="15" font-weight="700" fill="#fff">{lab}</text>')
        elif name == "SFX":
            for t, f, d, _ in build.SFX:
                parts.append(f'<rect x="{LABEL + t * PX:.1f}" y="{y + 14}" width="{max(d * PX, 6):.1f}" height="{LANE - 28}" rx="5" fill="{COLORS[name]}"/>'
                             f'<text x="{LABEL + t * PX:.1f}" y="{y + LANE + 4}" font-size="14" fill="#444">{f[:-4]}</text>')
        else:
            parts.append(envelope(music if name == "Music" else voice, y, COLORS[name], float(np.abs(voice).max())))  # same scale: the bed reads as quiet
    parts.append(f'<text x="{W - 12}" y="{10 + 2 * (LANE + GAP) + 16}" font-size="15" fill="#6b6b6b" text-anchor="end">bed about 19 dB under the voice</text>')
    parts.append("</svg>")
    OUT.write_text("".join(parts))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
