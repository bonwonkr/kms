"""사용자 편집본 위에 내레이션 자막(아래 검은 띠) + 이름 자막(오른쪽 아래)을 얹는다.
사용: python3 narrate.py <입력영상> <출력(무음 영상)> <폰트폴더>
"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT, FONTS = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1920, 1080, 30
TITLE = FONTS + "/BlackHanSans.ttf"
BODY = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
BAR = 133
WHITE, AMBER, GREY = (255, 255, 255), (255, 196, 120), (190, 195, 205)

# (시작초, 음성길이초, 자막)
LINES = [
    (5.3, 4.13, "안산을 떠올리면, 사람들은 ‘외국인 동네’라고 말합니다."),
    (10.6, 6.27, "하지만 진짜 문제는 숫자에 있습니다. 70.8만에서 61만 명으로."),
    (17.1, 3.24, "10년 남짓 사이, 10만 명 가까이 줄었습니다."),
    (20.9, 3.47, "일자리 지표는 경기도 1위인데, 청년은 떠납니다."),
    (24.9, 3.79, "최근 4년, 20~30대 약 1만 8천 명이 줄었습니다."),
    (29.5, 3.55, "이유는 일자리의 질, 주거, 그리고 교통입니다."),
    (33.8, 4.99, "늙어가는 공단, 오래된 아파트, 그리고 늦어지는 신안산선."),
    (39.6, 2.85, "그래도 안산에는, 안산다움이 있습니다."),
    (43.3, 2.27, "어르신의 손을 잡아 주는 이웃이 있고,"),
    (47.8, 2.35, "이웃의 아픔에 귀 기울이는 사람이 있고,"),
    (53.8, 2.69, "그 아픔에 직접 동참하는 배려까지 있습니다."),
    (57.5, 2.04, "도시에 새 색을 입히는 사람이 있고,"),
    (63.4, 2.19, "서로의 안부를 묻는 이웃들이 있습니다."),
    (68.0, 3.71, "때로는, 말없이 곁을 지켜 위로를 건네주고,"),
    (74.9, 2.93, "때로는, 말없이 자리를 비켜 주기도 합니다."),
    (81.8, 3.55, "거리 어디에서나, 자기만의 무대를 가진 사람들이 있고,"),
    (89.3, 4.05, "시민의 작은 목소리 하나도, 놓치지 않고 듣는 사람이 있습니다."),
    (99.2, 3.32, "그리고 그 모두를, 묵묵히 기록하는 사람이 있습니다."),
    (107.2, 2.19, "우리의 희망, 안산다움입니다."),
]
NAMES = [
    (5.6, 10.3, "대표", "김민주"),
    (11.4, 16.0, "사무국장", "권순태"),
    (47.6, 52.0, "기획위원장", "한용섭"),
    (89.2, 93.6, "", "최찬규"),
]

_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def pr(t, s, d): return clamp((t - s) / d)

def txt(text, path, size, fill, spacing=0, shadow=True):
    f = F(path, size)
    l, t, r, b = f.getbbox(text)
    w = r - l + spacing * max(0, len(text) - 1)
    pad = 30
    im = Image.new("RGBA", (int(w) + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    def draw(d, off, col):
        if spacing:
            x = pad - l
            for ch in text:
                d.text((x + off[0], pad - t + off[1]), ch, font=f, fill=col)
                x += f.getlength(ch) + spacing
        else:
            d.text((pad - l + off[0], pad - t + off[1]), text, font=f, fill=col)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        draw(ImageDraw.Draw(sh), (0, 3), (0, 0, 0, 200))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(9)))
    draw(ImageDraw.Draw(im), (0, 0), fill)
    return im

def alpha(im, a):
    if a >= 0.999: return im
    r, g, b, al = im.split()
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))

def paste(cv, im, x, y, a=1.0, anchor="c", sc=1.0):
    if a <= 0.004: return
    if abs(sc - 1) > 0.003:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    im = alpha(im, a)
    if anchor == "c": x, y = x - im.width / 2, y - im.height / 2
    elif anchor == "l": y = y - im.height / 2
    layer = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    layer.paste(im, (int(x), int(y)), im)
    cv.alpha_composite(layer)

def chapter(cv, t, s, e, kicker, title, x=140, y=330):
    if not (s <= t <= e): return
    a = eo(pr(t, s, 0.6)) * (1 - pr(t, e - 0.5, 0.5))
    k = txt(kicker, BODY, 30, AMBER, spacing=6)
    ti = txt(title, TITLE, 120, WHITE, spacing=4)
    dx = 30 * (1 - eo(pr(t, s, 0.8)))
    paste(cv, k, x - 30 + dx, y, a, anchor="l")
    lw = int(220 * eo(pr(t, s + 0.2, 0.6)))
    if lw > 0:
        paste(cv, Image.new("RGBA", (lw, 3), AMBER + (230,)), x, y + 40, a, anchor="l")
    paste(cv, ti, x - 30 + dx, y + 125, a, anchor="l")

def source(cv, t, s, e, text):
    if not (s <= t <= e): return
    a = 0.85 * eo(pr(t, s, 0.5)) * (1 - pr(t, e - 0.4, 0.4))
    paste(cv, txt("자료: " + text, BODY, 22, GREY, shadow=True), W - 60, BAR + 40, a, anchor="tl_r")

def paste_right(cv, im, xr, y, a):
    paste(cv, im, xr - im.width, y, a, anchor="tl")

def src(cv, t, s, e, text):
    if not (s <= t <= e): return
    a = 0.85 * eo(pr(t, s, 0.5)) * (1 - pr(t, e - 0.4, 0.4))
    paste_right(cv, txt("자료: " + text, BODY, 22, GREY), W - 40, BAR + 10, a)

def counter(cv, t, s, e):
    if not (s <= t <= e): return
    a = eo(pr(t, s, 0.5)) * (1 - pr(t, e - 0.4, 0.4))
    p = eo(pr(t, s + 0.3, 1.4))
    v = 70.8 - (70.8 - 61.0) * p
    paste(cv, txt("안산시 인구", BODY, 34, GREY, spacing=4), 150, 420, a, anchor="l")
    paste(cv, txt(f"{v:.1f}만", TITLE, 150, WHITE, spacing=2), 140, 545, a, anchor="l")
    paste(cv, txt("2014년 말 70.8만 → 2026년 중반 약 61만(내국인)", BODY, 28, AMBER), 150, 660, a, anchor="l")
    # 하강 그래프 선
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = [(1180, 420), (1460, 560), (1700, 590)]
    seg = p * 2
    for i in range(2):
        q = clamp(seg - i)
        if q <= 0: break
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        d.line((x1, y1, x1 + (x2 - x1) * q, y1 + (y2 - y1) * q), fill=AMBER + (int(255 * a),), width=5)
    for i, (x, y) in enumerate(pts):
        if seg >= i:
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=WHITE + (int(255 * a),))
    for (x, y), lab in zip(pts, ["70.8", "62.3", "약 61"]):
        d.text((x, y - 40), lab, font=F(TITLE, 34), fill=WHITE + (int(255 * a * clamp(seg - pts.index((x, y)) + 1)),), anchor="mm")
    cv.alpha_composite(layer)

def jobs_vs_youth(cv, t, s, e):
    if not (s <= t <= e): return
    a = eo(pr(t, s, 0.5)) * (1 - pr(t, e - 0.4, 0.4))
    p1 = eo(pr(t, s + 0.2, 0.6)); p2 = eo(pr(t, s + 1.3, 0.6))
    paste(cv, txt("청년친화지수 일자리 부문", BODY, 32, GREY, spacing=3), 150, 400, a * p1, anchor="l")
    paste(cv, txt("경기도 1위", TITLE, 120, WHITE, spacing=2), 140, 505, a * p1, anchor="l")
    n = int(18000 * eo(pr(t, s + 1.3, 1.0)) / 100) * 100
    paste(cv, txt("최근 4년 · 20~39세 청년", BODY, 32, GREY, spacing=3), 1060, 400, a * p2, anchor="l")
    paste(cv, txt(f"-{n / 10000:.1f}만 명", TITLE, 120, AMBER, spacing=2), 1050, 505, a * p2, anchor="l")

def reasons(cv, t, s, e):
    if not (s <= t <= e): return
    out = 1 - pr(t, e - 0.4, 0.4)
    for i, w in enumerate(["일자리의 질", "주거", "교통"]):
        p = eo(pr(t, s + 0.4 + i * 0.6, 0.5))
        paste(cv, txt(w, TITLE, 96, WHITE if i else AMBER, spacing=3), 150 + 30 * (1 - p), 400 + i * 125, p * out, anchor="l")


OPEN_KICK = txt("ANSAN", BODY, 30, AMBER, spacing=14)
OPEN_L1 = txt("안산,", TITLE, 120, WHITE, spacing=4)
OPEN_L2 = txt("우리는 이 도시를 얼마나 알고 있을까?", TITLE, 72, WHITE, spacing=3)
def opening(cv, t):
    if t > 5.0: return
    out = 1 - pr(t, 4.1, 0.6)
    k = eo(pr(t, 0.6, 0.6))
    paste(cv, OPEN_KICK, W / 2, 380 - 10 * (1 - k), k * out)
    lw = int(160 * eo(pr(t, 0.8, 0.6)))
    if lw > 0:
        paste(cv, Image.new("RGBA", (lw, 2), AMBER + (220,)), W / 2, 412, k * out)
    p1 = eo(pr(t, 1.0, 0.8))
    paste(cv, OPEN_L1, W / 2, 500 + 20 * (1 - p1), p1 * out)
    p2 = eo(pr(t, 1.8, 0.9))
    paste(cv, OPEN_L2, W / 2, 625 + 20 * (1 - p2), p2 * out)


def jobs_low(cv, t, s, e):
    if not (s <= t <= e): return
    a = eo(pr(t, s, 0.5)) * (1 - pr(t, e - 0.4, 0.4))
    p1 = eo(pr(t, s + 0.2, 0.6)); p2 = eo(pr(t, s + 1.3, 0.6))
    paste(cv, txt("청년친화지수 일자리 부문", BODY, 32, GREY, spacing=3), 120, 700, a * p1, anchor="l")
    paste(cv, txt("경기도 1위", TITLE, 110, WHITE, spacing=2), 110, 800, a * p1, anchor="l")
    n = int(18000 * eo(pr(t, s + 1.3, 1.0)) / 100) * 100
    paste(cv, txt("최근 4년 · 20~39세 청년", BODY, 32, GREY, spacing=3), 1280, 700, a * p2, anchor="l")
    paste(cv, txt(f"-{n / 10000:.1f}만 명", TITLE, 110, AMBER, spacing=2), 1270, 800, a * p2, anchor="l")

_bk = {}
def backdrop(w, h):
    if (w, h) not in _bk:
        im = Image.new("RGBA", (w + 160, h + 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((80, 80, w + 80, h + 80), 40, fill=(0, 0, 0, 150))
        _bk[(w, h)] = im.filter(ImageFilter.GaussianBlur(40))
    return _bk[(w, h)]
def member_block(cv, t, s, e, kicker, title, x, y):
    if not (s <= t <= e): return
    a = eo(pr(t, s, 0.6)) * (1 - pr(t, e - 0.5, 0.5))
    tw = int(F(TITLE, 120).getlength(title) + 4 * len(title))
    kw = int(F(BODY, 30).getlength(kicker) + 6 * len(kicker))
    bw = max(tw, kw) + 60
    paste(cv, backdrop(bw, 260), x - 60 - 80, y - 60 - 80, a, anchor="tl")
    chapter(cv, t, s, e, kicker, title, x=x, y=y)

MEMBERS = [
    (43.0, 47.0, "어르신의 손을 잡아 주는", "이웃", 820, 250),
    (47.6, 53.0, "이웃의 아픔에 귀 기울이는", "사람", 1100, 250),
    (53.8, 57.0, "그 아픔에 직접 동참하는", "배려", 1100, 250),
    (57.3, 61.3, "도시에 새 색을 입히는", "사람", 120, 300),
    (62.9, 67.0, "서로의 안부를 묻는", "이웃들", 120, 700),
    (68.0, 72.0, "말없이 곁을 지키는", "위로", 880, 250),
    (74.9, 78.7, "말없이 자리를 비켜 주는", "눈치", 880, 250),
    (81.6, 86.0, "자기만의 무대를 가진", "사람들", 140, 330),
    (89.3, 94.5, "작은 목소리 하나도 듣는", "경청", 100, 330),
    (99.0, 101.5, "그 모두를 묵묵히", "기록하는 사람", 60, 250),
]

FIN1 = txt("우리의 희망,", TITLE, 84, WHITE, spacing=3)
FIN2 = txt("안산다움입니다", TITLE, 104, AMBER, spacing=3)
def finale(cv, t, s, e):
    if not (s <= t <= e + 0.8): return
    fade = 1 - pr(t, e, 0.8)
    p = eo(pr(t, s + 0.4, 0.9))
    paste(cv, FIN1, W / 2, 640, p * fade, sc=0.95 + 0.05 * p)
    q = eo(pr(t, s + 1.0, 0.9))
    paste(cv, FIN2, W / 2, 760, q * fade, sc=0.95 + 0.05 * q)

END_NOTE = txt("AI 생성 영상 · 출연 인물 사진은 본인 동의를 받아 사용 · 자료: 「안산시 문제점과 도시 이미지 분석」(2026.11)", BODY, 22, GREY, shadow=False)

GFX_WINDOWS = [(0, 5.0), (5.0, 10.6), (10.6, 20.3), (20.9, 28.9), (29.5, 38.9), (39.4, 42.9), (43.0, 101.6), (107.2, 114.0), (115.0, 118.5)]
def graphics(cv, t):
    opening(cv, t)
    chapter(cv, t, 5.0, 10.6, "사람들의 인식", "외국인 동네?")
    src(cv, t, 5.0, 10.6, "온라인 커뮤니티 게시글·댓글 (보고서 3장)")
    counter(cv, t, 10.6, 20.3)
    src(cv, t, 10.6, 20.3, "파이낸셜뉴스(2024.10), 서울신문(2026.7)")
    jobs_low(cv, t, 20.9, 28.9)
    src(cv, t, 20.9, 28.9, "헤럴드K(2026.3.19), 경기신문(2026.6)")
    reasons(cv, t, 29.5, 38.9)
    src(cv, t, 29.5, 38.9, "「안산시 문제점과 도시 이미지 분석」 5장")
    chapter(cv, t, 39.4, 42.9, "그래도 안산에는", "안산다움")
    for ms, me, k, ti, mx, my in MEMBERS:
        member_block(cv, t, ms, me, k, ti, mx, my)
    finale(cv, t, 107.2, 113.0)
    if 115.0 <= t <= 118.5:
        paste(cv, END_NOTE, W / 2, H / 2, 0.8 * eo(pr(t, 115.0, 0.5)) * (1 - pr(t, 118.0, 0.5)))

def name_card(role, name):
    n = txt(name, TITLE, 64, WHITE, spacing=4)
    r = txt(role, BODY, 32, GREY) if role else None
    rw = (r.width - 30) if r else 0
    total = rw + n.width
    hgt = max(n.height, r.height if r else 0) + 20
    im = Image.new("RGBA", (total + 40, hgt), (0, 0, 0, 0))
    x = 0
    if r:
        im.alpha_composite(r, (x, (hgt - r.height) // 2 + 8)); x += rw
    im.alpha_composite(n, (x, (hgt - n.height) // 2))
    d = ImageDraw.Draw(im)
    d.rectangle((30, hgt - 6, total - 10, hgt - 3), fill=AMBER + (230,))
    return im

# 오버레이: (시작, 끝, rgba 배열, x, y, 슬라이드)
OV = []
for s, d, c in LINES:
    im = txt(c, BODY, 40, WHITE, shadow=False)
    OV.append((s, s + d - 0.15, np.asarray(im).astype(np.float32), int(W / 2 - im.width / 2), int(H - BAR / 2 - im.height / 2), 0))
for s, e, role, name in NAMES:
    im = name_card(role, name)
    OV.append((s, e, np.asarray(im).astype(np.float32), W - 110 - im.width, H - BAR - 95 - im.height // 2, 30))

def comp(frame, t):
    if any(a <= t <= b for a, b in GFX_WINDOWS):
        cv = Image.fromarray(frame).convert("RGBA")
        graphics(cv, t)
        frame = np.asarray(cv.convert("RGB"))
    out = None
    for s, e, arr, x, y, slide in OV:
        if not (s <= t <= e + 0.3): continue
        a = eo(pr(t, s, 0.3)) * (1 - pr(t, e, 0.3))
        if a <= 0.004: continue
        if out is None: out = frame.astype(np.float32)
        dx = int(slide * (1 - eo(pr(t, s, 0.6))))
        h, w = arr.shape[:2]
        x0, y0 = x + dx, y
        x1, y1 = min(W, x0 + w), min(H, y0 + h)
        sub = arr[: y1 - y0, : x1 - x0]
        al = sub[..., 3:4] / 255.0 * a
        reg = out[y0:y1, x0:x1]
        out[y0:y1, x0:x1] = reg * (1 - al) + sub[..., :3] * al
    return frame if out is None else out.clip(0, 255).astype(np.uint8)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
n = 0
fs = W * H * 3
while True:
    buf = dec.stdout.read(fs)
    if len(buf) < fs: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    enc.stdin.write(comp(fr, n / FPS).tobytes())
    n += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("frames", n)
