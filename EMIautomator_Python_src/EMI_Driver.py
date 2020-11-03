#coding=utf-8
import socket
from PyQt5 import QtCore
from EMIautomator_Python_src.EMI_ExternalTCPComm import ExternalTCPComm
from EMIautomator_Python_src.EMI_TCPComm import TCPSocketComm


class EMIDriver(QtCore.QObject):
    """
    EM-ISight driver contain all the commands that can be used to communicate
    with the EM-ISight
    """

    updateStatusSignal = QtCore.pyqtSignal(str)

    def __init__(self, theeventlog, scanstatus=None):
        QtCore.QObject.__init__(self)

        self.timeout = 100
        self.theeventlog = theeventlog
        self.theexternalcomm = ExternalTCPComm(theeventlog)
        self.thetcpcomm = TCPSocketComm(theeventlog)
        self.scanstatus = scanstatus

    def init(self, ipaddress, port):
        """
        Initalize the TCP Communication with the EM-ISight Software
            :param ipaddress: IP Address of the EM-ISight(Local Address)
            :param port: Port number of the EM-ISight
        """
        reply = ''
        try:
            self.theeventlog.updatestatus('EMISight Driver: IP: ' + ipaddress)
            host_ipaddress = socket.gethostbyname(socket.gethostname())
            self.theeventlog.updatestatus('EMISight Driver: host IP: ' + host_ipaddress)
            if "LOCALHOST" in ipaddress.upper() :
                ipaddress = host_ipaddress
            #reply = self.thetcpcomm.connect(host_ipaddress, 555)
            reply = self.thetcpcomm.connect(ipaddress, 555)

        except Exception as e:
            self.theeventlog.updatestatus('EMISight Driver: init Exception' + str(e))
        return reply

    def idn(self):
        """
        Send Instrument Identification Number query to the EM-ISight
        """
        strresult = ''
        try:
            strresult = self.thetcpcomm.query('*IDN?', 100)
            print(strresult)
        except Exception as e:
            self.theeventlog.updatestatus('EMISight Driver: IDN Exception:' + str(e))
        return strresult

    def setscantype(self, scantype):
        """
        Set the Scan type in the EM-ISight Software
        """
        result = False
        try:
            strresult = self.thetcpcomm.query("EMIProc:setType " + str(scantype), 100).strip()

            if len(strresult) >= 1:
                result = True if int(strresult) == 1 else False
            else:
                self.theeventlog.updatestatus(
                    'EMISight_Driver.setScanType() unexpected result: ' + str(strresult))
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_Driver.setScanType() Exception ' + str(e))

        return result

    def loadlast(self):
        """
        Load the last used profile in the EM-ISight
        """
        try:
            response = self.thetcpcomm.query('EMIProf:LoadLast', 100)
            self.theeventlog.updatestatus('EMISight_driver.loadLast() response: ' 
            + str(response))
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.loadLast() Exception: ' + str(e))

    def loadprofile(self, profilename):
        """
        Load Previously saved profile from the EM-ISight with particular profile name
        """
        try:
            response = self.thetcpcomm.query('EMIProf:Load ' + profilename, 3000)
            self.theeventlog.updatestatus('EMISight_driver.loadProfile() response: ' 
            + str(response))
        except Exception as e:
            self.theeventlog.updatestatus(
                'EMISight_driver.loadProfile() Exception: '+ str(e))

    def loadsasettings(self, sasettingsname):
        """
        Load Spectrum Analyzer Settings in the EM-ISight
        """
        result = False
        try:
            strresult = self.thetcpcomm.query('EMIProf:LoadSASettings '
                                              + str(sasettingsname), 100).strip()
            if len(strresult) >= 1:
                result = True if int(strresult) == 1 else False
            else:
                self.theeventlog.updatestatus(
                    'EMISight_Driver.loadSASettings() unexpected result: ' + strresult)
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.loadSASettings() Exception: ' + str(e))
        return result

    def getnum_sp(self):
        """
        Get the number of SP layers in the EM-ISight
        """
        result = 0
        try:
            strresult = self.thetcpcomm.query('EMIProf:GetNumSPL', 100).strip()
            if len(strresult) >= 1:
                result = int(strresult)
                self.theeventlog.updatestatus('Number of SP Layers - ' + str(result))
            else:
                self.theeventlog.updatestatus(
                    'EMISight_Driver.getnum_SP() unexpected result: ' + str(strresult))
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.getNum_SP() Exception: ' + str(e))
        return result

    def getnum_xpts(self, splayer):
        """
        Get number of X points on the SP layer
        """
        result = 0
        try:
            strresult = self.thetcpcomm.query('EMIProf:GetNumXpts ' + str(splayer), 100).strip()
            result = int(strresult) if int(strresult) >= 1 else 0
            self.theeventlog.updatestatus(
                'X Points ' + str(result) + ' for SP Layer ' + str(splayer))
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.getNumXpts() Exception: ' + str(e))
        return result

    def getnum_ypts(self, splayer):
        """
        Get number of Y Points on the SP Layer
        """
        result = 0
        try:
            strresult = self.thetcpcomm.query('EMIProf:GetNumYpts ' + str(splayer), 100).strip()
            result = int(strresult) if int(strresult) >= 1 else 0
            self.theeventlog.updatestatus(
                'Y Points ' + str(result) + ' for SP Layer ' + str(splayer))
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.getNumYpts() Exception: ' + str(e))
        return result

    def getnum_theta(self, splayer):
        """
        Get the number of theta on the SP Layers
        """
        result = 0
        try:
            strresult = self.thetcpcomm.query('EMIProf:GetNumTheta ' + str(splayer), 100)
            result = int(strresult) if int(strresult) >= 1 else 0
            self.theeventlog.updatestatus(
                'Theta ' + str(result) + ' for SP Layer ' + str(splayer))
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.getNumTheta() Exception: ' + str(e))
        return result

    def startscan(self):
        """
        Start the EM-ISight Scan
        """
        try:
            response = self.thetcpcomm.query('EMIProc:start', 100)
            self.theeventlog.updatestatus(
                'EMISight_driver.startScan() response: ' + response)
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.startScan() Exception: ' + str(e))

    def stopscan(self):
        """
        Stop the EM-ISight Scan
        """
        try:
            # response = str(self.theexternalcomm.query('EMIProc:stop', 3000))
            response = self.thetcpcomm.query('EMIProc:stop', 100)
            self.theeventlog.updatestatus(
                'EMISight_driver.stopScan() response: ' + response)
        except Exception as e:
            self.theeventlog.updatestatus(
                'EMISight_driver.stopScan() Exception: ' + str(e))

    def resetscan(self):
        """
        Reset the EM-ISight Scan
        """
        try:
            response = str(self.thetcpcomm.query('EMIProc:reset', 100))
            self.theeventlog.updatestatus(
                'EMISight_driver.resetScan() response: ' + response)
        except Exception as e:
            self.theeventlog.updatestatus(
                'EMISight_driver.resetScan() Exception: ' + str(e))

    def nextpoint(self):
        """
        Move the Robot to the Next Point
        """
        result = False
        try:
            strresult = self.thetcpcomm.query('EMIProc:nextPoint', 100).strip()
            if len(strresult) == 1:
                result = True if int(strresult) == 1 else False
            else:
                self.theeventlog \
                .updatestatus('EMISight_Driver.nextPoint() unexpected result: ' + str(strresult))
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.nextPoint() Exception: ' + str(e))
        return result

    def isrobotready(self):
        """
        Check if the Robot is ready or not after moving to each point
        """
        result = False
        try:
            strresult = str(self.thetcpcomm.query('EMISYSTEM:STAT:ROBRDY', 100)).strip()
            if len(strresult) == 1:
                result = True if int(strresult) == 1 else False
            else:
                self.theeventlog.updatestatus(
                    'EMISight_Driver.robotReady() unexpected result: ' + str(strresult))
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.robotReady() Exception: ' + str(e))
        return result

    def ismeasready(self):
        """
        Check if the Measurement is Ready or not
        """
        result = False
        try:
            strresult = str(self.thetcpcomm.query('EMISYSTEM:STAT:MEASRDY', 100)).strip()
            if len(strresult) == 1:
                result = True if int(strresult) == 1 else False
            else:
                self.theeventlog.updatestatus(
                    'EMISight_Driver.isMeasReady() unexpected result: ' + str(strresult))
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.isMeasReady() Exception: ' + str(e))
        return result

    def initmeas(self):
        """
        Initalize the Measurement
        """
        result = False
        try:
            strresult = str(self.thetcpcomm.query('EMIMeas:initMeas', 100)).strip()
            if len(strresult) == 1:
                result = True if int(strresult) == 1 else False
            else:
                self.theeventlog.updatestatus(
                    'EMISight_Driver.initMeas() unexpected result: ' + strresult)
        except Exception as e:
            self.theeventlog.updatestatus('EMISight_driver.initMeas() Exception: ' + str(e))
        return result

    def help(self):
        """
        Send the help command will return all the supported command
        """
        strresult = ''
        try:
            strresult = self.thetcpcomm.query('help', 100)
            self.theeventlog.updatestatus(
                "EMISight Help - " + strresult)
        except Exception as e:
            self.theeventlog.updatestatus('EMISight Driver: help Exception:' + str(e))
        return strresult

    def quit(self):
        """
        Description: This command close the current session.
        The automation server will be reset, and wait for one connection.
        """
        strresult = ''
        try:
            strresult = self.thetcpcomm.query('quit', 100)
            self.theeventlog.updatestatus(
                "EMISight quit - " + strresult)
        except Exception as e:
            self.theeventlog.updatestatus('EMISight Driver: quit Exception:' + str(e))
        return strresult

