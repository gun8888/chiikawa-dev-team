"""오리지널 마스코트 idle.png(256x256, 투명 배경)를 도형으로 그려 assets/characters/<이름>/에 저장한다.

    python tools/make_mascots.py
공통 스타일: 둥근 몸, 굵은 외곽선, 작은 점 눈, 파스텔 색.
"""
import math
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen, QPolygonF

OUT = Path(__file__).resolve().parent.parent / "assets" / "characters"
SIZE = 256
LINE = QColor("#3b3340")


def pen(p, width=6):
    p.setPen(QPen(LINE, width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))


def oval(p, color, x, y, w, h, width=6):
    pen(p, width)
    p.setBrush(QColor(color) if color else Qt.NoBrush)
    p.drawEllipse(QRectF(x, y, w, h))


def poly(p, color, pts, width=6):
    pen(p, width)
    p.setBrush(QColor(color))
    p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in pts]))


def dot(p, x, y, r=5):
    p.setPen(Qt.NoPen)
    p.setBrush(LINE)
    p.drawEllipse(QPointF(x, y), r, r)


def arc(p, x, y, w, h, start, span, width=5):
    pen(p, width)
    p.setBrush(Qt.NoBrush)
    p.drawArc(QRectF(x, y, w, h), int(start * 16), int(span * 16))


