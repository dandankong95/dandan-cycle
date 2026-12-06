#!/usr/bin/env python3
"""아이콘·OG 이미지 생성 — 달빛 주기수첩 (단단콩)"""
import os, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
ROSE = (240, 121, 140)
ROSE_D = (217, 106, 125)
LAV = (169, 139, 232)
CREAM = (255, 247, 243)
PLUM = (74, 51, 80)
INK = (89, 69, 90)
FONT_B = "/workspace/fonts/NanumGothic-ExtraBold.ttf"
FONT_R = "/workspace/fonts/NanumGothic-Regular.ttf"


def grad(size, c1, c2, c3=None):
    try:
        import numpy as np
    except Exception:
        return Image.new("RGB", size, c1)
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.clip(xx / max(1, w - 1) * 0.7 + yy / max(1, h - 1) * 0.3, 0, 1)
    c1 = np.array(c1, dtype=np.float32); c2 = np.array(c2, dtype=np.float32)
    if c3 is None:
        arr = c1[None, None, :] + (c2 - c1)[None, None, :] * t[:, :, None]
    else:
        c3 = np.array(c3, dtype=np.float32)
        lo = np.clip(t * 2, 0, 1)[:, :, None]
        hi = np.clip((t - 0.5) * 2, 0, 1)[:, :, None]
        arr = np.where(t[:, :, None] < 0.5,
                       c1[None, None, :] + (c2 - c1)[None, None, :] * lo,
                       c2[None, None, :] + (c3 - c2)[None, None, :] * hi)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def moon(draw, cx, cy, r, col, bg):
    """crescent moon: 원 하나 그리고 오른쪽 위를 배경색 원으로 덮기"""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    ox, oy, orr = cx + r * 0.46, cy - r * 0.30, r * 0.92
    draw.ellipse([ox - orr, oy - orr, ox + orr, oy + orr], fill=bg)


def make_icon(size, maskable=False):
    S = size * 4
    base = grad((S, S), (255, 250, 246), (255, 219, 228), (232, 222, 255)).convert("RGBA")
    # 부드러운 빛
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-S * .25, -S * .32, S * .68, S * .52], fill=(255, 255, 255, 140))
    glow = glow.filter(ImageFilter.GaussianBlur(S * .06))
    base = Image.alpha_composite(base, glow)

    lyr = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lyr)
    scale = 0.78 if maskable else 0.92
    cx, cy, r = S * 0.5, S * 0.52, S * 0.30 * scale

    # 달 그림자
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    moon(sd, cx, cy + S * .012, r, (214, 120, 140, 70), (0, 0, 0, 0))
    sh = sh.filter(ImageFilter.GaussianBlur(S * .018))
    lyr = Image.alpha_composite(lyr, sh)

    m = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    md = ImageDraw.Draw(m)
    # 그라데이션 달: 장미색 단색 + 하이라이트
    md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ROSE + (255,))
    ox, oy, orr = cx + r * 0.46, cy - r * 0.30, r * 0.94
    md.ellipse([ox - orr, oy - orr, ox + orr, oy + orr], fill=(0, 0, 0, 0))
    lyr = Image.alpha_composite(lyr, m)

    d = ImageDraw.Draw(lyr)
    # 별 하나
    def star(x, y, rr, col):
        d.polygon([(x, y - rr), (x + rr * .28, y - rr * .28), (x + rr, y),
                   (x + rr * .28, y + rr * .28), (x, y + rr),
                   (x - rr * .28, y + rr * .28), (x - rr, y),
                   (x - rr * .28, y - rr * .28)], fill=col)
    star(cx + r * .98, cy - r * .78, S * .045 * scale, (255, 255, 255, 235))
    star(cx + r * 1.22, cy - r * .28, S * .026 * scale, (255, 255, 255, 185))

    # 아래 작은 점 세 개 (주기 점)
    for i, a in enumerate((190, 255, 150)):
        x = cx - S * .052 + i * S * .052
        d.ellipse([x - S * .011, cy + r * 1.42 - S * .011, x + S * .011, cy + r * 1.42 + S * .011],
                  fill=(255, 255, 255, a))

    base = Image.alpha_composite(base, lyr)

    if maskable:
        out = base.convert("RGB").resize((size, size), Image.LANCZOS)
        return out

    # 둥근 사각 마스크
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * .225), fill=255)
    base.putalpha(mask)
    return base.resize((size, size), Image.LANCZOS)


def make_og():
    W, H = 1200, 630
    im = grad((W, H), (255, 250, 246), (255, 222, 231), (234, 224, 255)).convert("RGBA")
    d = ImageDraw.Draw(im)
    # 우측 달
    lyr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lyr)
    ld.ellipse([W * .70, H * .16, W * 1.04, H * .94], fill=(255, 255, 255, 48))
    lyr = lyr.filter(ImageFilter.GaussianBlur(26))
    im = Image.alpha_composite(im, lyr)
    lyr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lyr)
    moon(ld, W * .80, H * .50, 118, ROSE + (255,), (0, 0, 0, 0))
    im = Image.alpha_composite(im, lyr)
    d = ImageDraw.Draw(im)

    fb = ImageFont.truetype(FONT_B, 34)
    ft = ImageFont.truetype(FONT_B, 74)
    fs = ImageFont.truetype(FONT_R, 27)
    fd = ImageFont.truetype(FONT_R, 23)

    d.text((78, 92), "단단콩 · 달빛 주기수첩", font=fb, fill=(150, 110, 130, 255))
    d.text((76, 160), "내 몸의 리듬을", font=ft, fill=PLUM)
    d.text((76, 244), "조용히 기록해요", font=ft, fill=ROSE_D)
    d.text((78, 356), "생리 예정일 · 배란 · 가임기 · PMS 자동 계산", font=fs, fill=INK)
    d.text((78, 398), "컨디션·증상·무드 원터치 기록 · 광고 없음 · 회원가입 없음", font=fs, fill=(124, 103, 128))
    d.rounded_rectangle([78, 470, 392, 540], radius=35, fill=(255, 255, 255, 210))
    d.text((110, 488), "기록은 이 폰에만 저장돼요", font=fd, fill=(200, 90, 112))
    im.convert("RGB").save(os.path.join(OUT, "og.png"), quality=92)


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)
    make_icon(192).save(os.path.join(OUT, "icons", "icon-192.png"))
    make_icon(512).save(os.path.join(OUT, "icons", "icon-512.png"))
    make_icon(512, maskable=True).save(os.path.join(OUT, "icons", "icon-maskable-512.png"))
    make_icon(180).save(os.path.join(OUT, "apple-touch-icon.png"))
    make_og()
    print("done")
