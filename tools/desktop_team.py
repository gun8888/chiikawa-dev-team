"""바탕화면 위에 팀 5명을 띄우고, --all이면 docs의 `## [대사]`를 말풍선으로 순서대로 보여 준다.

    python tools/desktop_team.py          # 대기 동작만
    python tools/desktop_team.py --all    # 대사 재생
필요: pip install PySide6
"""
import ctypes
import math
import sys
import threading
import time

from PySide6.QtCore import QPoint, QRect, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QWidget

from speak import SOUNDS, load_table, play_mapped
from team_script import build, duration, read_docs

CAST = [("치이카와", "chiikawa", "#f7d6e0"), ("하치와레", "hachiware", "#a8c8ec"),
        ("우사기", "usagi", "#f6e7a1"), ("랏코", "rakko", "#c9b8a6"), ("쿠리만쥬", "kurimanju", "#d9a066")]
ASSETS = SOUNDS.parent / "assets" / "characters"
SLOT, BODY, BUBBLE_W, BUBBLE_H = 130, 100, 280, 150  # 칸 너비, 캐릭터 크기, 말풍선 영역


def sound_secs(files):
    """있는 소리 파일 길이의 합(초). Windows MCI로 잰다. 없거나 못 재면 0."""
    if sys.platform != "win32":
        return 0
    mci, total = ctypes.windll.winmm.mciSendStringW, 0
    for f in files:
        if not (SOUNDS / f).exists() or mci(f'open "{SOUNDS / f}" type mpegvideo alias len', None, 0, None):
            continue
        buf = ctypes.create_unicode_buffer(32)
        mci("set len time format milliseconds", None, 0, None)
        mci("status len length", buf, 32, None)
        mci("close len", None, 0, None)
        total += int(buf.value or 0) / 1000
    return total


class Team(QWidget):
    def __init__(self, steps):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(SLOT * len(CAST), BUBBLE_H + BODY + 40)
        area = QApplication.primaryScreen().availableGeometry()  # 작업 표시줄을 뺀 영역
        self.move(area.center().x() - self.width() // 2, area.bottom() - self.height())
        self.pix = {}
        for _, en, _ in CAST:
            p = QPixmap(str(ASSETS / en / "idle.png"))
            if not p.isNull():
                self.pix[en] = p.scaled(BODY, BODY, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.steps = steps
        self.secs = [sound_secs(s.sounds) for s in steps]
        self.idx, self.gen, self.drag = -1, 0, None
        self.t0 = time.monotonic()
        tick = QTimer(self, interval=33)
        tick.timeout.connect(self.update)
        tick.start()
        self.restart()

    # ---- 대사 진행 ----
    def restart(self):
        self.gen += 1  # 이전 재생의 예약된 next를 무효로 만든다
        self.idx = -1
        if self.steps:
            self.next(self.gen)

    def next(self, gen):
        if gen != self.gen:
            return
        self.idx += 1
        if self.idx >= len(self.steps):
            self.idx = -1  # 다 읽으면 다시 대기 동작만
            return
        step = self.steps[self.idx]
        files = [f for f in step.sounds if (SOUNDS / f).exists()]
        if files:  # shortcut: 재생 중 '다시 재생'을 누르면 이전 소리는 끝까지 나온다
            threading.Thread(target=play_mapped, args=(files,), daemon=True).start()
        ms = int(duration(step, self.secs[self.idx]) * 1000)
        QTimer.singleShot(ms, lambda: self.next(gen))

    # ---- 그리기 ----
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        t = time.monotonic() - self.t0
        speaker = self.steps[self.idx].name if self.idx >= 0 else None
        for i, (ko, en, color) in enumerate(CAST):
            cx = SLOT * i + SLOT // 2
            talking = ko == speaker
            size = int(BODY * 1.15) if talking else BODY
            dy = -abs(math.sin(t * 9)) * 12 if talking else math.sin(t * 2 + i) * 3
            top = int(self.height() - size - 8 + dy)
            rect = QRect(cx - size // 2, top, size, size)
            if en in self.pix:
                p.drawPixmap(rect, self.pix[en])
            else:
                p.setPen(QColor("#555"))
                p.setBrush(QColor(color))
                p.drawEllipse(rect)
                p.setFont(QFont("Malgun Gothic", 11, QFont.Bold))
                p.drawText(rect, Qt.AlignCenter, ko)
            if talking:
                self.bubble(p, cx, top, self.steps[self.idx])

    def bubble(self, p, cx, head, step):
        x = min(max(cx - BUBBLE_W // 2, 2), self.width() - BUBBLE_W - 2)
        big = QFont("Malgun Gothic", 22 if step.kiai else 11, QFont.Bold if step.kiai else QFont.Normal)
        small = QFont("Malgun Gothic", 8)
        flags = Qt.AlignCenter | Qt.TextWordWrap
        inner = QRect(0, 0, BUBBLE_W - 20, 1000)
        p.setFont(big)
        h1 = p.boundingRect(inner, flags, step.text).height()
        p.setFont(small)
        h2 = p.boundingRect(inner, flags, step.action).height() if step.action else 0
        h = min(h1 + h2 + 20, head - 14)
        box = QRect(x, head - 12 - h, BUBBLE_W, h)
        p.setPen(QColor("#333"))
        p.setBrush(QColor(255, 255, 255, 235))
        p.drawRoundedRect(box, 14, 14)
        p.drawPolygon([QPoint(cx - 8, box.bottom()), QPoint(cx + 8, box.bottom()), QPoint(cx, head - 2)])
        p.setPen(QColor("#888") if step.inner else QColor("#222"))  # 속마음은 흐리게
        p.setFont(big)
        p.drawText(QRect(x + 10, box.top() + 10, BUBBLE_W - 20, h1), flags, step.text)
        if step.action:
            p.setPen(QColor("#777"))
            p.setFont(small)
            p.drawText(QRect(x + 10, box.top() + 10 + h1, BUBBLE_W - 20, h2), flags, step.action)

    # ---- 마우스 ----
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.drag = e.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, e):
        if self.drag is not None:
            self.move(e.globalPosition().toPoint() - self.drag)

    def mouseReleaseEvent(self, _):
        self.drag = None

    def contextMenuEvent(self, e):
        menu = QMenu(self)
        menu.addAction("처음부터 다시 재생", self.restart)
        menu.addAction("종료", QApplication.quit)
        menu.exec(e.globalPos())


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv not in ([], ["--all"]):
        print("사용법: python tools/desktop_team.py [--all]")
        return 2
    app = QApplication(sys.argv[:1])
    steps = build(read_docs(), load_table()) if argv else []
    w = Team(steps)
    w.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
