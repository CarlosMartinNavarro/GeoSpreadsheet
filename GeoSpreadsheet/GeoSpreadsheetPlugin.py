# -*- coding: utf-8 -*-
"""
/***************************************************************************
 GeoSpreadsheetPlugin
                                 A QGIS plugin
 Load layers from MS Excel and OpenOffice spreadsheets
                              -------------------
        begin                : 2014-10-30
        git sha              : $Format:%H$
        copyright            : (C) 2014 by Camptocamp
        email                : info@camptocamp.com
 ***************************************************************************/

/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
"""

import os.path

from qgis.core import Qgis, QgsProject, QgsVectorLayer
from qgis.PyQt import QtCore, QtGui, QtWidgets

from .widgets.GeoSpreadsheetDialog import GeoSpreadsheetDialog


PLUGIN_DIR = os.path.dirname(__file__)
ICON_PATH = os.path.join(
    PLUGIN_DIR, "resources", "icon", "GeoSpreadsheet.svg"
)


class GeoSpreadsheetPlugin(QtCore.QObject):
    """QGIS Plugin Implementation."""

    def __init__(self, iface):
        """Constructor.

        :param iface: An interface instance that will be passed to this class
            which provides the hook by which you can manipulate the QGIS
            application at run time.
        :type iface: QgsInterface
        """
        super(GeoSpreadsheetPlugin, self).__init__()
        self.iface = iface
        self.plugin_dir = PLUGIN_DIR
        self.action = None

        locale = QtCore.QSettings().value("locale/userLocale")[0:2]
        locale_path = os.path.join(
            self.plugin_dir, "i18n", "GeoSpreadsheet_{}.qm".format(locale)
        )

        if os.path.exists(locale_path):
            self.translator = QtCore.QTranslator()
            self.translator.load(locale_path)

            if QtCore.qVersion() > "4.3.3":
                QtCore.QCoreApplication.installTranslator(self.translator)

    def initGui(self):
        self.action = QtWidgets.QAction(
            QtGui.QIcon(ICON_PATH),
            self.tr("GeoSpreadsheet\u2026"),
            self.iface.mainWindow(),
        )
        self.action.setObjectName("GeoSpreadsheetAction")
        self.action.setToolTip(
            self.tr("Create a QGIS layer from a spreadsheet file")
        )
        self.action.setStatusTip(
            self.tr("Open the GeoSpreadsheet import dialog")
        )
        self.action.setWhatsThis(
            self.tr(
                "Open GeoSpreadsheet to create a QGIS layer from an ODS, XLS, or XLSX file."
            )
        )
        self.action.triggered.connect(self.showDialog)
        if Qgis.QGIS_VERSION_INT > 20400:
            self.iface.addLayerMenu().addAction(self.action)
        else:
            menu = self.iface.layerMenu()
            for action in menu.actions():
                if action.isSeparator():
                    break
            self.iface.layerMenu().insertAction(action, self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        if self.action is not None:
            if Qgis.QGIS_VERSION_INT > 20400:
                self.iface.addLayerMenu().removeAction(self.action)
            else:
                self.iface.layerMenu().removeAction(self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action.deleteLater()
            self.action = None

    def showDialog(self):
        dlg = GeoSpreadsheetDialog(self.iface.mainWindow())
        dlg.show()
        if dlg.exec_():
            layer = QgsVectorLayer(dlg.vrtPath(), dlg.layerName(), "ogr")
            layer.setProviderEncoding("UTF-8")
            if not layer.isValid():
                print("Layer failed to load")
            else:
                QgsProject.instance().addMapLayer(layer)
        dlg.deleteLater()
