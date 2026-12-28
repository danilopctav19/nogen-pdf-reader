import json
import os
import sys
try:
    import pymupdf as fitz
except ImportError:
    import fitz  # PyMuPDF antigo

# PySide2 (Windows 7/8/8.1) tem prioridade; PySide6 é o fallback.
try:
    from PySide2.QtWidgets import (
        QApplication, QMainWindow, QLabel, QFileDialog,
        QToolBar, QScrollArea, QLineEdit, QToolButton, QMenu,
        QSplitter, QListWidget, QListWidgetItem, QMessageBox,
        QAction, QShortcut
    )
    from PySide2.QtCore import Qt, QRectF, QSize, QTimer
    from PySide2.QtGui import QImage, QPixmap, QKeySequence, QPainter, QColor, QWheelEvent, QIcon
    USANDO_PYSIDE2 = True
except ImportError:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QLabel, QFileDialog,
        QToolBar, QScrollArea, QLineEdit, QToolButton, QMenu,
        QSplitter, QListWidget, QListWidgetItem, QMessageBox
    )
    from PySide6.QtCore import Qt, QRectF, QSize, QTimer
    from PySide6.QtGui import (
        QAction, QShortcut, QImage, QPixmap, QKeySequence,
        QPainter, QColor, QWheelEvent, QIcon
    )
    USANDO_PYSIDE2 = False

