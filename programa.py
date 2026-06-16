import sys
import csv
import random
from pathlib import Path
from dataclasses import dataclass, field
from PySide6.QtWidgets import (
    QApplication, QLabel, QWidget, QPushButton, QVBoxLayout,
    QLineEdit, QStackedWidget, QHBoxLayout, QFrame, QProgressBar,
    QGraphicsDropShadowEffect, QSizePolicy, QScrollArea
)
from PySide6.QtGui import QIntValidator, QFont, QColor, QPixmap, QFontMetrics
from PySide6.QtCore import Qt, Signal


# ─── Stylesheet ───────────────────────────────────────────────────────────────

STYLESHEET = """
/* ── Global ── */
QWidget {
    background-color: #f4f5f7;
    color: #2d3142;
    font-family: "Segoe UI", "Inter", "Roboto", sans-serif;
    font-size: 14px;
}

/* ── Cards ── */
QFrame#card {
    background-color: #ffffff;
    border: 1px solid #e0e3ea;
    border-radius: 18px;
    padding: 32px;
}

/* ── Labels ── */
QLabel {
    background: transparent;
    border: none;
}
QLabel#title {
    font-size: 26px;
    font-weight: 700;
    color: #2d3142;
    padding-bottom: 4px;
}
QLabel#subtitle {
    font-size: 14px;
    color: #7a7f96;
    padding-bottom: 12px;
}
QLabel#progress {
    font-size: 13px;
    color: #7a7f96;
    padding-bottom: 8px;
}
QLabel#question {
    font-size: 17px;
    font-weight: 600;
    color: #2d3142;
    padding: 12px 4px;
}
QLabel#imagePreview {
    background-color: #f7f8fb;
    border: 1px solid #e0e3ea;
    border-radius: 14px;
    padding: 10px;
}
QLabel#scoreLabel {
    font-size: 48px;
    font-weight: 800;
    padding: 8px 0;
}
QLabel#scoreDetail {
    font-size: 16px;
    color: #7a7f96;
    padding-bottom: 16px;
}
QLabel#emoji {
    font-size: 56px;
    padding: 8px 0;
}
QLabel#errorLabel {
    font-size: 14px;
    color: #d32f2f;
    padding-top: 4px;
}

/* ── Input ── */
QLineEdit {
    background-color: #f0f1f5;
    border: 2px solid #d0d4de;
    border-radius: 10px;
    padding: 10px 16px;
    font-size: 16px;
    color: #2d3142;
    selection-background-color: #4f6af0;
}
QLineEdit::placeholder {
    color: #9a9fb5;
}
QLineEdit:focus {
    border-color: #4f6af0;
    background-color: #ffffff;
}

/* ── Scroll Area ── */
QScrollArea {
    background: transparent;
    border: none;
}
QScrollArea > QWidget > QWidget {
    background: transparent;
}

/* ── Primary Button ── */
QPushButton#primary {
    background-color: #4f6af0;
    color: #ffffff;
    font-weight: 700;
    font-size: 15px;
    border: none;
    border-radius: 10px;
    padding: 12px 32px;
    min-width: 160px;
}
QPushButton#primary:hover {
    background-color: #6580ff;
}
QPushButton#primary:pressed {
    background-color: #3c55d4;
}
QPushButton#primary:disabled {
    background-color: #d8dae2;
    color: #9a9fb5;
}

/* ── Secondary / ghost Button ── */
QPushButton#secondary {
    background-color: transparent;
    color: #7a7f96;
    font-size: 13px;
    border: 1px solid #d0d4de;
    border-radius: 8px;
    padding: 8px 20px;
}
QPushButton#secondary:hover {
    background-color: #eceef3;
    color: #2d3142;
    border-color: #a0a5b8;
}

/* ── Option Button ── */
QPushButton#option {
    background-color: #f0f1f5;
    color: #2d3142;
    font-size: 14px;
    font-weight: 500;
    border: 2px solid #dfe2ea;
    border-radius: 10px;
    padding: 14px 20px;
    text-align: left;
}
QPushButton#option:hover {
    background-color: #e8eaf2;
    border-color: #4f6af0;
}

/* ── Progress Bar ── */
QProgressBar {
    background-color: #e0e3ea;
    border: none;
    border-radius: 6px;
    height: 10px;
    text-align: center;
    font-size: 1px;
}
QProgressBar::chunk {
    background-color: #4f6af0;
    border-radius: 6px;
}
"""

