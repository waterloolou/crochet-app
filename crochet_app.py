#!/usr/bin/env python3
"""
Crochet Project Finder — PyQt6 desktop app powered by Claude AI.
Run: python crochet_app.py
Requires: pip install PyQt6 anthropic
Set ANTHROPIC_API_KEY in .env.local next to this file.
"""

import sys
import os
import json
from pathlib import Path

# ── Load .env.local ───────────────────────────────────────────────────────────
for _name in (".env.local", ".env"):
    _p = Path(__file__).parent / _name
    if _p.exists():
        for _line in _p.read_text(encoding="utf-8").splitlines():
            _line = _line.strip()
            if _line and not _line.startswith("#") and "=" in _line:
                _k, _, _v = _line.partition("=")
                os.environ.setdefault(_k.strip(), _v.strip())
        break

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QLineEdit, QSpinBox, QCheckBox,
    QScrollArea, QFrame, QSizePolicy, QSplitter, QGroupBox,
    QGridLayout, QMessageBox,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QRect, QPoint, QSize
from PyQt6.QtWidgets import QLayout
from PyQt6.QtGui import QFont

try:
    import anthropic
except ImportError:
    print("Missing dependency. Run: pip install anthropic")
    sys.exit(1)


# ── Static data ───────────────────────────────────────────────────────────────
YARN_WEIGHTS = [
    ("lace",        "Lace / Thread (0)"),
    ("fingering",   "Fingering / Sock (1)"),
    ("sport",       "Sport / Baby (2)"),
    ("dk",          "DK / Light Worsted (3)"),
    ("worsted",     "Worsted / Medium (4)"),
    ("aran",        "Aran (5)"),
    ("bulky",       "Bulky / Chunky (6)"),
    ("super-bulky", "Super Bulky (7)"),
    ("jumbo",       "Jumbo (8)"),
]

HOOK_SIZES = [
    ("B-1", "2.25mm"), ("C-2", "2.75mm"), ("D-3", "3.25mm"),
    ("E-4", "3.5mm"),  ("F-5", "3.75mm"), ("G-6", "4.0mm"),
    ("7",   "4.5mm"),  ("H-8", "5.0mm"),  ("I-9", "5.5mm"),
    ("J-10","6.0mm"),  ("K-10.5","6.5mm"),("L-11","8.0mm"),
    ("M/N-13","9.0mm"),("N/P-15","10.0mm"),("P/Q","15.0mm"),
    ("Q",  "16.0mm"), ("S",   "19.0mm"),
]

PROJECT_CATEGORIES = [
    ("any",         "Any / Surprise me"),
    ("home-decor",  "Home Decor"),
    ("wearables",   "Wearables"),
    ("toys",        "Amigurumi / Toys"),
    ("accessories", "Accessories / Bags"),
    ("baby",        "Baby Items"),
]

DIFF_STYLE = {
    "beginner":     ("background:#dcfce7;color:#16a34a;",),
    "intermediate": ("background:#fef9c3;color:#a16207;",),
    "advanced":     ("background:#fee2e2;color:#dc2626;",),
}