class NogenPDF(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Nogen PDF Reader")
        self.resize(800, 600)
        self.zoom = 1.0

        self.label = QLabel("Abra um PDF")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("background-color: #2b2b2b; color: #dddddd")
        self.config_path = "config.json"

        self.scroll = QScrollArea()
        self.scroll.setWidget(self.label)
        self.scroll.setWidgetResizable(True)

        self.thumb_list = QListWidget()
        self.thumb_list.setViewMode(QListWidget.ListMode)
        self.thumb_list.setIconSize(QSize(110, 150))
        self.thumb_list.setSpacing(8)
        self.thumb_list.setUniformItemSizes(True)
        self.thumb_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.thumb_list.setMinimumWidth(140)
        self.thumb_list.setMaximumWidth(240)
        self.thumb_list.setStyleSheet(
            "QListWidget { background-color: #1e1e1e; color: #dddddd; border: none; }"
            "QListWidget::item { padding: 6px; margin: 2px 4px; }"
            "QListWidget::item:selected { background-color: #3a3a3a; border: 1px solid #ff8c00; }"
        )

        self.thumb_list.itemClicked.connect(self.on_thumbnail_clicked)
        self.thumb_load_index = 0
        self.thumb_timer = QTimer(self)
        self.thumb_timer.timeout.connect(self._load_next_thumbnail_batch)

        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.addWidget(self.thumb_list)
        self.splitter.addWidget(self.scroll)
        self.splitter.setSizes([160, 640])
        self.setCentralWidget(self.splitter)

        self.fit_width = False
        self.fit_page = False

        self.doc = None
        self.page_number = 0
        self.recent_files = []

        self.search_results = []
        self.current_match_idx = -1
        self.last_search_text = ""

        toolbar = QToolBar()
        self.addToolBar(toolbar)

        open_btn = toolbar.addAction("Abrir")

        self.thumb_btn = toolbar.addAction("Miniaturas")
        self.thumb_btn.setCheckable(True)
        self.thumb_btn.setChecked(True)
        self.thumb_btn.triggered.connect(self.toggle_thumbnails)

        self.recent_btn = QToolButton()
        self.recent_btn.setText("Recentes")
        self.recent_btn.setPopupMode(QToolButton.InstantPopup)

        self.recent_menu = QMenu(self)
        self.recent_btn.setMenu(self.recent_menu)

        toolbar.addWidget(self.recent_btn)

        prev_btn = toolbar.addAction("←")
        next_btn = toolbar.addAction("→")
        zoom_in_btn = toolbar.addAction("+")
        zoom_out_btn = toolbar.addAction("-")
        fit_btn = toolbar.addAction("Fit Width")
        fit_page_btn = toolbar.addAction("Fit Page")

        open_btn.triggered.connect(self.open_pdf)
        prev_btn.triggered.connect(self.prev_page)
        next_btn.triggered.connect(self.next_page)
        zoom_in_btn.triggered.connect(self.zoom_in)
        zoom_out_btn.triggered.connect(self.zoom_out)
        fit_btn.triggered.connect(self.toggle_fit_width)
        fit_page_btn.triggered.connect(self.toggle_fit_page)
        
        self.page_input = QLineEdit()
        self.page_input.setFixedWidth(40)
        self.page_input.setAlignment(Qt.AlignCenter)

        self.page_total = QLabel("/0")

        self.fit_btn = fit_btn
        self.fit_page_btn = fit_page_btn
        toolbar.addWidget(self.page_input)
        toolbar.addWidget(self.page_total)

        toolbar.addSeparator()
        self.zoom_input = QLineEdit("100")
        self.zoom_input.setFixedWidth(50)
        self.zoom_input.setAlignment(Qt.AlignCenter)

        toolbar.addWidget(self.zoom_input)

        percent = QLabel("%")
        toolbar.addWidget(percent)

        toolbar.addSeparator()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Localizar...")
        self.search_input.setFixedWidth(150)
        self.search_input.setClearButtonEnabled(True)

        toolbar.addWidget(self.search_input)

        self.search_prev_btn = QToolButton()
        self.search_prev_btn.setText("↑")
        self.search_prev_btn.setToolTip("Ocorrência anterior")
        toolbar.addWidget(self.search_prev_btn)

        self.search_next_btn = QToolButton()
        self.search_next_btn.setText("↓")
        self.search_next_btn.setToolTip("Próxima ocorrência")
        toolbar.addWidget(self.search_next_btn)

        self.zoom_input.returnPressed.connect(self.set_zoom)

        self.page_input.returnPressed.connect(self.go_to_page)

        QShortcut(QKeySequence("Right"), self).activated.connect(self.next_page)
        QShortcut(QKeySequence("Left"), self).activated.connect(self.prev_page)
        self.search_input.returnPressed.connect(self.search_next)
        self.search_input.textChanged.connect(self.on_search_text_changed)
        self.search_next_btn.clicked.connect(self.search_next)
        self.search_prev_btn.clicked.connect(self.search_prev)

        QShortcut(QKeySequence("Ctrl+F"), self).activated.connect(self.focus_search)

        self.load_config()

    def open_pdf(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Abrir PDF", "", "PDF Files (*.pdf)"
        )

        if file:
            self.search_results = []
            self.current_match_idx = -1
            self.last_search_text = ""
            self.search_input.clear()

            self.doc = fitz.open(file)
            self.page_number = 0
            self.show_page()
            self.load_thumbnails()
            self.add_recent_file(file)

    def show_page(self):
        if not self.doc:
            return

        page = self.doc.load_page(self.page_number)

        page_rect = page.rect

        view_width = self.scroll.viewport().width()
        view_height = self.scroll.viewport().height()

        if self.fit_page:
            zoom_w = view_width / page_rect.width
            zoom_h = view_height / page_rect.height
            self.zoom = min(zoom_w, zoom_h)

        elif self.fit_width:
            self.zoom = view_width / page_rect.width

        mat = fitz.Matrix(self.zoom, self.zoom)
        pix = page.get_pixmap(matrix=mat)

        fmt = QImage.Format_RGB888 if pix.n < 5 else QImage.Format_RGBA8888

        img = QImage(
            pix.samples,
            pix.width,
            pix.height,
            pix.stride,
            fmt
        )

        pixmap = QPixmap.fromImage(img)

        if self.search_results:
            painter = QPainter(pixmap)
            for idx, (p_idx, rect) in enumerate(self.search_results):
                if p_idx == self.page_number:
                    scaled = QRectF(
                        rect.x0 * self.zoom,
                        rect.y0 * self.zoom,
                        rect.width * self.zoom,
                        rect.height * self.zoom
                    )
                    if idx == self.current_match_idx:
                        painter.fillRect(scaled, QColor(255, 140, 0, 140))
                    else:
                        painter.fillRect(scaled, QColor(255, 255, 0, 100))
            painter.end()

        self.label.setPixmap(pixmap)

        total = len(self.doc)
        current = self.page_number + 1

        self.page_input.setText(str(current))
        self.page_total.setText(f"/ {total}")

        zoom_percent = int(self.zoom * 100)
        self.zoom_input.setText(str(zoom_percent))

        filename = os.path.basename(self.doc.name)

        self.setWindowTitle(
            f"Nogen PDF Reader - {filename} ({current}/{total})"
        )
        self.save_config()

        if self.thumb_list.count() > self.page_number:
            self.thumb_list.blockSignals(True)
            self.thumb_list.setCurrentRow(self.page_number)
            self.thumb_list.scrollToItem(self.thumb_list.item(self.page_number))
            self.thumb_list.blockSignals(False)

    def focus_search(self):
        self.search_input.setFocus()
        self.search_input.selectAll()

    def on_search_text_changed(self, text):
        if not text.strip():
            self.search_results = []
            self.current_match_idx = -1
            self.last_search_text = ""
            self.show_page()

    def perform_search(self, text):
        self.search_results = []
        self.current_match_idx = -1
        self.last_search_text = text

        if not self.doc or not text:
            return

        for p_idx in range(len(self.doc)):
            page = self.doc.load_page(p_idx)
            rects = page.search_for(text)
            for r in rects:
                self.search_results.append((p_idx, r))

    def search_next(self):
        if not self.doc:
            return
        text = self.search_input.text().strip()
        if not text:
            return

        if text != self.last_search_text:
            self.perform_search(text)

        if not self.search_results:
            return

        self.current_match_idx = (self.current_match_idx + 1) % len(self.search_results)
        self.go_to_current_match()

    def search_prev(self):
        if not self.doc:
            return
        text = self.search_input.text().strip()
        if not text:
            return

        if text != self.last_search_text:
            self.perform_search(text)

        if not self.search_results:
            return

        self.current_match_idx = (self.current_match_idx - 1) % len(self.search_results)
        self.go_to_current_match()

    def go_to_current_match(self):
        page_idx, rect = self.search_results[self.current_match_idx]
        self.page_number = page_idx
        self.show_page()

        pixmap = self.label.pixmap()
        if pixmap is not None and not pixmap.isNull():
            offset_x = max(0, (self.label.width() - pixmap.width()) // 2)
            offset_y = max(0, (self.label.height() - pixmap.height()) // 2)
            target_x = int(offset_x + (rect.x0 + rect.width / 2) * self.zoom)
            target_y = int(offset_y + (rect.y0 + rect.height / 2) * self.zoom)
            self.scroll.ensureVisible(target_x, target_y, 100, 100)

    def save_config(self):
        if not self.doc:
            return

        data = {
            "last_file": self.doc.name,
            "last_page": self.page_number,
            "zoom": self.zoom,
            "fit_width": self.fit_width,
            "fit_page": self.fit_page,
            "recent_files": self.recent_files
        }

        with open(self.config_path, "w") as f:
            json.dump(data, f)

    def load_config(self):
        if not os.path.exists(self.config_path):
            return
        
        try:
            with open(self.config_path, "r") as f:
                data = json.load(f)
            file = data.get("last_file")
            page = data.get("last_page", 0)
            zoom = data.get("zoom", 1.0)
            fit_width = data.get("fit_width", False)
            fit_page = data.get("fit_page", False)
            self.recent_files = data.get("recent_files", [])
            self.update_recent_menu()

            if file and os.path.exists(file):
                self.doc = fitz.open(file)
                self.zoom = zoom
                self.fit_width = fit_width
                self.fit_page = fit_page
                self.page_number = page
                self.show_page()
                self.load_thumbnails()

        except:
            pass

    def toggle_thumbnails(self):
        visible = self.thumb_btn.isChecked()
        self.thumb_list.setVisible(visible)

    def load_thumbnails(self):
        self.thumb_timer.stop()
        self.thumb_list.clear()
        self.thumb_load_index = 0

        if not self.doc:
            return

        for i in range(len(self.doc)):
            item = QListWidgetItem(f"Pág. {i + 1}")
            item.setTextAlignment(Qt.AlignCenter)
            item.setSizeHint(QSize(130, 175))
            self.thumb_list.addItem(item)

        if self.thumb_list.count() > self.page_number:
            self.thumb_list.setCurrentRow(self.page_number)

        self.thumb_timer.start(10)

    def _load_next_thumbnail_batch(self):
        if not self.doc or self.thumb_load_index >= len(self.doc):
            self.thumb_timer.stop()
            return

        end_idx = min(self.thumb_load_index + 5, len(self.doc))
        for i in range(self.thumb_load_index, end_idx):
            page = self.doc.load_page(i)
            pix = page.get_pixmap(matrix=fitz.Matrix(0.2, 0.2))
            fmt = QImage.Format_RGB888 if pix.n < 5 else QImage.Format_RGBA8888
            img = QImage(pix.samples, pix.width, pix.height, pix.stride, fmt)
            icon = QIcon(QPixmap.fromImage(img))

            item = self.thumb_list.item(i)
            if item:
                item.setIcon(icon)

        self.thumb_load_index = end_idx

    def on_thumbnail_clicked(self, item):
        row = self.thumb_list.row(item)
        if 0 <= row < len(self.doc):
            self.page_number = row
            self.show_page()

    def add_recent_file(self, filename):
        if filename in self.recent_files:
            self.recent_files.remove(filename)

        self.recent_files.insert(0, filename)

        self.recent_files = self.recent_files[:10]

        self.save_config()
        self.update_recent_menu()

    def next_page(self):
        if self.doc and self.page_number < len(self.doc) - 1:
            self.page_number += 1
            self.show_page()

    def prev_page(self):
        if self.doc and self.page_number > 0:
            self.page_number -= 1
            self.show_page()

    def go_to_page(self):
        if self.doc:
            try:
                page = int(self.page_input.text()) - 1
                if 0 <= page < len(self.doc):
                    self.page_number = page
                    self.show_page()
            except:
                pass

    def set_zoom(self):
        if self.doc:
            try:
                value = float(self.zoom_input.text())

                if 20 <= value <= 500:
                    self.zoom = value / 100
                    self.fit_width = False
                    self.fit_page = False
                    self.fit_btn.setText("☐ Fit Width")
                    self.fit_page_btn.setText("☐ Fit Page")
                    self.show_page()
                else:
                    self.show_page()

            except ValueError:
                self.show_page()

    def zoom_in(self):
        if self.doc:
            self.zoom += 0.2
            self.show_page()

    def zoom_out(self):
        if self.doc and self.zoom > 0.4:
            self.zoom -= 0.2
            self.show_page()

    def wheelEvent(self, event: QWheelEvent):
        if self.doc:
            modifiers = QApplication.keyboardModifiers()

            if modifiers == Qt.ControlModifier:
                delta = event.angleDelta().y()

                if delta > 0:
                    self.zoom += 0.1
                else:
                    if self.zoom > 0.2:
                        self.zoom -= 0.1

                self.fit_width = False
                self.fit_page = False

                self.zoom = max(0.2, min(self.zoom, 5.0))

                self.show_page()

    def toggle_fit_width(self):
        self.fit_width = not self.fit_width

        if self.fit_width:
            self.fit_page = False
            self.fit_btn.setText("☑ Fit Width")
            self.fit_page_btn.setText("☐ Fit Page")
        else:
            self.fit_btn.setText("☐ Fit Width")

        self.show_page()

    def toggle_fit_page(self):
        self.fit_page = not self.fit_page

        if self.fit_page:
            self.fit_width = False
            self.fit_page_btn.setText("☑ Fit Page")
            self.fit_btn.setText("☐ Fit Width")
        else:
            self.fit_page_btn.setText("☐ Fit Page")
        self.show_page()

    def update_recent_menu(self):
        self.recent_menu.clear()

        if not self.recent_files:
            action = QAction("(Nenhum arquivo recente)", self)
            action.setEnabled(False)
            self.recent_menu.addAction(action)
            return

        for path in self.recent_files:
            filename = os.path.basename(path)

            action = QAction(filename, self)
            action.triggered.connect(
                lambda checked=False, p=path: self.open_recent_file(p)
            )
            self.recent_menu.addAction(action)

    def open_recent_file(self, path):
        if not os.path.exists(path):
            QMessageBox.warning(
                self,
                "Arquivo não encontrado",
                "O arquivo foi movido, renomeado ou excluído."
            )

            self.recent_files.remove(path)
            self.save_config()
            self.update_recent_menu()
            return

        self.search_results = []
        self.current_match_idx = -1
        self.last_search_text = ""
        self.search_input.clear()

        self.doc = fitz.open(path)
        self.page_number = 0
        self.show_page()
        self.load_thumbnails()
        self.add_recent_file(path)

if __name__ == "__main__":
    # No Qt5 o suporte a telas de alta DPI precisa ser ligado antes do QApplication.
    if USANDO_PYSIDE2:
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    window = NogenPDF()
    window.show()
    sys.exit(app.exec_() if USANDO_PYSIDE2 else app.exec())