'''
*"*IDN?" + System.Environment.NewLine +
"EMISystem:STAT:MeasRdy" + System.Environment.NewLine +
"EMISystem:STAT:SpecAnEnabled" + System.Environment.NewLine +
"EMISystem:STAT:RobReady" + System.Environment.NewLine +
"EMISystem:STAT:getCurSPPoint" + System.Environment.NewLine +
"EMISystem:STAT:getEMIPoint" + System.Environment.NewLine +
"EMISystem:SHUTDOWN" + System.Environment.NewLine +
"EMIRobot:move:EMIPoint X#,Y#,Z#[,Xr#,Yr#,Zr#]" + System.Environment.NewLine +
"EMIRobot:MOVE:JogX #" + System.Environment.NewLine +
"EMIRobot:MOVE:JogY #" + System.Environment.NewLine +
"EMIRobot:MOVE:JogZ" + System.Environment.NewLine +
"EMIRobot:MOVE:Jogtheta" + System.Environment.NewLine +
"EMIRobot:MOVE:Safe" + System.Environment.NewLine +
"EMIRobot:MOVE:SPPoint Layer#,Theta#,X#,Y#[,Z0# ]" + System.Environment.NewLine +
"EMIRobot:MOVE:Ref" + System.Environment.NewLine +
"EMIProf:LoadLast" + System.Environment.NewLine +
"EMIProf:LoadProfile PROFILENAME" + System.Environment.NewLine +
"EMIProf:LoadSASettings SASettingsName" + System.Environment.NewLine +
"EMIProf:GetNumSPLayer" + System.Environment.NewLine +
"EMIProf:GetNumXpts layer#" + System.Environment.NewLine +
"EMIProf:GetNumYpts layer#" + System.Environment.NewLine +
"EMIProf:GetNumTheta layer#" + System.Environment.NewLine +
"EMIProc:setType #" + System.Environment.NewLine +
"EMIProc:start" + System.Environment.NewLine +
"EMIProc:nextpoint" + System.Environment.NewLine +
"EMIProc:end" + System.Environment.NewLine +
"EMIProc:reset" + System.Environment.NewLine +
"EMIMeas:RelSpecAn" + System.Environment.NewLine +
"EMIMeas:activateSpecAn" + System.Environment.NewLine +
"EMIMeas:initMeas" + System.Environment.NewLine +
"EMIMeas:setPassFail" + System.Environment.NewLine +
'''
