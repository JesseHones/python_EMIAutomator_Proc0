# coding=utf-8

import time
from threading import Thread
from PyQt5 import QtCore


class EMIFromUpdateThrd(Thread, QtCore.QObject):
    """ Update the Main GUI continously """
    updateScanStatusSignal = QtCore.pyqtSignal(int)

    def __init__(self, thestatus=None):
        Thread.__init__(self)
        QtCore.QObject.__init__(self)
        self.thestatus = thestatus

    def run(self):
        try:
            condition = True
            while condition:
                self.updateScanStatusSignal.emit(self.thestatus.scanState)
                time.sleep(0.1)
                if self.thestatus.killChildren:
                    condition = False
        except Exception as e:
            print('EMI Automator Form Update_ Thrd : Exception', str(e))