def line(p, x1, y1, x2, y2, width=6, color=None):
    p.setPen(QPen(QColor(color) if color else LINE, width, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(x1, y1), QPointF(x2, y2))


def mole(p):
    """리서처: 동그란 안경, 움츠린 작은 두더지, 돋보기."""
    oval(p, "#d8b896", 50, 78, 156, 150)              # 몸(목 없이 낮게 움츠림)
    oval(p, "#ead3bb", 88, 150, 80, 64, 0)            # 배
    oval(p, "#f2a7b0", 116, 136, 24, 16)              # 코
    oval(p, "#ffffff", 76, 100, 44, 44)               # 안경
    oval(p, "#ffffff", 136, 100, 44, 44)
    line(p, 120, 120, 136, 120, 5)
    dot(p, 98, 122)
    dot(p, 158, 122)
    oval(p, "#d8b896", 82, 176, 34, 26)               # 앞발(가슴 앞으로 모음)
    line(p, 166, 190, 196, 214, 9)                    # 돋보기 손잡이
    oval(p, "#cfeaf7", 140, 152, 46, 46)              # 돋보기 렌즈
    oval(p, "#d8b896", 152, 182, 30, 24)              # 돋보기를 쥔 발


def bird(p):
    """기획자: 종이비행기 볏, 날개 펼친 작은 새, 웃는 얼굴."""
    poly(p, "#ffffff", [(128, 22), (104, 84), (128, 70), (152, 84)])   # 종이비행기 볏
    line(p, 128, 26, 128, 70, 4)
    for side in (-1, 1):                                                 # 펼친 날개
        p.save()
        p.translate(128 + side * 66, 140)
        p.rotate(side * -35)
        oval(p, "#8ec9e8", -26, -50, 52, 100)
        p.restore()
    oval(p, "#b4def2", 62, 72, 132, 136)              # 몸
    oval(p, "#e3f4fb", 92, 140, 72, 58, 0)            # 배
    dot(p, 106, 118)
    dot(p, 150, 118)
    poly(p, "#f7c271", [(118, 130), (138, 130), (128, 144)], 4)         # 부리
    arc(p, 112, 136, 32, 22, 200, 140)                # 웃는 입
    oval(p, "#f6b7c4", 82, 128, 18, 12, 0)            # 볼
    oval(p, "#f6b7c4", 156, 128, 18, 12, 0)
    line(p, 112, 206, 108, 226, 6, "#e0a050")         # 발
    line(p, 144, 206, 148, 226, 6, "#e0a050")


def star(p):
    """스펙 담당: 번개 꼬리 별 생물, 입 크게 벌린 기합 얼굴."""
    poly(p, "#f9d65c", [(170, 170), (216, 156), (196, 186), (238, 178), (196, 224), (206, 196), (166, 204)])  # 번개 꼬리
    cx, cy = 124, 132
    pts = [(cx + (96 if i % 2 == 0 else 50) * math.sin(math.pi * i / 5),
            cy - (96 if i % 2 == 0 else 50) * math.cos(math.pi * i / 5)) for i in range(10)]
    poly(p, "#fbe89a", pts, 8)                        # 별 몸(둥근 모서리)
    dot(p, 104, 112)
    dot(p, 144, 112)
    line(p, 94, 98, 110, 104, 4)                      # 힘준 눈썹
    line(p, 154, 98, 138, 104, 4)
    oval(p, "#c9505c", 104, 124, 40, 42)              # 크게 벌린 입
    oval(p, "#f2939b", 112, 146, 24, 16, 0)           # 혀


def bear(p):
    """개발자: 렌치를 든 듬직한 곰, 반쯤 감은 진지한 눈."""
    oval(p, "#6b78ad", 58, 30, 44, 44)                # 귀
    oval(p, "#6b78ad", 154, 30, 44, 44)
    oval(p, "#6b78ad", 40, 120, 176, 120)             # 몸
    oval(p, "#6b78ad", 56, 44, 144, 120)              # 머리
    oval(p, "#c9cfe6", 100, 108, 56, 42)              # 주둥이
    oval(p, LINE.name(), 120, 112, 16, 11, 0)         # 코
    for x in (94, 148):                               # 반쯤 감은 눈: 눈꺼풀 선 + 아래 반달
        line(p, x - 10, 94, x + 10, 94, 5)
        p.setPen(Qt.NoPen)
        p.setBrush(LINE)
        p.drawChord(QRectF(x - 6, 88, 12, 12), 180 * 16, 180 * 16)
    line(p, 186, 70, 186, 196, 16)                    # 렌치 손잡이(외곽선)
    line(p, 186, 70, 186, 196, 8, "#cfd5de")
    head = QPainterPath()
    head.addEllipse(QPointF(186, 66), 22, 22)
    jaw = QPainterPath()
    jaw.addRect(QRectF(178, 38, 16, 24))
    pen(p)
    p.setBrush(QColor("#cfd5de"))
    p.drawPath(head.subtracted(jaw))                  # 렌치 머리(입 벌린 C자)
    oval(p, "#6b78ad", 164, 150, 44, 40)              # 렌치를 쥔 앞발


def turtle(p):
    """QA: 찻잔 든 거북이, 연두색 등껍질, 눈 감은 평온한 얼굴."""
    oval(p, "#e7dcb8", 52, 196, 40, 30)               # 발
    oval(p, "#e7dcb8", 164, 196, 40, 30)
    pen(p)
    p.setBrush(QColor("#bfe3a0"))
    p.drawChord(QRectF(40, 96, 176, 196), 0, 180 * 16)  # 등껍질(돔)
    line(p, 40, 194, 216, 194, 6)
    poly(p, "#a6d486", [(108, 120), (148, 120), (162, 156), (128, 180), (94, 156)], 5)  # 등껍질 무늬
    oval(p, "#efe6c6", 18, 70, 92, 84)                # 머리
    arc(p, 40, 102, 18, 12, 180, 180, 4)              # 감은 눈(아래로 둥근 선)
    arc(p, 72, 102, 18, 12, 180, 180, 4)
    arc(p, 54, 118, 20, 14, 200, 140, 4)              # 작은 미소
    oval(p, "#f6c9b8", 30, 116, 14, 9, 0)             # 볼
    oval(p, "#f6c9b8", 86, 116, 14, 9, 0)
    arc(p, 116, 156, 28, 26, 270, 180, 6)             # 찻잔 손잡이
    pen(p)
    p.setBrush(QColor("#ffffff"))
    p.drawChord(QRectF(74, 120, 56, 70), 180 * 16, 180 * 16)  # 찻잔
    line(p, 74, 155, 130, 155, 6)
    arc(p, 114, 124, 10, 20, 90, 180, 3)              # 김(머리와 겹치지 않게 오른쪽)
    arc(p, 126, 120, 10, 20, 270, 180, 3)
    oval(p, "#e7dcb8", 64, 170, 30, 24)               # 찻잔 든 앞발


MASCOTS = {"chiikawa": mole, "hachiware": bird, "usagi": star, "rakko": bear, "kurimanju": turtle}


def main():
    for name, draw in MASCOTS.items():
        img = QImage(SIZE, SIZE, QImage.Format_ARGB32)
        img.fill(Qt.transparent)
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        draw(p)
        p.end()
        path = OUT / name / "idle.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        assert img.save(str(path)), f"저장 실패: {path}"
        print(f"생성: {path.relative_to(OUT.parent.parent)}")


if __name__ == "__main__":
    main()
