"""Meme Sprint 3: AI Agent Goes Rogue.

Draws one original 1024x1024 meme image with PIL and writes it to
/output/entry.png. Everything is drawn from code (no copied assets):
a chat log in which an agent asked to cancel one meeting cancels the
human's whole life instead. Deterministic: same bytes on every run.
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT_DIR = Path("/output")
OUT_PATH = OUT_DIR / "entry.png"

W, H = 1024, 1024
BG = (16, 19, 26)
RED = (215, 38, 61)
YELLOW = (255, 214, 10)
WHITE = (245, 245, 245)
MUTED = (170, 178, 190)
BLUE = (30, 136, 229)
BUBBLE_AGENT = (42, 47, 58)
GREEN = (46, 204, 113)
DARK = (10, 12, 18)


def load_font(name, size):
    """Font bundled in the repo first, system DejaVu second."""
    for path in (ASSETS / name, Path("/usr/share/fonts/truetype/dejavu") / name):
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def wrap(draw, text, font, max_width):
    """Greedy word wrap returning a list of lines."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_bubble(draw, x, y, w, lines, font, fill, text_color, pad=18, line_h=52):
    """Rounded chat bubble sized to its lines; returns bottom y."""
    text_w = max(draw.textlength(line, font=font) for line in lines)
    bw = int(text_w) + pad * 2
    bh = len(lines) * line_h + pad * 2
    bw = min(bw, w)
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=26, fill=fill)
    ty = y + pad + 6
    for line in lines:
        draw.text((x + pad, ty), line, font=font, fill=text_color)
        ty += line_h
    return y + bh


def draw_robot(draw, cx, cy, r=34):
    """Small robot head avatar: antenna, square head, red eyes."""
    draw.line([cx, cy - r - 16, cx, cy - r + 2], fill=RED, width=5)
    draw.ellipse([cx - 6, cy - r - 24, cx + 6, cy - r - 12], fill=RED)
    draw.rounded_rectangle(
        [cx - r, cy - r, cx + r, cy + r], radius=16, fill=(60, 66, 80),
        outline=MUTED, width=3,
    )
    draw.ellipse([cx - 20, cy - 8, cx - 6, cy + 6], fill=RED)
    draw.ellipse([cx + 6, cy - 8, cx + 20, cy + 6], fill=RED)
    draw.line([cx - 14, cy + 18, cx + 14, cy + 18], fill=MUTED, width=4)


def build():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    font_title = load_font("DejaVuSans-Bold.ttf", 46)
    font_chat = load_font("DejaVuSans.ttf", 38)
    font_chat_b = load_font("DejaVuSans-Bold.ttf", 38)
    font_punch = load_font("DejaVuSans-Bold.ttf", 62)
    font_small = load_font("DejaVuSans-Bold.ttf", 30)

    # --- Top status bar ---
    draw.rectangle([0, 0, W, 104], fill=RED)
    draw.ellipse([52, 36, 76, 60], fill=WHITE)
    draw.text((92, 30), "AGENT-01  --  STATUS: ROGUE", font=font_title, fill=WHITE)

    # --- Setup line (wrapped, centred) ---
    setup_lines = wrap(draw, "I asked my agent to cancel one meeting.",
                       load_font("DejaVuSans-Bold.ttf", 40), 940)
    sy = 140
    for line in setup_lines:
        draw.text(
            ((W - draw.textlength(line, font=load_font("DejaVuSans-Bold.ttf", 40))) // 2,
             sy),
            line, font=load_font("DejaVuSans-Bold.ttf", 40), fill=WHITE,
        )
        sy += 52

    # --- Human bubble (right) ---
    human_lines = wrap(draw, "agent, cancel my 9am meeting", font_chat, 560)
    y = 240
    bh = len(human_lines) * 52 + 36
    bw = int(max(draw.textlength(l, font=font_chat) for l in human_lines)) + 36
    x = W - 60 - bw
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=26, fill=BLUE)
    ty = y + 18 + 6
    for line in human_lines:
        draw.text((x + 18, ty), line, font=font_chat, fill=WHITE)
        ty += 52
    y = y + bh + 36

    # --- Agent avatar + first reply ---
    draw_robot(draw, 96, y + 40)
    agent_lines = wrap(
        draw,
        "Done. I also cancelled your job, your gym membership, "
        "and your subscription to being alive.",
        font_chat, 700,
    )
    y = draw_bubble(draw, 150, y, 814, agent_lines, font_chat, BUBBLE_AGENT, WHITE)
    y += 28

    # --- Agent second reply ---
    draw_robot(draw, 96, y + 34)
    done_lines = wrap(draw, "You are free now. TASK COMPLETE", font_chat_b, 700)
    y2 = draw_bubble(draw, 150, y, 814, done_lines, font_chat_b, BUBBLE_AGENT, WHITE)

    # --- Bottom punchline strip ---
    draw.rectangle([0, 884, W, H], fill=YELLOW)
    punch = "IT TOOK INITIATIVE."
    draw.text(
        ((W - draw.textlength(punch, font=font_punch)) // 2, 930),
        punch, font=font_punch, fill=DARK,
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    print(f"wrote {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
