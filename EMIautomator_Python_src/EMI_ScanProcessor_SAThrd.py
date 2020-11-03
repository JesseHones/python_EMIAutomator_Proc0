"""
EMIScanProcessorSA Thread is responsible for starting the scan in the EMISight
and completing the scan
"""

import threading
import time
import sys
from enum import Enum
import itertools
from PyQt5 import QtCore


class ScanMode(Enum):
    """ Different scan mode that USA Automation Server can support """
    AnalyzerMode = 0
    PassFailMode = 1
    BatchFreqMode = 2


class EMIScanProcessorSAThrd(threading.Thread, QtCore.QObject ):
    """
    EMISight Scan Processer Thread is responsible for completing the EM-ISight scan
    After USER clicks on button StartScan on the GUI it EMI Scan Processor Thread will
    start the scan and report status updates to the GUI
    """
    updateStatusSignal = QtCore.pyqtSignal(str)

    def __init__(self, theprocessor, theemisight_driver, theeventlog, thescanstatus):
        QtCore.QObject.__init__(self, parent=None)
        threading.Thread.__init__(self)
        self.theemisight_driver = theemisight_driver
        self.theeventlog = theeventlog
        self.thescan_status = thescanstatus
        self.thescan_status.stopScan = False
        self.theprocessor = theprocessor
        self.num_theta = 0
        self.num_xpts = 0
        self.num_ypts = 0
        self.isalive = threading.Event()
        self.isalive.set()

    def run(self):
        """
        Starts the EM-ISight Scan and runs continously until EM-ISight completes the scan
        """
        try:
            while not self.thescan_status.killChildren:
                # Get the Number of Layers, XPts, YPts, Theta
                if self.thescan_status.scaninitalized:
                    # Get the Number of SP Layers
                    num_sp_layers = self.theemisight_driver.getnum_sp()
                    self.thescan_status.total_layers = num_sp_layers

                    # Start the Scan
                    self.theemisight_driver.startscan()

                    for i in range(1, num_sp_layers):

                        # Get the XPoints, YPoints and Theta for Each layer
                        self.update_scanpoints(i)

                        # update the scanStatus object for the status labels
                        # we subtract 1 because we start counting at 0
                        self.thescan_status.totalLayer = num_sp_layers - 1

                        for j, k, l in itertools.product(range(self.num_theta),
                                                         range(self.num_xpts),
                                                         range(self.num_ypts)):

                            # Only comes into action when the USER clicks on Manual Button on GUI
                            # Check if the Manual Mode is selected or not
                            self.__wait_manualrobot()

                            # Move the robot to the next point and wait until it moves to the point
                            self.moverobot_and_wait()

                            # Only comes into action when the USER clicks on Manual Button on GUI
                            # Wait until we recevie the data from external instrument
                            self.__wait_externalinst()

                            # Only comes into action when the USER clicks on Manual Button on GUI
                            # Check if manual mode is activated or not
                            self.__wait_manualmeasure()

                            # Initalize the EMISight Spectrum Analyzer and 
                            # wait until EM-ISight fetches the spectrum analyzer data
                            self.initSA_wait_fetch()

                            # Update the ScanStatus Object
                            self.thescan_status.curLayer = i
                            self.thescan_status.curTheta = j + 1
                            self.thescan_status.curXpoint = k + 1
                            self.thescan_status.curYpoint = l + 1
                            self.thescan_status.scannedPoints += 1

                            self.theeventlog.updatestatus(
                                " ScanProc_SpecAn_thrd().run : Moving robot to point "
                                "Layer "
                                + str(i)
                                + " X: "
                                + str(self.thescan_status.curXpoint)
                                + " Y: "
                                + str(self.thescan_status.curYpoint))

                            if self.thescan_status.stopScan:
                                break
                        # Set the scanned points to 0
                        self.thescan_status.scannedPoints = 0
                        if self.thescan_status.stopScan:
                            break

                    # Reset the Status
                    self.theeventlog.updatestatus('EMISightSpecAn_thrd(): Scan Finished.')
                    self.thescan_status.reset()
                    self.thescan_status.scaninitalized = False
                else:
                    if self.thescan_status.killChildren:
                        self.theeventlog.updatestatus('ScanProc_SpecAn_thrd(): setScanType failed.')
        except Exception as e:
            self.theeventlog.updatestatus('EMISightSpecAn_thrd() Exception:' + str(e))

    def __wait_manualrobot(self):
        """
        Wait until the robot moves to the point
        """
        try:
            # Set the scan state on the GUI
            self.thescan_status.scanState = 0
            # Check if the scan state is manual or not
            if not self.thescan_status.manualScanMode:
                return

            while True:
                time.sleep(0.025)
                if not(self.thescan_status.waitRobot & (not self.thescan_status.stopScan)):
                    break
            self.thescan_status.waitRobot = True
        except Exception as e:
            self.theeventlog \
            .updatestatus('EMISighSpecAn_thrd.waiManualRobot() Exception: ' + str(e))

    def __wait_externalinst(self):
        """
        Wait until the external instrument gets data
        """
        try:
            self.thescan_status.scanState = 1

            if not self.thescan_status.manualScanMode:
                return

            while True:
                time.sleep(0.025)
                if not(self.thescan_status.waitExternal & (not self.thescan_status.stopScan)):
                    break
            self.thescan_status.waitExternal = True

        except Exception as e:
            self.theeventlog \
            .updatestatus('EMISighSpecAn_thrd.waiExternalInst() Exception: ' + str(e))

    def __wait_manualmeasure(self):
        """
        Wait until the measurement instrument gets the data
        """
        try:
            self.thescan_status.scanState = 3

            if not self.thescan_status.manualScanMode:
                return

            while True:
                time.sleep(0.025)
                if not(self.thescan_status.waitMeasure & (not self.thescan_status.stopScan)):
                    break

            self.thescan_status.waitMeasure = True
        except Exception as e:
            self.theeventlog \
            .updatestatus('EMISighSpecAn_thrd.waiManualMeasure() Exception: ' + str(e))

    def update_scanpoints(self, layerno):
        """
        Update the Scan Points
        """
        try:
            self.num_theta = self.theemisight_driver.getnum_theta(layerno)
            self.num_xpts = self.theemisight_driver.getnum_xpts(layerno)
            self.num_ypts = self.theemisight_driver.getnum_ypts(layerno)

            self.thescan_status.layer_current = layerno
            self.thescan_status.layer_theta = self.num_theta
            self.thescan_status.layer_xpoints = self.num_xpts
            self.thescan_status.layer_ypoints = self.num_ypts
            self.thescan_status.totalScanPointsLayer = self.thescan_status.totalscanpoints()
        except Exception as e:
            self.theeventlog \
            .updatestatus('EMISighSpecAn_thrd.update_scanpoints Exception: ' + str(e))

    def moverobot_and_wait(self):
        """
        Move robot to the next point and wait until it moves next point.
        During the start of the scan the robot usually takes more time to move to the point
        """
        try:
            if self.thescan_status.stopScan:
                return

            # Move the Robot to the next point
            while (not self.theemisight_driver.nextpoint()) & (not self.thescan_status.stopScan):
                time.sleep(0.025)

            # Wait until the robot moves to the point
            robotready = False
            while not robotready:
                time.sleep(0.025)
                if not ((not self.theemisight_driver.isrobotready()) &
                        (not self.thescan_status.stopScan)):
                    robotready = True
        except Exception as e:
            self.theeventlog \
            .updatestatus('EMISighSpecAn_thrd.update_scanpoints Exception: ' + str(e))

    def initSA_wait_fetch(self):
        """
        Initalize the Spectrum Analyzer in the EM-ISight and
        wait unitil the spectrum analzyer fetches the data
        """
        try:
            if self.thescan_status.stopScan:
                return

            # Initalize the EM-ISight Spectrum Analyzer
            while (not self.theemisight_driver.initmeas()) & (not self.thescan_status.stopScan):
                time.sleep(0.025)

            # Wait until spectrum analyzer has finished acquisition
            condition_2 = True
            while condition_2:
                time.sleep(0.025)
                if not ((not self.theemisight_driver.ismeasready()) &
                        (not self.thescan_status.stopScan)):
                    condition_2 = False
        except Exception as e:
            self.theeventlog.updatestatus('EMISighSpecAn_initSA_wait_fetch Exception: ' + str(e))
