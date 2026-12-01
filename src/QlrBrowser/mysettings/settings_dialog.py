# -*- coding: utf-8 -*-
import os
from qgis.PyQt import QtGui, uic
from qgis.PyQt.QtWidgets import QFileDialog, QMessageBox
from qgis.gui import (QgsOptionsPageWidget)
from qgis.PyQt.QtWidgets import QVBoxLayout
from .qgissettingmanager import *



WIDGET, BASE = uic.loadUiType(
    os.path.join(os.path.dirname(__file__), 'settings_dialog.ui')
)

class ConfigOptionsPage(QgsOptionsPageWidget):

    def __init__(self, parent, settings):
        super(ConfigOptionsPage, self).__init__(parent)
        self.settings = settings
        self.config_widget = ConfigDialog(self.settings)
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)
        layout.addWidget(self.config_widget)
        self.setObjectName('qkrBrowserOptions')

    def apply(self):
        self.config_widget.accept_dialog()
        self.settings.emit_updated()

def _is_same_or_nested(path_a, path_b):
    """Returns True if path_a equals path_b or lies inside it (or vice versa)."""
    a = os.path.join(os.path.realpath(path_a), '')
    b = os.path.join(os.path.realpath(path_b), '')
    return a.startswith(b) or b.startswith(a)


class ConfigDialog(WIDGET, BASE, SettingDialog):
    def __init__(self, settings):
        super(ConfigDialog, self).__init__(None)
        self.setupUi(self)
        self.settings = settings
        # The list of base directories is stored manually (not via widget binding),
        # so the setup of SettingDialog below will not touch it.
        SettingDialog.__init__(self, settings)
        self.addButton.clicked.connect(self.addBaseDirectory)
        self.removeButton.clicked.connect(self.removeBaseDirectory)

    def _listed_directories(self):
        return [self.baseDirectoryList.item(i).text() for i in range(self.baseDirectoryList.count())]

    def addBaseDirectory(self):
        start = self._listed_directories()[-1] if self.baseDirectoryList.count() else ''
        directory = QFileDialog.getExistingDirectory(self, self.tr(u"Base directory"), start)
        if not directory:
            return
        existing = self._listed_directories()
        for other in existing:
            if _is_same_or_nested(directory, other):
                QMessageBox.warning(
                    self,
                    self.tr(u"Base directory"),
                    self.tr(u"The directory cannot be added because it is the same as, or inside/contains, '{}'.").format(other))
                return
        self.baseDirectoryList.addItem(directory)

    def removeBaseDirectory(self):
        for item in self.baseDirectoryList.selectedItems():
            self.baseDirectoryList.takeItem(self.baseDirectoryList.row(item))

    def set_widgets_from_values(self):
        SettingDialog.set_widgets_from_values(self)
        if not hasattr(self, 'baseDirectoryList'):
            return
        self.baseDirectoryList.clear()
        for path in self.settings.base_directories():
            self.baseDirectoryList.addItem(path)

    def set_values_from_widgets(self):
        SettingDialog.set_values_from_widgets(self)
        self.settings.set_base_directories(self._listed_directories())