STYLE = """
QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
    background-color: #fdf2f4;
    color: #111827;
}
QMainWindow { background: #fdf2f4; }
QLabel { color: #111827; }

QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }

/* Cards */
QFrame#card {
    background: white;
    border: 1px solid #e8d5d8;
    border-radius: 12px;
}
QFrame#yarnFrame {
    background: #fff5f7;
    border: 1px solid #f4c2cc;
    border-radius: 10px;
}
QFrame#infoBox {
    background: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
}

/* Buttons */
QPushButton#primary {
    background-color: #e11d48;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px 20px;
    font-weight: bold;
    font-size: 14px;
}
QPushButton#primary:hover    { background-color: #be123c; }
QPushButton#primary:disabled { background-color: #fca5a5; color: white; }

QPushButton#addYarn {
    background: transparent;
    color: #e11d48;
    border: none;
    font-size: 13px;
    text-decoration: underline;
    padding: 2px 0;
    text-align: left;
}
QPushButton#addYarn:hover { color: #9f1239; }

QPushButton#removeBtn {
    background: transparent;
    color: #f43f5e;
    border: none;
    font-size: 11px;
    padding: 2px 4px;
}
QPushButton#removeBtn:hover { color: #be123c; text-decoration: underline; }

QPushButton#skillBtn {
    background: white;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    padding: 6px 16px;
    color: #374151;
}
QPushButton#skillBtn:checked {
    background: #e11d48;
    border-color: #e11d48;
    color: white;
    font-weight: bold;
}
QPushButton#skillBtn:hover:!checked { border-color: #f4c2cc; }

QPushButton#hookBtn {
    background: white;
    border: 1px solid #d1d5db;
    border-radius: 12px;
    padding: 3px 8px;
    color: #374151;
    font-size: 11px;
}
QPushButton#hookBtn:checked {
    background: #e11d48;
    border-color: #e11d48;
    color: white;
}
QPushButton#hookBtn:hover:!checked { border-color: #f4c2cc; }

/* Form fields */
QComboBox, QLineEdit, QSpinBox {
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 5px 8px;
    background: white;
    color: #111827;
    selection-background-color: #fda4af;
    selection-color: #111827;
}
QComboBox:focus, QLineEdit:focus, QSpinBox:focus { border-color: #e11d48; }
QComboBox QAbstractItemView {
    background: white;
    color: #111827;
    selection-background-color: #ffe4e6;
    selection-color: #111827;
}
QComboBox::drop-down { border: none; }

/* Labels */
QLabel#heading {
    font-size: 26px;
    font-weight: bold;
    color: #111827;
}
QLabel#subheading {
    font-size: 13px;
    color: #6b7280;
}
QLabel#sectionTitle {
    font-size: 14px;
    font-weight: bold;
    color: #1f2937;
}
QLabel#yarnLabel {
    font-size: 12px;
    font-weight: bold;
    color: #be123c;
}
QLabel#fieldLabel {
    font-size: 12px;
    color: #374151;
}
QLabel#hintLabel {
    font-size: 11px;
    color: #f59e0b;
}

QGroupBox {
    font-weight: bold;
    font-size: 13px;
    color: #1f2937;
    border: 1px solid #e8d5d8;
    border-radius: 10px;
    margin-top: 8px;
    padding-top: 8px;
    background: white;
}
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }

QCheckBox { spacing: 6px; font-size: 13px; color: #374151; }
QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #d1d5db; background: white; }
QCheckBox::indicator:checked { background: #7c3aed; border-color: #7c3aed; }

QSplitter::handle { background: #f3f4f6; height: 2px; }
"""