OPTION_SELECTED_STYLE = """
QPushButton#option {
    background-color: #e8ecff;
    border: 2px solid #4f6af0;
    color: #2d3142;
    font-weight: 700;
}
QPushButton#option:hover {
    background-color: #dce2ff;
    border-color: #6580ff;
}
"""

OPTION_DEFAULT_STYLE = """
QPushButton#option {
    background-color: #f0f1f5;
    color: #2d3142;
    font-weight: 500;
    border: 2px solid #dfe2ea;
}
QPushButton#option:hover {
    background-color: #e8eaf2;
    border-color: #4f6af0;
}
"""

OPTION_CORRECT_STYLE = """
QPushButton#option {
    background-color: #e8f5e9;
    color: #1b5e20;
    font-weight: 700;
    border: 2px solid #4caf50;
}
"""

OPTION_INCORRECT_STYLE = """
QPushButton#option {
    background-color: #ffebee;
    color: #b71c1c;
    font-weight: 700;
    border: 2px solid #f44336;
}
"""


# ─── Data ─────────────────────────────────────────────────────────────────────

@dataclass
class ExamState:
    """Holds all mutable state for one exam session."""
    preguntas: list = field(default_factory=list)
    respuestas: list = field(default_factory=list)
    actual: int = 0
    selected_option: str | None = None

    def reset(self):
        self.preguntas.clear()
        self.respuestas.clear()
        self.actual = 0
        self.selected_option = None


def cargar_preguntas(csv_path: str) -> list[dict]:
    """Load questions from a CSV file."""
    preguntas = []
    with open(csv_path, newline='', encoding='utf-8') as f:
        lector = csv.DictReader(f)
        for fila in lector:
            if fila.get('question') and fila.get('correct_answer'):
                preguntas.append(fila)
    return preguntas


# ─── Screens ──────────────────────────────────────────────────────────────────

class StartScreen(QWidget):
    """Initial screen where the user selects how many questions to attempt."""

    start_requested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        # Card container
        card = QFrame()
        card.setObjectName("card")
        card.setMaximumWidth(420)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(12)
        card_layout.setContentsMargins(36, 40, 36, 36)
        card_layout.setAlignment(Qt.AlignCenter)

        # Emoji header
        emoji = QLabel("🚗")
        emoji.setObjectName("emoji")
        emoji.setAlignment(Qt.AlignCenter)

        # Title
        title = QLabel("Simulador de Examen")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel("Licencia de conducir — Córdoba")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignCenter)

        # Input label
        input_label = QLabel("Cantidad de preguntas:")
        input_label.setObjectName("subtitle")
        input_label.setAlignment(Qt.AlignCenter)

        # Input
        self.input_field = QLineEdit()
        self.input_field.setValidator(QIntValidator(1, 1000))
        self.input_field.setAlignment(Qt.AlignCenter)
        self.input_field.setMaximumWidth(280)
        self.input_field.returnPressed.connect(self._on_start)

        # Error label (hidden by default)
        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.hide()

        # Start button
        start_btn = QPushButton("Comenzar examen")
        start_btn.setObjectName("primary")
        start_btn.setCursor(Qt.PointingHandCursor)
        start_btn.clicked.connect(self._on_start)

        card_layout.addWidget(emoji)
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(8)
        card_layout.addWidget(input_label)
        card_layout.addWidget(self.input_field, alignment=Qt.AlignHCenter)
        card_layout.addWidget(self.error_label)
        card_layout.addSpacing(4)
        card_layout.addWidget(start_btn, alignment=Qt.AlignHCenter)

        # Center the card
        outer = QVBoxLayout(self)
        outer.setAlignment(Qt.AlignCenter)
        outer.addWidget(card, alignment=Qt.AlignCenter)

    def _on_start(self):
        text = self.input_field.text().strip()
        if not text:
            self._show_error("Ingresá un número de preguntas.")
            return
        n = int(text)
        if n < 1:
            self._show_error("Debe ser al menos 1 pregunta.")
            return
        self.error_label.hide()
        self.start_requested.emit(n)

    def _show_error(self, msg: str):
        self.error_label.setText(msg)
        self.error_label.show()

    def clear(self):
        self.input_field.clear()
        self.error_label.hide()


