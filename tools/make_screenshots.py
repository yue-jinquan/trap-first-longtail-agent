#!/usr/bin/env python3
"""Render README screenshots from a pipeline run (sample mode by default).

Every image is stamped SAMPLE DATA when built from fictional tokens.
Re-run after a live run by adapting `result` construction if desired.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from PIL import Image, ImageDraw, ImageFont

from longtail.agent import AgentConfig, run_agent
from longtail.report import render_terminal
from longtail.sample_data import sample_tokens

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "screenshots")


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def terminal_png(result):
    text = render_terminal(result, True, "built-in fictional sample set",
                           ["No changes since the previous run."])
    lines = text.splitlines()[:34]
    img = Image.new("RGB", (1280, 860), (18, 20, 24))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1280, 44], fill=(38, 42, 50))
    d.text((18, 12), "long-tail research agent - python3 main.py --sample",
           font=font("DejaVuSansMono.ttf", 17), fill=(220, 225, 235))
    y = 60
    for line in lines:
        color = (235, 238, 245)
        if "SAMPLE DATA" in line:
            color = (255, 205, 80)
        elif "AVOID" in line:
            color = (255, 120, 110)
        elif "RESEARCH CANDIDATE" in line:
            color = (120, 230, 150)
        d.text((18, y), line[:118], font=font("DejaVuSansMono.ttf", 16), fill=color)
        y += 23
    img.save(os.path.join(OUT, "terminal.png"))


def table_png(result):
    img = Image.new("RGB", (1280, 720), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((40, 30), "Long-Tail Token Research Report",
           font=font("DejaVuSans-Bold.ttf", 34), fill=(20, 24, 32))
    d.rectangle([40, 86, 1240, 132], fill=(255, 243, 205), outline=(224, 195, 106))
    d.text((56, 98), "SAMPLE DATA - fictional tokens, not real market data",
           font=font("DejaVuSans-Bold.ttf", 20), fill=(120, 90, 10))
    headers = ["#", "Token", "Market cap", "Vol 24h", "7d", "Opportunity", "Risk", "Verdict"]
    xs = [40, 85, 450, 585, 700, 795, 960, 1035]
    y = 165
    for x, h in zip(xs, headers):
        d.text((x, y), h, font=font("DejaVuSans-Bold.ttf", 19), fill=(60, 66, 78))
    y += 38
    for i, s in enumerate(result.ranked, 1):
        t = s.token
        cells = [str(i), f"{t.name} ({t.symbol})", f"${t.market_cap_usd/1e6:.1f}M",
                 f"${t.volume_24h_usd/1e6:.1f}M", f"{t.change_7d_pct:+.1f}%",
                 f"{s.opportunity_score:.0f}", f"{s.risk_score:.0f}", s.verdict]
        for x, c in zip(xs, cells):
            color = (192, 57, 43) if c.startswith("AVOID") else (24, 28, 36)
            if c.startswith("RESEARCH"):
                color = (30, 140, 70)
            size = 15 if x == xs[-1] else 18
            d.text((x, y), c, font=font("DejaVuSans.ttf", size), fill=color)
        # score bars
        d.rectangle([795, y + 24, 795 + s.opportunity_score, y + 30], fill=(46, 158, 91))
        d.rectangle([960, y + 24, 960 + s.risk_score * 0.6, y + 30], fill=(192, 57, 43))
        y += 52
    d.text((40, y + 16), "Trap-first screening: rejects illiquid / pumped / concentrated tokens before ranking.",
           font=font("DejaVuSans.ttf", 19), fill=(70, 76, 88))
    img.save(os.path.join(OUT, "html-report.png"))


def avoid_png(result):
    s = next(x for x in result.ranked if x.verdict.startswith("AVOID"))
    img = Image.new("RGB", (1280, 720), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((40, 30), f"Why the agent says AVOID: {s.token.name} ({s.token.symbol})",
           font=font("DejaVuSans-Bold.ttf", 30), fill=(160, 40, 30))
    d.text((40, 82), "SAMPLE DATA - fictional token, shown to demonstrate the risk model",
           font=font("DejaVuSans-Bold.ttf", 19), fill=(120, 90, 10))
    y = 140
    for flag in s.risk_flags:
        d.text((56, y), f"!  {flag}", font=font("DejaVuSans.ttf", 21), fill=(40, 44, 54))
        y += 42
    y += 18
    d.text((40, y), f"Opportunity {s.opportunity_score:.0f}/100   Risk {s.risk_score:.0f}/100   Verdict: {s.verdict}",
           font=font("DejaVuSans-Bold.ttf", 23), fill=(20, 24, 32))
    img.save(os.path.join(OUT, "avoid-detail.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    result = run_agent(sample_tokens(), AgentConfig(), sample_mode=True)
    terminal_png(result)
    table_png(result)
    avoid_png(result)
    print("wrote", sorted(os.listdir(OUT)))