# ── FlowLayout ────────────────────────────────────────────────────────────────
class FlowLayout(QLayout):
    """Wrapping flow layout (no Qt built-in equivalent)."""

    def __init__(self, parent=None, spacing=6):
        super().__init__(parent)
        self._items: list = []
        self._spacing = spacing

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index):
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._layout(QRect(0, 0, width, 0), dry_run=True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._layout(rect, dry_run=False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        m = self.contentsMargins()
        return size + QSize(m.left() + m.right(), m.top() + m.bottom())

    def _layout(self, rect, dry_run):
        m = self.contentsMargins()
        r = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        x, y, row_h = r.x(), r.y(), 0
        for item in self._items:
            hint = item.sizeHint()
            next_x = x + hint.width() + self._spacing
            if next_x > r.right() and row_h > 0:
                x, y = r.x(), y + row_h + self._spacing
                next_x = x + hint.width() + self._spacing
                row_h = 0
            if not dry_run:
                item.setGeometry(QRect(QPoint(x, y), hint))
            x = next_x
            row_h = max(row_h, hint.height())
        return y + row_h - rect.y() + m.bottom()


# ── Worker thread ─────────────────────────────────────────────────────────────
class CrochetWorker(QThread):
    finished = pyqtSignal(list)
    error    = pyqtSignal(str)

    def __init__(self, data: dict):
        super().__init__()
        self._data = data

    def run(self):
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not api_key:
            self.error.emit(
                "ANTHROPIC_API_KEY is not set.\n\n"
                "Create a file named  .env.local  next to crochet_app.py containing:\n\n"
                "  ANTHROPIC_API_KEY=sk-ant-...\n\n"
                "Get a free key at https://console.anthropic.com"
            )
            return
        try:
            d = self._data
            yarn_lines = "\n".join(
                f"Yarn {i+1}: {y['weight']} weight, {y['yards']} yards"
                + (f", color: {y['color']}" if y.get("color") else "")
                + (f", fiber: {y['fiber']}"  if y.get("fiber")  else "")
                for i, y in enumerate(d["yarns"])
            )
            hooks_str = ", ".join(d["hookSizes"]) or "unspecified"
            extra = ", ".join(filter(None, [
                "polyfill/stuffing" if d["hasStuffing"]       else "",
                "stitch markers"    if d["hasStitchMarkers"]  else "",
                "yarn needle"       if d["hasYarnNeedle"]     else "",
            ])) or "none"
            cat_map = {
                "any":         "any type of project",
                "home-decor":  "home decor (dishcloths, coasters, pot holders, baskets)",
                "wearables":   "wearables (hats, scarves, mittens, socks, sweaters, shawls)",
                "toys":        "amigurumi and stuffed toys",
                "accessories": "accessories (bags, headbands, keychains, purses)",
                "baby":        "baby items (blankets, booties, bibs, tiny hats)",
            }
            cat_str = cat_map.get(d["category"], "any type of project")

            prompt = (
                "You are a knowledgeable crochet expert. "
                "Suggest 10 crochet projects based on exactly these supplies:\n\n"
                f"SUPPLIES:\n{yarn_lines}\n"
                f"Hooks: {hooks_str}\n"
                f"Extra tools: {extra}\n"
                f"Skill level: {d['skillLevel']}\n"
                f"Category preference: {cat_str}\n\n"
                "Only suggest projects that fit available yarn weight and yardage. "
                "Use standard US crochet terminology (ch, sc, dc, hdc, sl st, etc.).\n\n"
                "Return ONLY valid JSON (no markdown fences, no preamble):\n"
                '{"projects":[{'
                '"title":"...","difficulty":"beginner|intermediate|advanced",'
                '"yarnRequired":"...","hookRequired":"...","timeEstimate":"...",'
                '"description":"2-3 sentences","materials":["..."],'
                '"instructions":["Step 1: ...","Step 2: ..."],'
                '"tips":["..."],"stitchesUsed":["..."]}]}'
            )

            client = anthropic.Anthropic(api_key=api_key)
            msg = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=8000,
                messages=[{"role": "user", "content": prompt}],
            )
            raw = msg.content[0].text.strip()
            raw = raw[raw.index("{") : raw.rindex("}") + 1]
            projects = json.loads(raw).get("projects", [])
            self.finished.emit(projects)
        except Exception as exc:
            self.error.emit(str(exc))


# ── Yarn row widget ───────────────────────────────────────────────────────────
class YarnRow(QFrame):
    removed = pyqtSignal(object)

    def __init__(self, index: int, parent=None):
        super().__init__(parent)
        self.setObjectName("yarnFrame")
        self._index = index
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 10)
        root.setSpacing(8)

        # Header
        hdr = QHBoxLayout()
        self._title = QLabel(f"Yarn #{self._index + 1}")
        self._title.setObjectName("yarnLabel")
        self._rm_btn = QPushButton("Remove")
        self._rm_btn.setObjectName("removeBtn")
        self._rm_btn.setVisible(False)
        self._rm_btn.clicked.connect(lambda: self.removed.emit(self))
        hdr.addWidget(self._title)
        hdr.addStretch()
        hdr.addWidget(self._rm_btn)
        root.addLayout(hdr)

        # Row 1: weight + yards
        r1 = QHBoxLayout()
        r1.setSpacing(10)

        wc = QVBoxLayout()
        wl = QLabel("Yarn Weight *")
        wl.setObjectName("fieldLabel")
        self._weight = QComboBox()
        for val, label in YARN_WEIGHTS:
            self._weight.addItem(label, val)
        self._weight.setCurrentIndex(4)
        wc.addWidget(wl)
        wc.addWidget(self._weight)
        r1.addLayout(wc)

        yc = QVBoxLayout()
        yl = QLabel("Yards Available *")
        yl.setObjectName("fieldLabel")
        self._yards = QSpinBox()
        self._yards.setRange(1, 99999)
        self._yards.setValue(200)
        self._yards.setSuffix(" yds")
        yc.addWidget(yl)
        yc.addWidget(self._yards)
        r1.addLayout(yc)
        root.addLayout(r1)

        # Row 2: color + fiber
        r2 = QHBoxLayout()
        r2.setSpacing(10)

        cc = QVBoxLayout()
        cl = QLabel("Color (optional)")
        cl.setObjectName("fieldLabel")
        self._color = QLineEdit()
        self._color.setPlaceholderText("e.g. Dusty Rose")
        cc.addWidget(cl)
        cc.addWidget(self._color)
        r2.addLayout(cc)

        fc = QVBoxLayout()
        fl = QLabel("Fiber (optional)")
        fl.setObjectName("fieldLabel")
        self._fiber = QLineEdit()
        self._fiber.setPlaceholderText("e.g. 100% cotton")
        fc.addWidget(fl)
        fc.addWidget(self._fiber)
        r2.addLayout(fc)
        root.addLayout(r2)

    def set_index(self, i: int):
        self._index = i
        self._title.setText(f"Yarn #{i + 1}")

    def set_removable(self, removable: bool):
        self._rm_btn.setVisible(removable)

    def data(self) -> dict:
        return {
            "weight": self._weight.currentData(),
            "yards":  self._yards.value(),
            "color":  self._color.text().strip(),
            "fiber":  self._fiber.text().strip(),
        }