class ExamScreen(QWidget):
    """Screen that displays one question at a time with option buttons."""

    finished = Signal()          # all questions answered
    go_home = Signal()           # user clicks "back to start"

    def __init__(self, state: ExamState, parent=None):
        super().__init__(parent)
        self.state = state
        self._option_buttons: dict[str, QPushButton] = {}
        self._option_texts: dict[str, str] = {}
        self.showing_result = False
        self._build_ui()

    def _build_ui(self):
        card = QFrame()
        card.setObjectName("card")
        card.setMaximumWidth(720)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(10)
        card_layout.setContentsMargins(36, 32, 36, 28)

        # Progress row
        progress_row = QHBoxLayout()
        self.progress_label = QLabel()
        self.progress_label.setObjectName("progress")
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setTextVisible(False)
        progress_row.addWidget(self.progress_label)
        progress_row.addWidget(self.progress_bar, 1)

        # Question
        self.question_label = QLabel()
        self.question_label.setObjectName("question")
        self.question_label.setWordWrap(True)
        self.question_label.setMinimumWidth(200)

        self.image_label = QLabel()
        self.image_label.setObjectName("imagePreview")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setVisible(False)
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        # Options container
        self.options_widget = QWidget()
        self.options_layout = QVBoxLayout(self.options_widget)
        self.options_layout.setSpacing(8)
        self.options_layout.setContentsMargins(0, 0, 0, 0)

        # Button row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        back_btn = QPushButton("Volver al inicio")
        back_btn.setObjectName("secondary")
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.clicked.connect(self.go_home.emit)

        self.next_btn = QPushButton("Comprobar respuesta")
        self.next_btn.setObjectName("primary")
        self.next_btn.setCursor(Qt.PointingHandCursor)
        self.next_btn.clicked.connect(self._on_next)

        btn_row.addWidget(back_btn)
        btn_row.addStretch()
        btn_row.addWidget(self.next_btn)

        card_layout.addLayout(progress_row)
        card_layout.addWidget(self.question_label)
        card_layout.addWidget(self.image_label)
        card_layout.addWidget(self.options_widget)
        card_layout.addSpacing(8)
        card_layout.addLayout(btn_row)

        # Wrap in scroll area so content never clips
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(card)
        scroll.setFrameShape(QFrame.NoFrame)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.addWidget(scroll)

    def show_current_question(self):
        """Render the current question from state."""
        idx = self.state.actual
        pregunta = self.state.preguntas[idx]
        total = len(self.state.preguntas)

        self.progress_label.setText(f"{idx + 1} / {total}")
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(idx + 1)

        self.question_label.setText(pregunta['question'])
        self._update_image(pregunta)

        # Clear old option buttons
        self._option_buttons.clear()
        while self.options_layout.count():
            item = self.options_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Build new option buttons
        opciones = [
            ('a', pregunta.get('option_a', '')),
            ('b', pregunta.get('option_b', '')),
            ('c', pregunta.get('option_c', '')),
            ('d', pregunta.get('option_d', '')),
        ]

        self._option_texts.clear()
        for key, texto in opciones:
            if texto:
                btn = QPushButton(self._format_option_text(key, texto))
                btn.setObjectName("option")
                btn.setCursor(Qt.PointingHandCursor)
                btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
                btn.setProperty("base_text", texto)
                btn.setStyleSheet(btn.styleSheet() + "text-align: left;")
                btn.clicked.connect(lambda checked=False, k=key, b=btn: self._select_option(k, b))
                self.options_layout.addWidget(btn)
                self._option_buttons[key] = btn
                self._option_texts[key] = texto

        self.state.selected_option = None
        self.showing_result = False
        self.next_btn.setText("Comprobar respuesta")

    def _format_option_text(self, key: str, texto: str, prefix: str = "") -> str:
        label = f"{prefix}{key.upper()})  " if prefix else f"{key.upper()})  "
        available_width = max(self.options_widget.width() - 70, 460)
        metrics = QFontMetrics(self.font())
        wrapped_lines: list[str] = []
        current_line = ""

        for word in texto.split():
            candidate = word if not current_line else f"{current_line} {word}"
            if metrics.horizontalAdvance(candidate) <= available_width:
                current_line = candidate
            else:
                if current_line:
                    wrapped_lines.append(current_line)
                current_line = word

        if current_line:
            wrapped_lines.append(current_line)

        if not wrapped_lines:
            wrapped_lines = [texto]

        return label + "\n".join(wrapped_lines)

    def _update_image(self, pregunta: dict):
        question_number = str(pregunta.get('question_number', '')).strip()
        if not question_number:
            self.image_label.clear()
            self.image_label.hide()
            return

        image_path = Path(__file__).resolve().parent / "imagenes" / question_number
        if not image_path.exists():
            self.image_label.clear()
            self.image_label.hide()
            return

        pixmap = QPixmap(str(image_path))
        if pixmap.isNull():
            self.image_label.clear()
            self.image_label.hide()
            return

        preview = pixmap.scaled(
            640,
            360,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        self.image_label.setPixmap(preview)
        self.image_label.show()

    def _select_option(self, key: str, clicked_btn: QPushButton):
        if self.showing_result:
            return
        """Highlight the selected option and deselect others."""
        self.state.selected_option = key
        for btn in self._option_buttons.values():
            btn.setStyleSheet(
                OPTION_SELECTED_STYLE if btn is clicked_btn else OPTION_DEFAULT_STYLE
            )

    def _on_next(self):
        if self.state.selected_option is None:
            return
            
        if not self.showing_result:
            self.showing_result = True
            
            idx = self.state.actual
            pregunta = self.state.preguntas[idx]
            correct_key = pregunta.get('correct_answer', '').strip().lower()
            selected_key = self.state.selected_option
            
            for key, btn in self._option_buttons.items():
                btn.setCursor(Qt.ArrowCursor)
                if key == correct_key:
                    btn.setStyleSheet(OPTION_CORRECT_STYLE)
                    btn.setText(self._format_option_text(key, self._option_texts[key], "✔  "))
                elif key == selected_key and key != correct_key:
                    btn.setStyleSheet(OPTION_INCORRECT_STYLE)
                    btn.setText(self._format_option_text(key, self._option_texts[key], "✖  "))
            
            total = len(self.state.preguntas)
            if idx == total - 1:
                self.next_btn.setText("Finalizar ✓")
            else:
                self.next_btn.setText("Siguiente →")
        else:
            self.state.respuestas.append(self.state.selected_option)
            self.state.actual += 1
            if self.state.actual < len(self.state.preguntas):
                self.show_current_question()
            else:
                self.finished.emit()


class ResultScreen(QWidget):
    """Final screen that shows the exam score."""

    PASS_THRESHOLD = 0.70

    go_home = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        card = QFrame()
        card.setObjectName("card")
        card.setMaximumWidth(420)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(8)
        card_layout.setContentsMargins(36, 40, 36, 36)
        card_layout.setAlignment(Qt.AlignCenter)

        self.emoji_label = QLabel()
        self.emoji_label.setObjectName("emoji")
        self.emoji_label.setAlignment(Qt.AlignCenter)

        self.verdict_label = QLabel()
        self.verdict_label.setObjectName("title")
        self.verdict_label.setAlignment(Qt.AlignCenter)

        self.score_label = QLabel()
        self.score_label.setObjectName("scoreLabel")
        self.score_label.setAlignment(Qt.AlignCenter)

        self.detail_label = QLabel()
        self.detail_label.setObjectName("scoreDetail")
        self.detail_label.setAlignment(Qt.AlignCenter)

        home_btn = QPushButton("Volver al inicio")
        home_btn.setObjectName("primary")
        home_btn.setCursor(Qt.PointingHandCursor)
        home_btn.clicked.connect(self.go_home.emit)

        card_layout.addWidget(self.emoji_label)
        card_layout.addWidget(self.verdict_label)
        card_layout.addWidget(self.score_label)
        card_layout.addWidget(self.detail_label)
        card_layout.addSpacing(8)
        card_layout.addWidget(home_btn, alignment=Qt.AlignHCenter)

        outer = QVBoxLayout(self)
        outer.setAlignment(Qt.AlignCenter)
        outer.addWidget(card, alignment=Qt.AlignCenter)

    def show_results(self, state: ExamState):
        """Calculate and display the exam results."""
        correct = sum(
            1 for i, resp in enumerate(state.respuestas)
            if resp == state.preguntas[i].get('correct_answer', '').strip().lower()
        )
        total = len(state.preguntas)
        pct = (correct / total * 100) if total > 0 else 0
        passed = (pct / 100) >= self.PASS_THRESHOLD

        if passed:
            self.emoji_label.setText("🎉")
            self.verdict_label.setText("¡Aprobaste!")
            self.verdict_label.setStyleSheet("color: #06d6a0;")
            self.score_label.setStyleSheet("color: #06d6a0;")
        else:
            self.emoji_label.setText("😔")
            self.verdict_label.setText("No aprobaste")
            self.verdict_label.setStyleSheet("color: #ef476f;")
            self.score_label.setStyleSheet("color: #ef476f;")

        self.score_label.setText(f"{pct:.0f}%")
        self.detail_label.setText(f"{correct} correctas de {total} preguntas")


# ─── Main Window ──────────────────────────────────────────────────────────────

class MainWindow(QWidget):
    """Orchestrates screen transitions and holds shared exam state."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simulador de Examen de Manejo")
        self.setMinimumSize(700, 480)
        self.resize(800, 550)

        self.state = ExamState()

        # Screens
        self.start_screen = StartScreen()
        self.exam_screen = ExamScreen(self.state)
        self.result_screen = ResultScreen()

        # Stack
        self.stack = QStackedWidget()
        self.stack.addWidget(self.start_screen)
        self.stack.addWidget(self.exam_screen)
        self.stack.addWidget(self.result_screen)
        self.stack.setCurrentWidget(self.start_screen)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.stack)

        # Signals
        self.start_screen.start_requested.connect(self._start_exam)
        self.exam_screen.finished.connect(self._show_results)
        self.exam_screen.go_home.connect(self._go_home)
        self.result_screen.go_home.connect(self._go_home)

    def _start_exam(self, n: int):
        try:
            all_preguntas = cargar_preguntas("preguntas.csv")
        except FileNotFoundError:
            self.start_screen._show_error("No se encontró el archivo preguntas.csv")
            return

        if n > len(all_preguntas):
            self.start_screen._show_error(
                f"Solo hay {len(all_preguntas)} preguntas disponibles."
            )
            return

        self.state.reset()
        self.state.preguntas = random.sample(all_preguntas, k=n)

        self.exam_screen.show_current_question()
        self.stack.setCurrentWidget(self.exam_screen)

    def _show_results(self):
        self.result_screen.show_results(self.state)
        self.stack.setCurrentWidget(self.result_screen)

    def _go_home(self):
        self.state.reset()
        self.start_screen.clear()
        self.stack.setCurrentWidget(self.start_screen)

def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
