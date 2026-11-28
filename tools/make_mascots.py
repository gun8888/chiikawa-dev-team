"""오리지널 마스코트 idle.png(256x256, 투명 배경)를 도형으로 그려 assets/characters/<이름>/에 저장한다.

    python tools/make_mascots.py
필요: pip install pillow
공통 스타일: 둥근 몸, 굵은 외곽선, 작은 점 눈, 파스텔 색.
좌표는 256 기준. 4배 크기로 그린 뒤 줄여서 외곽선을 부드럽게 한다.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "assets" / "characters"
SIZE, K = 256, 4
LINE = "#3b3340"


def box(x, y, w, h):
    return [x * K, y * K, (x + w) * K, (y + h) * K]


def oval(im, color, x, y, w, h, width=6):
    ImageDraw.Draw(im).ellipse(box(x, y, w, h), fill=color, outline=LINE if width else None, width=width * K)


def corner_caps(im, pts, width, color=LINE):
    """두꺼운 선의 끝·꼭짓점을 둥글게 메운다."""
    r = width * K / 2
    for x, y in pts:
        ImageDraw.Draw(im).ellipse([x * K - r, y * K - r, x * K + r, y * K + r], fill=color)


def poly(im, color, pts, width=6):
    """외곽선을 변 가운데에 둥근 이음으로 그린다(Pillow 기본 외곽선은 안쪽으로만 그려져 모서리가 뜬다)."""
    d, xy = ImageDraw.Draw(im), [(x * K, y * K) for x, y in pts]
    d.polygon(xy, fill=color)
    d.line(xy + xy[:1], fill=LINE, width=width * K, joint="curve")
    corner_caps(im, pts[:1], width)  # 시작점 이음은 joint가 처리하지 않는다


def dot(im, x, y, r=5):
    oval(im, LINE, x - r, y - r, 2 * r, 2 * r, 0)


def arc(im, x, y, w, h, start, span, width=5):
    """start/span: 3시 방향에서 반시계 방향 각도(도)."""
    ImageDraw.Draw(im).arc(box(x, y, w, h), -(start + span), -start, fill=LINE, width=width * K)


def chord(im, color, x, y, w, h, start, span, width=6):
    d = ImageDraw.Draw(im)
    d.chord(box(x, y, w, h), -(start + span), -start, fill=color, outline=LINE if width else None, width=width * K)


def line(im, x1, y1, x2, y2, width=6, color=LINE):
    ImageDraw.Draw(im).line([x1 * K, y1 * K, x2 * K, y2 * K], fill=color, width=width * K)
    corner_caps(im, [(x1, y1), (x2, y2)], width, color)


def tilted_oval(im, color, cx, cy, rx, ry, deg, width=6):
    """(cx, cy)를 중심으로 deg만큼(시계 방향) 기운 타원."""
    a = math.radians(deg)
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    poly(im, color, pts, width)


def mole(im):
    """리서처: 동그란 안경, 움츠린 작은 두더지, 돋보기."""
    oval(im, "#d8b896", 50, 78, 156, 150)              # 몸(목 없이 낮게 움츠림)
    oval(im, "#ead3bb", 88, 150, 80, 64, 0)            # 배
    oval(im, "#f2a7b0", 116, 136, 24, 16)              # 코
    oval(im, "#ffffff", 76, 100, 44, 44)               # 안경
    oval(im, "#ffffff", 136, 100, 44, 44)
    line(im, 120, 120, 136, 120, 5)
    dot(im, 98, 122)
    dot(im, 158, 122)
    oval(im, "#d8b896", 82, 176, 34, 26)               # 앞발(가슴 앞으로 모음)
    line(im, 166, 190, 196, 214, 9)                    # 돋보기 손잡이
    oval(im, "#cfeaf7", 140, 152, 46, 46)              # 돋보기 렌즈
    oval(im, "#d8b896", 152, 182, 30, 24)              # 돋보기를 쥔 발


def bird(im):
    """기획자: 종이비행기 볏, 날개 펼친 작은 새, 웃는 얼굴."""
    poly(im, "#ffffff", [(128, 22), (104, 84), (128, 70), (152, 84)])   # 종이비행기 볏
    line(im, 128, 26, 128, 70, 4)
    tilted_oval(im, "#8ec9e8", 62, 140, 26, 50, 35)                     # 펼친 날개
    tilted_oval(im, "#8ec9e8", 194, 140, 26, 50, -35)
    oval(im, "#b4def2", 62, 72, 132, 136)              # 몸
    oval(im, "#e3f4fb", 92, 140, 72, 58, 0)            # 배
    dot(im, 106, 118)
    dot(im, 150, 118)
    poly(im, "#f7c271", [(118, 130), (138, 130), (128, 144)], 4)        # 부리
    arc(im, 112, 136, 32, 22, 200, 140)                # 웃는 입
    oval(im, "#f6b7c4", 82, 128, 18, 12, 0)            # 볼
    oval(im, "#f6b7c4", 156, 128, 18, 12, 0)
    line(im, 112, 206, 108, 226, 6, "#e0a050")         # 발
    line(im, 144, 206, 148, 226, 6, "#e0a050")


def star(im):
    """스펙 담당: 번개 꼬리 별 생물, 입 크게 벌린 기합 얼굴."""
    poly(im, "#f9d65c", [(170, 170), (216, 156), (196, 186), (238, 178), (196, 224), (206, 196), (166, 204)])  # 번개 꼬리
    cx, cy = 124, 132
    pts = [(cx + (96 if i % 2 == 0 else 50) * math.sin(math.pi * i / 5),
            cy - (96 if i % 2 == 0 else 50) * math.cos(math.pi * i / 5)) for i in range(10)]
    poly(im, "#fbe89a", pts, 8)                        # 별 몸(둥근 모서리)
    dot(im, 104, 112)
    dot(im, 144, 112)
    line(im, 94, 98, 110, 104, 4)                      # 힘준 눈썹
    line(im, 154, 98, 138, 104, 4)
    oval(im, "#c9505c", 104, 124, 40, 42)              # 크게 벌린 입
    oval(im, "#f2939b", 112, 146, 24, 16, 0)           # 혀


def bear(im):
    """개발자: 렌치를 든 듬직한 곰, 반쯤 감은 진지한 눈."""
    oval(im, "#6b78ad", 58, 30, 44, 44)                # 귀
    oval(im, "#6b78ad", 154, 30, 44, 44)
    oval(im, "#6b78ad", 40, 120, 176, 120)             # 몸
    oval(im, "#6b78ad", 56, 44, 144, 120)              # 머리
    oval(im, "#c9cfe6", 100, 108, 56, 42)              # 주둥이
    oval(im, LINE, 120, 112, 16, 11, 0)                # 코
    for x in (94, 148):                                # 반쯤 감은 눈: 눈꺼풀 선 + 아래 반달
        line(im, x - 10, 94, x + 10, 94, 5)
        chord(im, LINE, x - 6, 88, 12, 12, 180, 180, 0)
    line(im, 186, 70, 186, 196, 16)                    # 렌치 손잡이(외곽선)
    line(im, 186, 70, 186, 196, 8, "#cfd5de")
    head = Image.new("RGBA", im.size)                  # 렌치 머리는 따로 그려 입을 파낸 뒤 얹는다(귀가 보이게)
    oval(head, "#cfd5de", 164, 44, 44, 44)
    ImageDraw.Draw(head).rectangle(box(178, 38, 16, 24), fill=(0, 0, 0, 0))
    line(head, 178, 47, 178, 62, 6)
    line(head, 194, 47, 194, 62, 6)
    line(head, 178, 62, 194, 62, 6)
    im.alpha_composite(head)
    oval(im, "#6b78ad", 164, 150, 44, 40)              # 렌치를 쥔 앞발


def turtle(im):
    """QA: 찻잔 든 거북이, 연두색 등껍질, 눈 감은 평온한 얼굴."""
    oval(im, "#e7dcb8", 52, 196, 40, 30)               # 발
    oval(im, "#e7dcb8", 164, 196, 40, 30)
    chord(im, "#bfe3a0", 40, 96, 176, 196, 0, 180)     # 등껍질(돔)
    line(im, 40, 194, 216, 194, 6)
    poly(im, "#a6d486", [(108, 120), (148, 120), (162, 156), (128, 180), (94, 156)], 5)  # 등껍질 무늬
    oval(im, "#efe6c6", 18, 70, 92, 84)                # 머리
    arc(im, 40, 102, 18, 12, 180, 180, 4)              # 감은 눈(아래로 둥근 선)
    arc(im, 72, 102, 18, 12, 180, 180, 4)
    arc(im, 54, 118, 20, 14, 200, 140, 4)              # 작은 미소
    oval(im, "#f6c9b8", 30, 116, 14, 9, 0)             # 볼
    oval(im, "#f6c9b8", 86, 116, 14, 9, 0)
    arc(im, 116, 156, 28, 26, 270, 180, 6)             # 찻잔 손잡이
    chord(im, "#ffffff", 74, 120, 56, 70, 180, 180)    # 찻잔
    line(im, 74, 155, 130, 155, 6)
    arc(im, 114, 124, 10, 20, 90, 180, 3)              # 김(머리와 겹치지 않게 오른쪽)
    arc(im, 126, 120, 10, 20, 270, 180, 3)
    oval(im, "#e7dcb8", 64, 170, 30, 24)               # 찻잔 든 앞발


MASCOTS = {"chiikawa": mole, "hachiware": bird, "usagi": star, "rakko": bear, "kurimanju": turtle}


def main():
    for name, draw in MASCOTS.items():
        im = Image.new("RGBA", (SIZE * K, SIZE * K))
        draw(im)
        path = OUT / name / "idle.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        im.resize((SIZE, SIZE), Image.LANCZOS).save(path)
        print(f"생성: {path.relative_to(OUT.parent.parent)}")


if __name__ == "__main__":
    main()
