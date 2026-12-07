from qgis.core import QgsNetworkAccessManager, QgsSettings
from qgis.PyQt.QtCore import QUrl, Qt
from qgis.PyQt.QtGui import QPixmap
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest
from qgis.PyQt.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QGridLayout, QLabel, QScrollArea,
    QVBoxLayout, QWidget,
)

try:
    from qgis.PyQt.QtGui import QAction
except ImportError:
    from qgis.PyQt.QtWidgets import QAction

from .catalog import TILES


TITLE = "XYZ Tile Adder"
CONNECTIONS = "connections/xyz/items"


class JapanXyzPlugin:
    def __init__(self, iface):
        self.iface = iface

    def initGui(self):
        self.action = QAction(TITLE, self.iface.mainWindow())
        self.action.triggered.connect(self.open_catalog)
        self.iface.addPluginToMenu(TITLE, self.action)

    def unload(self):
        self.iface.removePluginMenu(TITLE, self.action)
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
        self.setWindowTitle(TITLE)
        self.resize(730, 660)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("使いたいタイルを選ぶと、ブラウザの「XYZ Tiles」に登録できます。"))
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        content = QWidget(scroll)
        grid = QGridLayout(content)
        grid.setColumnStretch(1, 1)
        scroll.setWidget(content)
        layout.addWidget(scroll)

        self.status = QLabel(self)
        layout.addWidget(self.status)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        buttons.rejected.connect(self.reject)
        self.add_button = buttons.addButton("追加", QDialogButtonBox.ButtonRole.ActionRole)
        self.add_button.clicked.connect(self.add_connections)
        layout.addWidget(buttons)

        category = None
        row = 0
        for tile in TILES:
            if tile.category != category:
                category = tile.category
                grid.addWidget(QLabel(f"<b>{category}</b>"), row, 0, 1, 2)
                row += 1

            preview = QLabel("読み込み中")
            preview.setFixedSize(116, 96)
            preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
            preview.setToolTip(f"プレビュー地点：{tile.preview_place}")
            grid.addWidget(preview, row, 0)

            details = QWidget()
            stack = QVBoxLayout(details)
            stack.setContentsMargins(4, 0, 4, 0)
            checkbox = QCheckBox(tile.name)
            checkbox.toggled.connect(self.update_selection)
            stack.addWidget(checkbox)
            source = QLabel(
                f'<a href="{tile.source_url}">{tile.source}</a>'
                f' · ズーム {tile.min_zoom}～{tile.max_zoom}'
                f' · プレビュー {tile.preview_place}'
            )
            source.setOpenExternalLinks(True)
            stack.addWidget(source)
            if tile.credit:
                credit = QLabel(tile.credit)
                credit.setWordWrap(True)
                stack.addWidget(credit)
            grid.addWidget(details, row, 1)
            self.options.append((tile, checkbox))
            self.load_preview(tile, preview)
            row += 1

        self.refresh_options()
        self.update_selection()

    def load_preview(self, tile, label):
        request = QNetworkRequest(QUrl(tile.preview_url()))
        request.setTransferTimeout(10000)
        reply = QgsNetworkAccessManager.instance().get(request)
        self.replies.add(reply)
        reply.finished.connect(lambda: self.finish_preview(reply, label))

    def finish_preview(self, reply, label):
        self.replies.discard(reply)
        pixmap = QPixmap()
        if reply.error() == QNetworkReply.NetworkError.NoError and pixmap.loadFromData(reply.readAll()):
            label.setPixmap(pixmap.scaled(
                label.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        else:
            label.setText("画像なし")
            label.setToolTip(f"{label.toolTip()}\n{reply.errorString()}")
        reply.deleteLater()

    def cancel_previews(self):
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
        for tile, checkbox in self.options:
            registered = tile.url in existing.values()
            checkbox.setEnabled(not registered)
            checkbox.setText(tile.name + ("（登録済み）" if registered else ""))
            if registered:
                checkbox.setChecked(False)

    def update_selection(self):
        count = sum(box.isChecked() and box.isEnabled() for _, box in self.options)
        self.add_button.setEnabled(bool(count))
        self.status.setText(f"{count} 件を選択中")

    def add_connections(self):
        existing = self.connections()
        added = []
        for tile, checkbox in self.options:
            if not checkbox.isChecked() or not checkbox.isEnabled() or tile.url in existing.values():
                continue
            name = tile.name
            suffix = 2
            while name in existing:
                name = f"{tile.name} ({suffix})"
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
            self.status.setText(f"{count} 件を「XYZ Tiles」に追加しました。")
        else:
            self.status.setText(f"追加 {count} 件、登録エラー {len(added) - count} 件")
