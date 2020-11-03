""" 
USA Automation Script is very basic version of Automation. This script just 
just provides understanding on how to use external application to communicate with
the EM-ISight
"""

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QApplication, QWidget, QMainWindow
from PyQt5.QtWidgets import QMessageBox
from EMIautomator_Python_src.EMI_ScanProcessor import EMIScanProcessor
from EMIautomator_Python_src.EMI_EventLog import EMIEventLog
from EMIautomator_Python_src.EMI_FromUpdateThrd import EMIFromUpdateThrd
from EMIautomator_Python_src.EMI_GUI import *

class EMIGUISupport(QMainWindow, Ui_MainWindow):
    """ EMIGUISupport class is used to communicate with the UserInterface. 
    All the events and member functions related to UI are placed inside this class """

    def __init__(self, parent=None):
        """
        Initalizes the class
            :param parent=None:
        """
        QWidget.__init__(self, parent)

        self.setupUi(self)
        self.theProcessor = EMIScanProcessor(EMIEventLog())
        self.theProcessor.theeventlog.updateStatusSignal.connect(self.update_lineedit)
        self.txt_UpdateStatus.setText('APREL EMISight Automator '
                                      'example 1.0 for EMISight 4.5 Automation Server. \r\n\r\n')

        # Create the Update Thread
        self.create_updatethread()

        # Create the Scan Thread
        self.create_processorthread()

        # Set the Window Title
        self.setWindowTitle('EMISight Automator for EMI Sight 4.5')

        # Set EMI sight Automation Server IP Address
        self.txt_AutomationServerIP.setText('localhost')

        # Set EMI Sight Automation Server Port Address
        self.txt_AutomationServerPort.setText('555')

        # Disable identify EMI Sight until connect button is pressed
        self.btn_IdentifyEMISight.setEnabled(False)

        # Set Load Profile name to Last Profile
        self.txt_ProfileName.setText('LastProfile')

        # Set External Function Generator IPv4 Address
        self.txt_ExternalServer.setText('192.168.5.121')

        # Set External Function Generator Port Address
        self.txt_ExternalPort.setText('556')

        # Event raises when connect button is pressed
        self.btn_Connect.clicked.connect(self.btn_connect_clicked)

        # Event raises when identify EMI button is pressed
        self.btn_IdentifyEMISight.clicked.connect(self.btn_emisight_clicked)

        # Event raises when identify EMI button is pressed
        self.btn_ConnectExternal.clicked.connect(self.btn_connectexternal_clicked)

        # Event raises when identify EMI button is pressed
        self.btn_AnalyzerStartScan.clicked.connect(self.btn_analyzerstartscan_clicked)

        # Event raises when Analyzer Data: Automatic control mode is pressed
        self.rbtn_AnalyzerAutomatic.toggled.connect(self.rbtn_analyzerautomatic_clicked)

        # Event raises when Analyzer Data: Manual control mode is pressed
        self.rbtn_AnalyzerManual.toggled.connect(self.rbtn_analyzermanual_clicked)

        # Event raises when move next point is pressed
        self.btn_AnalyzerMoveNext.clicked.connect(self.btn_analyzermovenext_clicked)
        self.btn_AnalyzerInitExternal.clicked.connect(self.btn_analyzerinitexternal_clicked)
        self.btn_EMISigntMeasurement.clicked.connect(self.btn_emisightmeasurement_clicked)

        # Event raises when Stop/ Reset EMI Sight Scan is pressed
        self.pushButton.clicked.connect(self.btn_analyzerstopscan_clicked)

        # Event raises for Exit Button Click
        self.btn_Exit.clicked.connect(self.btn_exit_clicked)

        # Event raises for Help Button Click
        self.btn_help.clicked.connect(self.btn_help_clicked)

    def create_updatethread(self):
        """
        Create the update thread
        """
        # Initalize the Update Thread for continously updating the Text Box
        self.theupdate_thrd = EMIFromUpdateThrd(self.theProcessor.thescan_status)
        # Associate the signal with the update
        self.theupdate_thrd.updateScanStatusSignal.connect(self.updatescanstatus)
        # Start the Thread
        self.theupdate_thrd.start()

    def create_processorthread(self):
        """
        Create the processor thread
        """
        # Start the Thread
        self.theProcessor.theSpecAn_scan_thrd.start()
        # End the end after the form is closed
        self.theProcessor.theSpecAn_scan_thrd.demon = True

    def btn_connect_clicked(self):
        """
        Button Connect Click Event
        """
        try:
            # Update the Button Status
            self.update_lineedit('frmMain: Connect EMISight button pressed.')

            # Intilaizing the EMI Sight Scan Processor
            self.theProcessor.initcomm(str(self.txt_AutomationServerIP.text()),
                                       int(self.txt_AutomationServerPort.text()))
            # Enable the button identify
            self.btn_IdentifyEMISight.setEnabled(True)
        except Exception as e:
            self.update_lineedit('frmMain.bt_connect() Exception: ' + str(e))

    def btn_emisight_clicked(self):
        """
           Button Identify EM-ISight Click Event
        """
        try:
            # Update the Button Status
            self.update_lineedit('frmMain: Identify EMISight button pressed.')
            # Get the EMISight Version
            emisight_version = self.theProcessor.theemisight_driver.idn()
            # update the Log
            self.theProcessor.theeventlog.updatestatus(str(emisight_version))
        except Exception as e:
            self.update_lineedit('frmMain.bt_IdentifyEMISight() Exception: ' + str(e))

    def btn_connectexternal_clicked(self):
        """
            Button Connect External Event Click Event
        """
        self.update_lineedit('frmMain: ExternalConnect button pressed.')
        self.theProcessor.initexternal_comm(str(self.txt_ExternalServer.text()),
                                            int(self.txt_ExternalPort.text()))

    def btn_analyzerstartscan_clicked(self):
        """
            Button Start Scan Click Event
        """
        try:
            self.update_lineedit('frmMain: Start Scan Button Clicked ')
            self.theProcessor.thescan_status.profileName = str(self.txt_ProfileName.text())
            self.theProcessor.thescan_status.manualScanMode = self.rbtn_AnalyzerManual.isChecked()
            self.theProcessor.startareascan_emisightspecan()
        except Exception as e:
            self.update_lineedit('frmMain.bt_IdentifyEMISight() Exception: ' + str(e))

    def rbtn_analyzerautomatic_clicked(self):
        """
            Radio Button Check Event for Automatic Scan
        """
        self.update_lineedit('frmMain: SpecAn DataScan Auto Rbutton pressed.')

        if self.rbtn_AnalyzerAutomatic.isChecked():
            self.theProcessor.thescan_status.manualScanMode = False

    def btn_analyzerstopscan_clicked(self):
        """
            Button click event for Stop Scan
        """
        self.update_lineedit('frmMain: SpecAnData Scan Stop Reset Button Pressed')
        self.theProcessor.stopresetemi_scan()

    def updatescanstatus(self, testscanstate):
        """
            Update the Scan Status through the Thread
        """
        try:
            if self.theProcessor.thescan_status.scanState == 0:
                self.rbtn_AnalyzerMoveNext.setChecked(True)
            elif self.theProcessor.thescan_status.scanState == 1:
                self.rbtn_AnalyzerExternalInstrument.setChecked(True)
            elif self.theProcessor.thescan_status.scanState == 3:
                self.rbtn_AnalayzerEMIMeas.setChecked(True)

            self.lbl_Layer.setText(str('{0} of {1}'
                                       .format(self.theProcessor.thescan_status.layer_current,
                                               self.theProcessor.thescan_status.total_layers)))
            self.lbl_Theta.setText(str('{0} of {1}'
                                       .format(self.theProcessor.thescan_status.curTheta,
                                               self.theProcessor.thescan_status.layer_theta)))
            self.lbl_Xpoint.setText(str('{0} of {1}'
                                        .format(self.theProcessor.thescan_status.curXpoint,
                                                self.theProcessor.thescan_status.layer_xpoints)))
            self.lbl_YPoint.setText(str('{0} of {1}'
                                        .format(self.theProcessor.thescan_status.curYpoint,
                                                self.theProcessor.thescan_status.layer_ypoints)))
            self.lbl_ScanProgress.setText(
                str('{0} of {1}'
                    .format(self.theProcessor.thescan_status.scannedPoints,
                            self.theProcessor.thescan_status.totalScanPointsLayer)))
        except Exception as e:
            self.update_lineedit('frmMain.updateScanStatus() Exception: '+ str(e))

    def rbtn_analyzermanual_clicked(self):
        """
            Radio Button Click event for Manual Scan
        """
        self.update_lineedit('frmMain: SpecAn DataScan Manual Rbutton pressed.')

        if self.rbtn_AnalyzerManual.isChecked():
            self.theProcessor.thescan_status.manualscanMode = True

    def btn_analyzermovenext_clicked(self):
        """
            Button Click event for Move Next
        """
        self.update_lineedit('frmMain: SpecAn DataScan NextPoint button pressed.')
        self.theProcessor.thescan_status.waitRobot = False

    def btn_analyzerinitexternal_clicked(self):
        """
            Button Click event for Initalize External Instrument
        """
        self.update_lineedit('frmMain: SpecAn DataScan InitMeasure button pressed.')
        self.theProcessor.thescan_status.waitExternal = False

    def btn_emisightmeasurement_clicked(self):
        """
            Button Click event for EM-ISight Measurement
        """
        self.update_lineedit('frmmain: SpecAn DataScan EMiSight Measurement button pressed.')
        self.theProcessor.thescan_status.waitMeasure = False

    def btn_help_clicked(self):
        """
            Button Help Clicked
        """
        self.update_lineedit('frmMain: Help Button Clicked')
        self.theProcessor.theemisight_driver.help()

    def btn_exit_clicked(self):
        """
            Button Click event for Exit
        """
        # Check if the scan is running. If the SCAN is running stop the Scan
        # Close the socket, External, EMISight TCP connection
        if self.theProcessor.isinitialized:
            if self.theProcessor.thescan_status.scaninitalized:
                self.theProcessor.stopresetemi_scan()
                self.theProcessor.theemisight_driver.quit()
                self.theProcessor.closethreads()

        QApplication.processEvents()

        if self.theProcessor.thescan_status is not None:
            self.theProcessor.thescan_status.killChildren = True

        if self.theupdate_thrd is not None:
            self.theupdate_thrd.join()

        self.close()
        QtCore.QCoreApplication.instance().quit()

    def update_lineedit(self, thestatus):
        """
            Update the Line in Text Box
        """
        if len(self.txt_UpdateStatus.toPlainText()) > 12500:
            self.txt_UpdateStatus.setText("")

        self.txt_UpdateStatus.append(
            str(QtCore.QTime.currentTime().toString('hh:mm:ss:zzz'))
            + " " + thestatus)

        self.txt_UpdateStatus.selectAll()

    def closeEvent(self, event):
        # reply = QMessageBox.question(self, 'Message',
        #                              "Are you sure to quit?", QMessageBox.Yes |
        #                              QMessageBox.No, QMessageBox.No)

        self.btn_exit_clicked()

        # if reply == QMessageBox.Yes:
        #     event.accept()
            
        # else:
        #     event.ignore() 
        