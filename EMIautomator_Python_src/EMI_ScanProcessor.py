import sys, os
from PyQt5 import QtCore

from EMIautomator_Python_src.EMI_EventLog import EMIEventLog
from EMIautomator_Python_src.EMI_Driver import EMIDriver
from EMIautomator_Python_src.EMI_ScanStatus import EMIScanStatus
from EMIautomator_Python_src.EMI_ScanProcessor_SAThrd import EMIScanProcessorSAThrd, ScanMode
from EMIautomator_Python_src.EMI_ExternalTCPComm import ExternalTCPComm


class EMIScanProcessor(QtCore.QObject):
    """ EMIScanProcessor class is used to initialize communication with the
    external instrument and EM-ISight, start scan , stop and reset scan,
    and close the connection with the TCP Client """

    updateStatusSignal = QtCore.pyqtSignal(str)

    def __init__(self, theeventlog):
        QtCore.QObject.__init__(self)
        self.isinitialized = False
        self.theeventlog = theeventlog
        self.thescan_status = EMIScanStatus()
        self.theemisight_driver = EMIDriver(theeventlog,
                                            self.thescan_status)
        self.theSpecAn_scan_thrd = EMIScanProcessorSAThrd(self,
                                                          self.theemisight_driver,
                                                          self.theeventlog,
                                                          self.thescan_status)
        self.myexternal_instrument = None

    def initcomm(self, ipaddress, port):
        """
        Initalize communication with the EM-ISight
            :param ipaddress: IP Address of the EM-ISight
            :param port: Port number of the EM-ISight
        """
        try:
            # Initializing Driver
            self.theeventlog.updatestatus(
                'Scan Processor: Initalizing EMiSight Driver')
            self.theemisight_driver.init(ipaddress, port)

            # Connect to the EMISight Driver
            self.theeventlog.updatestatus(
                'Scan Processor: Connecting to EMISight USA Automation Driver')

            # Getting the EMISight Driver details
            self.theeventlog.updatestatus(str(self.theemisight_driver.idn()))
            self.isinitialized = True
        except Exception as e:
            self.theeventlog.updatestatus('Scan Processor: init Comm Exception' + str(e))
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)

    def initexternal_comm(self, ipaddress, port):
        """
        Initalize the Communication with External Instrument
            :param ipaddress: IP address of the External Instrument
            :param port: Port number of the External Instrument
        """
        try:
            self.theeventlog.updatestatus('ScanProcessor: Init initExternalComm driver.')

            self.myexternal_instrument = ExternalTCPComm(self.theeventlog)
            self.myexternal_instrument.init(ipaddress, port)

            self.theeventlog.updatestatus('ScanProcessor: testing initExternalComm driver.')
            # self.theeventlog.updatestatus(str(self.myexternal_instrument.idn()))

            self.isinitialized = True
        except Exception as e:
            self.theeventlog.updatestatus('ScanProcessor.initExternalComm() Exception: ' + str(e))

    def startareascan_emisightspecan(self):
        """
        Start the EM-ISight Spectrum Analyzer Scan
        """
        try:
            if self.isinitialized:
                # Stop the Scan
                self.stopresetemi_scan()

                # Reset the Scan
                self.resetautomator_scan()

                # Load the Profile
                self.theeventlog.updatestatus('SpecAn_thrd: loadLast')
                self.load_emisight_profile()

                # set the scan mode (enable and disable spectrum control)
                self.theeventlog.updatestatus('SpecAn_thrd: SetScanType')
                bln_result = self.theemisight_driver.setscantype(ScanMode.AnalyzerMode.value)

                if bln_result:
                    self.thescan_status.scaninitalized = True
            else:
                # Warning to the user
                print('self.initalized is not initalized')
        except Exception as e:
            self.theeventlog.updatestatus(
                'ScanProcessor.startAreaScan_EMISight() Exception:' + str(e))

    def stopresetemi_scan(self):
        """
        Stop and reset the EM-ISight Scan
        """
        try:
            if self.isinitialized:
                # Set Flag to close any scanning thread
                self.thescan_status.stopScan = True
                # Press the stop button in the Measurement form
                self.theemisight_driver.stopscan()
                # Close the dataReview or measurement form
                self.theemisight_driver.resetscan()
                # Reset the Automator scan
                self.thescan_status.reset()
            else:
                print('Stop reset EMI Scan')
        except Exception as e:
            self.theeventlog.updatestatus('ScanProcessor.stopResetScan() Exception: ' + str(e))

    def load_emisight_profile(self):
        """
        Load the EMISight Profile
        """
        try:
            if self.thescan_status.profileName.upper().startswith('LASTPROFILE'):
                if not self.thescan_status.emiPointsFromFile:
                    self.theemisight_driver.loadlast()
            else:
                if not self.thescan_status.emiPointsFromFile:
                    self.theemisight_driver.loadprofile(self.thescan_status.profileName)
        except Exception as e:
            self.theeventlog.updatestatus(
                'EMISighSpecAn_thrd.load_emisight_profile Exception: ' + str(e))

    def resetautomator_scan(self):
        """
        Reset the EMISight Scan
        """
        self.thescan_status.stopScan = False
        self.thescan_status.reset()

    def closethreads(self):
        """
        Close the EMISight and Instrument Sessions
        """
        # Close the EM-ISight TCP Communication
        if self.theemisight_driver is not None:
            # Close the Socket connection
            self.theemisight_driver.thetcpcomm.close()
            # Stop the thread

        # If the external Instrument session is created
        # close the external instrument session

        # # Close the Spectrum Analyzer TCP Communication
        # if self.theSpecAn_scan_thrd is not None:
        #     self.theSpecAn_scan_thrd.join()
