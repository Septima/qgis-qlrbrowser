# -*- coding: utf-8 -*-
from qgis.PyQt import QtCore
from .qgissettingmanager import *

pluginName = "QlrBrowser"

class Settings(SettingManager):
    settings_updated = QtCore.pyqtSignal()

    def __init__(self):
        SettingManager.__init__(self, pluginName)
        self.add_setting(String('baseDirectory', Scope.Global, ''))
        self.add_setting(Stringlist('baseDirectories', Scope.Global, []))
        self.add_setting(String('sortDelimitChar', Scope.Global, '~'))
        self.add_setting(Integer('maxFileSystemObjects', Scope.Global, 5000))
        self.add_setting(Bool('useSortDelimitChar', Scope.Global, True))

    def base_directories(self):
        """
        Returns the list of configured base directories, without empty or duplicate entries.
        Migrates the legacy single 'baseDirectory' value when no list has been stored yet.
        """
        value = self.value('baseDirectories')
        # QSettings returns a plain string instead of a list when the list holds one item
        if isinstance(value, str):
            value = [value] if value else []
        paths = list(value or [])

        if not paths:
            legacy = self.value('baseDirectory')
            if legacy:
                paths = [legacy]

        result = []
        for path in paths:
            path = (path or '').strip()
            if path and path not in result:
                result.append(path)
        return result

    def set_base_directories(self, paths):
        self.set_value('baseDirectories', list(paths))

    def emit_updated(self):
        self.settings_updated.emit()
