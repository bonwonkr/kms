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
    (0.8, 3.97, "안산, 우리는 이 도시를 얼마나 알고 있을까요?"),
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