# ── Hook selector ─────────────────────────────────────────────────────────────
class HookSelector(QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Crochet Hooks You Have   (select all that apply)", parent)
        self._btns: list[QPushButton] = []

        wrap = QWidget()
        flow = FlowLayout(wrap, spacing=6)
        for us, mm in HOOK_SIZES:
            btn = QPushButton(f"{mm}  US {us}")
            btn.setObjectName("hookBtn")
            btn.setCheckable(True)
            btn.setFixedHeight(28)
            flow.addWidget(btn)
            self._btns.append(btn)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 14, 10, 10)
        outer.addWidget(wrap)

        self._hint = QLabel("Tip: select your hooks so we can suggest perfectly matched projects.")
        self._hint.setObjectName("hintLabel")
        outer.addWidget(self._hint)

        for btn in self._btns:
            btn.toggled.connect(self._on_toggle)

    def _on_toggle(self):
        any_checked = any(b.isChecked() for b in self._btns)
        self._hint.setVisible(not any_checked)

    def selected(self) -> list[str]:
        return [
            f"{mm} (US {us})"
            for btn, (us, mm) in zip(self._btns, HOOK_SIZES)
            if btn.isChecked()
        ]


# ── Expandable project card ───────────────────────────────────────────────────
class ProjectCard(QFrame):
    def __init__(self, project: dict, index: int, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self._open = False
        self._build(project, index)

    def _build(self, p: dict, idx: int):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Clickable header ──
        self._header = QWidget()
        self._header.setCursor(Qt.CursorShape.PointingHandCursor)
        self._header.setStyleSheet("border-radius:12px;")
        hl = QVBoxLayout(self._header)
        hl.setContentsMargins(14, 12, 14, 12)
        hl.setSpacing(6)

        title_row = QHBoxLayout()
        num = QLabel(str(idx + 1))
        num.setFixedSize(28, 28)
        num.setAlignment(Qt.AlignmentFlag.AlignCenter)
        num.setStyleSheet(
            "background:#ffe4e6;color:#e11d48;border-radius:14px;"
            "font-weight:bold;font-size:12px;"
        )
        title = QLabel(p.get("title", "Untitled"))
        title.setStyleSheet("font-weight:bold;font-size:15px;color:#111827;")
        self._arrow = QLabel("▼")
        self._arrow.setStyleSheet("color:#9ca3af;font-size:12px;")
        title_row.addWidget(num)
        title_row.addSpacing(8)
        title_row.addWidget(title)
        title_row.addStretch()
        title_row.addWidget(self._arrow)
        hl.addLayout(title_row)

        meta_row = QHBoxLayout()
        meta_row.setContentsMargins(36, 0, 0, 0)
        meta_row.setSpacing(8)
        diff = p.get("difficulty", "beginner")
        d_style = DIFF_STYLE.get(diff, ("background:#f3f4f6;color:#374151;",))[0]
        diff_lbl = QLabel(diff)
        diff_lbl.setStyleSheet(
            f"{d_style}border-radius:8px;padding:2px 8px;font-size:11px;font-weight:bold;"
        )
        meta_row.addWidget(diff_lbl)
        for icon, key in [("⏱", "timeEstimate"), ("🧶", "yarnRequired")]:
            lbl = QLabel(f"{icon} {p.get(key, '')}")
            lbl.setStyleSheet("color:#6b7280;font-size:11px;")
            meta_row.addWidget(lbl)
        meta_row.addStretch()
        hl.addLayout(meta_row)

        if p.get("description"):
            desc = QLabel(p["description"])
            desc.setWordWrap(True)
            desc.setStyleSheet("color:#4b5563;font-size:12px;margin-left:36px;")
            hl.addWidget(desc)

        root.addWidget(self._header)
        self._header.mousePressEvent = lambda _: self._toggle()

        # ── Collapsible body ──
        self._body = QWidget()
        self._body.setVisible(False)
        bl = QVBoxLayout(self._body)
        bl.setContentsMargins(14, 0, 14, 14)
        bl.setSpacing(12)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color:#f3f4f6;background:#f3f4f6;max-height:1px;")
        bl.addWidget(sep)

        # Info boxes row
        info_row = QHBoxLayout()
        info_row.setSpacing(8)
        for label, value in [
            ("Hook", p.get("hookRequired", "—")),
            ("Yarn", p.get("yarnRequired", "—")),
            ("Time", p.get("timeEstimate", "—")),
        ]:
            box = QFrame()
            box.setObjectName("infoBox")
            bv = QVBoxLayout(box)
            bv.setContentsMargins(10, 8, 10, 8)
            bv.setSpacing(2)
            lk = QLabel(label.upper())
            lk.setStyleSheet("font-size:10px;font-weight:bold;color:#9ca3af;letter-spacing:1px;")
            lv = QLabel(value)
            lv.setWordWrap(True)
            lv.setStyleSheet("font-size:12px;color:#111827;font-weight:bold;")
            bv.addWidget(lk)
            bv.addWidget(lv)
            info_row.addWidget(box)
        bl.addLayout(info_row)

        # Materials
        if p.get("materials"):
            self._section(bl, "Materials Needed",
                          "\n".join(f"• {m}" for m in p["materials"]))

        # Stitches used
        if p.get("stitchesUsed"):
            stitch_row = QHBoxLayout()
            stitch_row.setSpacing(6)
            lbl = QLabel("Stitches Used")
            lbl.setStyleSheet(
                "font-size:11px;font-weight:bold;color:#374151;"
                "text-transform:uppercase;letter-spacing:1px;"
            )
            bl.addWidget(lbl)
            for stitch in p["stitchesUsed"]:
                chip = QLabel(stitch)
                chip.setStyleSheet(
                    "background:#f5f3ff;color:#7c3aed;border:1px solid #ddd6fe;"
                    "border-radius:8px;padding:2px 8px;font-size:11px;"
                )
                stitch_row.addWidget(chip)
            stitch_row.addStretch()
            bl.addLayout(stitch_row)

        # Instructions
        if p.get("instructions"):
            steps = p["instructions"]
            text = "\n\n".join(
                f"{i+1}. {s.lstrip().removeprefix(f'Step {i+1}:').lstrip()}"
                for i, s in enumerate(steps)
            )
            self._section(bl, "Instructions", text)

        # Tips
        if p.get("tips"):
            self._section(bl, "Pro Tips",
                          "\n".join(f"✦  {t}" for t in p["tips"]))

        root.addWidget(self._body)

    def _section(self, layout, title: str, text: str):
        lbl = QLabel(title)
        lbl.setStyleSheet(
            "font-size:11px;font-weight:bold;color:#374151;"
            "text-transform:uppercase;letter-spacing:1px;"
        )
        content = QLabel(text)
        content.setWordWrap(True)
        content.setStyleSheet("color:#374151;font-size:12px;line-height:1.6;")
        content.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(lbl)
        layout.addWidget(content)

    def _toggle(self):
        self._open = not self._open
        self._body.setVisible(self._open)
        self._arrow.setText("▲" if self._open else "▼")
        self.adjustSize()
        if parent := self.parentWidget():
            parent.adjustSize()


# ── Main window ───────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🧶 Crochet Project Finder")
        self.resize(960, 780)
        self._worker: CrochetWorker | None = None
        self._yarn_rows: list[YarnRow] = []
        self._build_ui()

    def _build_ui(self):
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setHandleWidth(4)

        # ── TOP: input form ──
        form_scroll = QScrollArea()
        form_scroll.setWidgetResizable(True)
        form_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        form_inner = QWidget()
        form_scroll.setWidget(form_inner)
        form_layout = QVBoxLayout(form_inner)
        form_layout.setContentsMargins(24, 20, 24, 20)
        form_layout.setSpacing(18)

        # Header
        heading = QLabel("🧶  Crochet Project Finder")
        heading.setObjectName("heading")
        sub = QLabel(
            "Tell us what yarn and hooks you have — we'll suggest 10 things you can make, "
            "complete with step-by-step instructions."
        )
        sub.setObjectName("subheading")
        sub.setWordWrap(True)
        form_layout.addWidget(heading)
        form_layout.addWidget(sub)

        # Yarn stash section
        yarn_section_title = QLabel("Your Yarn Stash")
        yarn_section_title.setObjectName("sectionTitle")
        form_layout.addWidget(yarn_section_title)

        self._yarn_container = QVBoxLayout()
        self._yarn_container.setSpacing(8)
        form_layout.addLayout(self._yarn_container)
        self._add_yarn_row()

        add_btn = QPushButton("+ Add another yarn")
        add_btn.setObjectName("addYarn")
        add_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        add_btn.clicked.connect(self._add_yarn_row)
        form_layout.addWidget(add_btn)

        # Hooks
        self._hook_sel = HookSelector()
        form_layout.addWidget(self._hook_sel)

        # Skill level + category row
        sc_row = QHBoxLayout()
        sc_row.setSpacing(16)

        skill_group = QGroupBox("Skill Level")
        sg_layout = QHBoxLayout(skill_group)
        sg_layout.setSpacing(6)
        self._skill_btns: list[QPushButton] = []
        for level in ("beginner", "intermediate", "advanced"):
            btn = QPushButton(level.capitalize())
            btn.setObjectName("skillBtn")
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, b=btn: self._select_skill(b))
            sg_layout.addWidget(btn)
            self._skill_btns.append(btn)
        self._skill_btns[0].setChecked(True)
        sc_row.addWidget(skill_group)

        cat_group = QGroupBox("Project Type")
        cg_layout = QVBoxLayout(cat_group)
        self._cat_combo = QComboBox()
        for val, label in PROJECT_CATEGORIES:
            self._cat_combo.addItem(label, val)
        cg_layout.addWidget(self._cat_combo)
        sc_row.addWidget(cat_group)
        form_layout.addLayout(sc_row)

        # Extra tools
        tools_group = QGroupBox("Extra Tools You Have")
        tg_layout = QHBoxLayout(tools_group)
        self._cb_needle   = QCheckBox("Yarn / Tapestry Needle")
        self._cb_markers  = QCheckBox("Stitch Markers")
        self._cb_stuffing = QCheckBox("Polyfill / Stuffing")
        self._cb_needle.setChecked(True)
        for cb in (self._cb_needle, self._cb_markers, self._cb_stuffing):
            tg_layout.addWidget(cb)
        tg_layout.addStretch()
        form_layout.addWidget(tools_group)

        # Submit button
        self._submit_btn = QPushButton("Find 10 Projects I Can Make  →")
        self._submit_btn.setObjectName("primary")
        self._submit_btn.setMinimumHeight(48)
        self._submit_btn.clicked.connect(self._submit)
        form_layout.addWidget(self._submit_btn)

        splitter.addWidget(form_scroll)

        # ── BOTTOM: results ──
        results_outer = QWidget()
        results_outer.setStyleSheet("background:#fdf2f4;")
        ro_layout = QVBoxLayout(results_outer)
        ro_layout.setContentsMargins(24, 16, 24, 16)
        ro_layout.setSpacing(10)

        self._results_title = QLabel("10 Projects You Can Make")
        self._results_title.setObjectName("sectionTitle")
        self._results_hint = QLabel("Click any card to expand the full instructions.")
        self._results_hint.setObjectName("subheading")
        self._results_title.setVisible(False)
        self._results_hint.setVisible(False)
        ro_layout.addWidget(self._results_title)
        ro_layout.addWidget(self._results_hint)

        self._status_lbl = QLabel("")
        self._status_lbl.setObjectName("hintLabel")
        self._status_lbl.setVisible(False)
        ro_layout.addWidget(self._status_lbl)

        results_scroll = QScrollArea()
        results_scroll.setWidgetResizable(True)
        results_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._results_widget = QWidget()
        self._results_layout = QVBoxLayout(self._results_widget)
        self._results_layout.setSpacing(8)
        self._results_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        results_scroll.setWidget(self._results_widget)
        ro_layout.addWidget(results_scroll)

        splitter.addWidget(results_outer)
        splitter.setSizes([420, 340])

        self.setCentralWidget(splitter)

    # ── Yarn row management ───────────────────────────────────────────────────
    def _add_yarn_row(self):
        row = YarnRow(len(self._yarn_rows))
        row.removed.connect(self._remove_yarn_row)
        self._yarn_rows.append(row)
        self._yarn_container.addWidget(row)
        self._refresh_yarn_removable()

    def _remove_yarn_row(self, row: YarnRow):
        self._yarn_rows.remove(row)
        self._yarn_container.removeWidget(row)
        row.deleteLater()
        for i, r in enumerate(self._yarn_rows):
            r.set_index(i)
        self._refresh_yarn_removable()

    def _refresh_yarn_removable(self):
        multi = len(self._yarn_rows) > 1
        for row in self._yarn_rows:
            row.set_removable(multi)

    # ── Skill toggle ─────────────────────────────────────────────────────────
    def _select_skill(self, clicked: QPushButton):
        for btn in self._skill_btns:
            btn.setChecked(btn is clicked)

    def _current_skill(self) -> str:
        labels = ["beginner", "intermediate", "advanced"]
        for btn, label in zip(self._skill_btns, labels):
            if btn.isChecked():
                return label
        return "beginner"

    # ── Submit ────────────────────────────────────────────────────────────────
    def _submit(self):
        yarns = [row.data() for row in self._yarn_rows]
        if any(y["yards"] < 1 for y in yarns):
            QMessageBox.warning(self, "Missing info",
                                "Please enter yards available for each yarn.")
            return

        data = {
            "yarns":           yarns,
            "hookSizes":       self._hook_sel.selected(),
            "skillLevel":      self._current_skill(),
            "category":        self._cat_combo.currentData(),
            "hasStuffing":     self._cb_stuffing.isChecked(),
            "hasStitchMarkers":self._cb_markers.isChecked(),
            "hasYarnNeedle":   self._cb_needle.isChecked(),
        }

        self._submit_btn.setEnabled(False)
        self._submit_btn.setText("🧶  Finding your projects…")
        self._status_lbl.setText("Calling Claude AI — this takes about 15 seconds…")
        self._status_lbl.setVisible(True)
        self._results_title.setVisible(False)
        self._results_hint.setVisible(False)
        self._clear_results()

        self._worker = CrochetWorker(data)
        self._worker.finished.connect(self._on_results)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    def _on_results(self, projects: list):
        self._reset_submit_btn()
        self._status_lbl.setVisible(False)
        self._clear_results()
        if not projects:
            self._status_lbl.setText("No projects returned. Try different inputs.")
            self._status_lbl.setVisible(True)
            return
        self._results_title.setVisible(True)
        self._results_hint.setVisible(True)
        for i, proj in enumerate(projects):
            card = ProjectCard(proj, i)
            self._results_layout.addWidget(card)

    def _on_error(self, msg: str):
        self._reset_submit_btn()
        self._status_lbl.setVisible(False)
        QMessageBox.critical(self, "Error", msg)

    def _reset_submit_btn(self):
        self._submit_btn.setEnabled(True)
        self._submit_btn.setText("Find 10 Projects I Can Make  →")

    def _clear_results(self):
        while self._results_layout.count():
            item = self._results_layout.takeAt(0)
            if w := item.widget():
                w.deleteLater()


# ── Entry point ───────────────────────────────────────────────────────────────
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
