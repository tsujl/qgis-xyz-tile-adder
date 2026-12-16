# SPDX-License-Identifier: GPL-2.0-or-later

from pathlib import Path

from qgis.core import QgsNetworkAccessManager, QgsNetworkRequestParameters, QgsSettings
from qgis.PyQt.QtCore import QLocale, QTimer, QUrl, Qt
from qgis.PyQt.QtGui import QIcon, QPixmap
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest
from qgis.PyQt.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QTabWidget, QVBoxLayout, QWidget,
)

try:
    from qgis.PyQt.QtGui import QAction
except ImportError:
    from qgis.PyQt.QtWidgets import QAction

from .catalog import PLACES, PUBLISHERS, REGIONS, TAGS, TILES


TITLE = "XYZ Tile Adder"
ICON_PATH = str(Path(__file__).with_name("icon.png"))
CONNECTIONS = "connections/xyz/items"
LANGUAGE_KEY = "plugins/japan_xyz/language"
USER_AGENT = "XYZTileAdder/1.0.1 (QGIS plugin; +https://github.com/tsujl/qgis-xyz-tile-adder)"


class JapanXyzPlugin:
    def __init__(self, iface):
        self.iface = iface

    def initGui(self):
        self.action = QAction(QIcon(ICON_PATH), TITLE, self.iface.mainWindow())
        self.action.triggered.connect(self.open_catalog)
        self.iface.addPluginToMenu(TITLE, self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        self.iface.removePluginMenu(TITLE, self.action)
        self.iface.removeToolBarIcon(self.action)
        self.action.deleteLater()

    def open_catalog(self):
        dialog = TileCatalog(self.iface)
        try:
            dialog.exec()
        finally:
            dialog.cancel_previews()
            dialog.deleteLater()


class TileCatalog(QDialog):
    def __init__(self, iface):
        super().__init__(iface.mainWindow())
        self.iface = iface
        self.settings = QgsSettings()
        self.replies = set()
        self.options = []
        self.language = self.settings.value(
            LANGUAGE_KEY, "ja" if QLocale().name().startswith("ja") else "en",
        )
        self.setWindowTitle(TITLE)
        self.setWindowIcon(QIcon(ICON_PATH))
        self.resize(790, 700)

        layout = QVBoxLayout(self)
        header = QHBoxLayout()
        self.instructions = QLabel(self)
        self.instructions.setWordWrap(True)
        header.addWidget(self.instructions, 1)
        self.language_picker = QComboBox(self)
        self.language_picker.addItem("日本語", "ja")
        self.language_picker.addItem("English", "en")
        self.language_picker.setCurrentIndex(0 if self.language == "ja" else 1)
        header.addWidget(self.language_picker)
        layout.addLayout(header)

        self.tabs = QTabWidget(self)
        self.filters = []
        dimensions = (
            (REGIONS, ("国・地域", "Country / region"), lambda tile: (tile.region,)),
            (PUBLISHERS, ("配信元", "Publisher"), lambda tile: (tile.publisher,)),
            (TAGS, ("タグ", "Tags"), lambda tile: (tile.category, *tile.tags)),
        )
        for options, title, values in dimensions:
            page = QWidget(self.tabs)
            bar = QHBoxLayout(page)
            picker = QComboBox(page)
            bar.addWidget(picker, 1)
            self.tabs.addTab(page, "")
            self.filters.append((picker, options, title, values))
        layout.addWidget(self.tabs)

        toolbar = QHBoxLayout()
        self.summary = QLabel(self)
        toolbar.addWidget(self.summary, 1)
        self.reset_button = QPushButton(self)
        self.reset_button.clicked.connect(self.reset_filters)
        toolbar.addWidget(self.reset_button)
        layout.addLayout(toolbar)

        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)
        content = QWidget(self.scroll)
        rows = QVBoxLayout(content)
        self.scroll.setWidget(content)
        layout.addWidget(self.scroll, 1)

        self.status = QLabel(self)
        layout.addWidget(self.status)
        buttons = QDialogButtonBox(self)
        self.close_button = buttons.addButton("", QDialogButtonBox.ButtonRole.RejectRole)
        buttons.rejected.connect(self.reject)
        self.add_button = buttons.addButton("", QDialogButtonBox.ButtonRole.ActionRole)
        self.add_button.clicked.connect(self.add_connections)
        layout.addWidget(buttons)

        for tile in TILES:
            card = QWidget(content)
            row = QHBoxLayout(card)
            row.setContentsMargins(6, 3, 6, 3)
            preview = QLabel(card)
            preview.setFixedSize(104, 88)
            preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
            row.addWidget(preview)
            details = QVBoxLayout()
            checkbox = QCheckBox(card)
            checkbox.toggled.connect(self.update_selection)
            details.addWidget(checkbox)
            source = QLabel(card)
            source.setOpenExternalLinks(True)
            source.setWordWrap(True)
            details.addWidget(source)
            tags = QLabel(card)
            tags.setWordWrap(True)
            details.addWidget(tags)
            credit = QLabel(card)
            credit.setWordWrap(True)
            details.addWidget(credit)
            row.addLayout(details, 1)
            rows.addWidget(card)
            self.options.append((tile, checkbox, card, preview, source, tags, credit))

        self.empty = QLabel(content)
        rows.addWidget(self.empty)
        rows.addStretch(1)
        self.preview_timer = QTimer(self)
        self.preview_timer.setSingleShot(True)
        self.preview_timer.timeout.connect(self.load_visible_previews)
        self.scroll.verticalScrollBar().valueChanged.connect(self.schedule_previews)
        self.language_picker.currentIndexChanged.connect(self.change_language)
        for picker, _, _, _ in self.filters:
            picker.currentIndexChanged.connect(self.apply_filters)
        self.translate()

    def tr_text(self, japanese, english):
        return japanese if self.language == "ja" else english

    def change_language(self):
        self.language = self.language_picker.currentData()
        self.settings.setValue(LANGUAGE_KEY, self.language)
        self.translate()

    def translate(self):
        self.setWindowTitle(TITLE)
        self.instructions.setText(self.tr_text(
            "タイルを選び、QGISの「XYZ Tiles」にまとめて登録します。",
            "Select tiles to register in the QGIS Browser under XYZ Tiles.",
        ))
        self.language_picker.setAccessibleName(self.tr_text("表示言語", "Display language"))
        self.add_button.setText(self.tr_text("追加", "Add"))
        self.close_button.setText(self.tr_text("閉じる", "Close"))
        self.reset_button.setText(self.tr_text("絞り込みを解除", "Clear filters"))
        self.empty.setText(self.tr_text("条件に一致するタイルがありません。", "No tiles match these filters."))
        for index, (picker, choices, title, _) in enumerate(self.filters):
            selected = picker.currentData()
            picker.blockSignals(True)
            picker.clear()
            picker.addItem(self.tr_text("すべて", "All"), "")
            for key, label in choices.items():
                picker.addItem(self.tr_text(*label), key)
            picker.setCurrentIndex(max(0, picker.findData(selected)))
            picker.setAccessibleName(self.tr_text(*title))
            picker.blockSignals(False)
            self.tabs.setTabText(index, self.tr_text(*title))

        for tile, _, _, preview, source, tags, credit in self.options:
            place = self.tr_text(tile.preview_place, PLACES[tile.preview_place][2])
            publisher = self.tr_text(*PUBLISHERS[tile.publisher])
            zoom = self.tr_text("ズーム", "Zoom")
            source.setText(f'<a href="{tile.source_url}">{publisher}</a> · {zoom} {tile.min_zoom}–{tile.max_zoom}')
            labels = (self.tr_text(*REGIONS[tile.region]), *(self.tr_text(*TAGS[key]) for key in (tile.category, *tile.tags)))
            tags.setText("  ·  ".join(labels))
            credit.setText(self.tr_text(tile.credit, tile.english_credit))
            credit.setVisible(bool(credit.text()))
            preview.setToolTip(self.tr_text(f"プレビュー地点：{place}", f"Preview location: {place}"))
            self.update_preview_text(preview)
        self.refresh_options()
        self.apply_filters()

    def reset_filters(self):
        for picker, _, _, _ in self.filters:
            picker.blockSignals(True)
            picker.setCurrentIndex(0)
            picker.blockSignals(False)
        self.apply_filters()

    def apply_filters(self):
        shown = 0
        for tile, _, card, *_ in self.options:
            matches = all(not picker.currentData() or picker.currentData() in values(tile)
                          for picker, _, _, values in self.filters)
            card.setVisible(matches)
            shown += matches
        self.empty.setVisible(not shown)
        active = [picker.currentText() for picker, _, _, _ in self.filters if picker.currentData()]
        count = self.tr_text(f"{shown} / {len(TILES)} 件を表示", f"{shown} of {len(TILES)} tiles shown")
        self.summary.setText("  ·  ".join([count, *active]))
        self.scroll.verticalScrollBar().setValue(0)
        self.schedule_previews()
        self.update_selection()

    def showEvent(self, event):
        super().showEvent(event)
        self.schedule_previews()

    def schedule_previews(self):
        self.preview_timer.start(60)

    def load_visible_previews(self):
        viewport = self.scroll.viewport()
        for tile, _, card, preview, *_ in self.options:
            if preview.property("state") is not None or not card.isVisible():
                continue
            top = card.mapTo(viewport, card.rect().topLeft()).y()
            if top < viewport.height() and top + card.height() > 0:
                preview.setProperty("state", "loading")
                self.update_preview_text(preview)
                self.load_preview(tile, preview)

    def update_preview_text(self, label):
        state = label.property("state")
        if state != "ready":
            label.setText({
                "loading": self.tr_text("読み込み中", "Loading…"),
                "failed": self.tr_text("画像なし", "No preview"),
            }.get(state, ""))

    def load_preview(self, tile, label):
        request = QNetworkRequest(QUrl(tile.preview_url()))
        request.setTransferTimeout(10000)
        user_agent_suffix = getattr(QgsNetworkRequestParameters, "AttributeUserAgentSuffix", None)
        if user_agent_suffix is not None:
            request.setAttribute(QNetworkRequest.Attribute(int(user_agent_suffix)), USER_AGENT)
        reply = QgsNetworkAccessManager.instance().get(request)
        self.replies.add(reply)
        reply.finished.connect(lambda: self.finish_preview(reply, label))

    def finish_preview(self, reply, label):
        self.replies.discard(reply)
        pixmap = QPixmap()
        if reply.error() == QNetworkReply.NetworkError.NoError and pixmap.loadFromData(reply.readAll()):
            label.setProperty("state", "ready")
            label.setPixmap(pixmap.scaled(
                label.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        else:
            label.setProperty("state", "failed")
            self.update_preview_text(label)
            label.setToolTip(f"{label.toolTip()}\n{reply.errorString()}")
        reply.deleteLater()

    def cancel_previews(self):
        self.preview_timer.stop()
        for reply in tuple(self.replies):
            reply.abort()

    def connections(self):
        self.settings.beginGroup(CONNECTIONS)
        try:
            return {name: self.settings.value(f"{name}/url") for name in self.settings.childGroups()}
        finally:
            self.settings.endGroup()

    def refresh_options(self):
        existing = self.connections()
        for tile, checkbox, *_ in self.options:
            registered = tile.url in existing.values()
            checkbox.setEnabled(not registered)
            checkbox.setText(tile.display_name(self.language) + (
                self.tr_text("（登録済み）", " (registered)") if registered else ""
            ))
            if registered:
                checkbox.setChecked(False)

    def update_selection(self):
        count = sum(box.isChecked() and box.isEnabled() for _, box, *_ in self.options)
        self.add_button.setEnabled(bool(count))
        self.status.setText(self.tr_text(f"{count} 件を選択中", f"{count} selected"))

    def add_connections(self):
        existing = self.connections()
        added = []
        for tile, checkbox, *_ in self.options:
            if not checkbox.isChecked() or not checkbox.isEnabled() or tile.url in existing.values():
                continue
            base_name = tile.display_name(self.language)
            name = base_name
            suffix = 2
            while name in existing:
                name = f"{base_name} ({suffix})"
                suffix += 1
            prefix = f"{CONNECTIONS}/{name}"
            self.settings.setValue(f"{prefix}/url", tile.url)
            self.settings.setValue(f"{prefix}/zmin", tile.min_zoom)
            self.settings.setValue(f"{prefix}/zmax", tile.max_zoom)
            existing[name] = tile.url
            added.append(tile.url)

        self.settings.sync()
        self.iface.reloadConnections()
        self.refresh_options()
        self.update_selection()
        saved = set(self.connections().values())
        count = sum(url in saved for url in added)
        if count == len(added):
            self.status.setText(self.tr_text(f"{count} 件を「XYZ Tiles」に追加しました。", f"Added {count} to XYZ Tiles."))
        else:
            errors = len(added) - count
            self.status.setText(self.tr_text(f"追加 {count} 件、登録エラー {errors} 件", f"Added {count}; {errors} failed."))
