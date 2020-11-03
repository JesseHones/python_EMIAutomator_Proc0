# coding=utf-8
from PyQt5.QtCore import *
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import pyqtSignal


class EMIEventLog(QObject):
    """
    Log each and every event into the Line Edit
    """
    updateStatusSignal = pyqtSignal(str)

    def __init__(self, parent=None):
        QObject.__init__(self)

    def updatestatus(self, thestatus):
        """ Updates the Status in the Logger"""
        QApplication.processEvents()
        self.updateStatusSignal.emit(thestatus)
        