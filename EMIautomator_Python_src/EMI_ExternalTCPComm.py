# coding=utf-8
from EMIautomator_Python_src.EMI_TCPComm import TCPSocketComm
from EMIautomator_Python_src.EMI_EventLog import EMIEventLog
from PyQt5 import QtCore


class ExternalTCPComm(QtCore.QObject):
    """
    ExternalTCPComm class is used to communicate with the external instrument.
    USER has complete code int the respective fields like IDN,
    GETMeasurement, SETParamter
    """
    updateStatusSignal = QtCore.pyqtSignal(str)
    timeout = 0

    def __init__(self, theeventlog):
        QtCore.QObject.__init__(self, parent=None)
        self.timeout = 100
        self.theeventlog = theeventlog
        self.thecomm = None
        self.ipaddress = None
        self.port = None

    def init(self, ipaddress, port):
        """
        Initalize the external Instrument
            :param ipaddress: IP address of the external instrument
            :param port: Port address of external instrument
        """
        try:
            self.ipaddress = ipaddress
            self.port = port

            # ToDo::
            """
            *************************************************************
                                    NOTE to USER
            *************************************************************
                add code here to communicate with your test device status
                if you want to use a VISA (NIVisa or AgilentVISA)
                you will need to write your own wrapper class for the visa32.dll
                then instantiate that wrapper class instead of EMI_TCPComm class
            **************************************************************
                                    END NOTE to USER
            **************************************************************
            self.thetcpcomm = TCPSocketComm(theeventlog)

            # Initalize the communication
            host_ipaddress = socket.gethostbyname(socket.gethostname())
            reply = self.thetcpcomm.connect(host_ipaddress, 555)

            Thread.sleep(100);
            """
        except Exception as e:
            self.theeventlog.updatestatus(
                'External_TCPIP_InstrumentDriver.init() Exception:' + str(e))

    def idn(self):
        """ Get the instrument Identification Number """
        try:
            return self.thecomm.query('*IDN?', self.timeout)
        except Exception as e:
            self.theeventlog.updatestatus(
                'External_TCPIP_InstrumentDriver.init() Exception: ' + str(e))
        return ''

    def initmeas(self):
        """ Initalize the Instrument """
        try:
            self.thecomm.send('initMeas')
        except Exception as e:
            self.theeventlog.updatestatus(
                'External_TCPIP_InstrumentDriver.initMeas() Exception: ' + str(e))

    def ismeasready(self):
        """ Check if the measurement is ready to fetch the data """
        try:
            """
            EXAMPLE CODE -> UNCOMMENT if using real device
            String strResult;
            int result;

            try{
                //timeout should be a long time as it may take up to 3 minutes for analyzer to init
                //100 = 1 second timeOut
                strResult = theComm.query("MEASRDY", 3000).trim();

                if(strResult.length() == 1){
                    result = Integer.parseInt(strResult.trim());

                    if(result == 1){
                        return true;
                    }else{
                        return false;
                    }

                }else{
                    //query result is not 0 or 1 or has extra characters
                    theeventlog.UpdateStatus(
                        "External_TCPIP_InstrumentDriver.isMeasReady() unexpected result: "
                        + strResult);
                    return false;
                }

            }catch(Exception eX){
                theeventlog.UpdateStatus(
                    "External_TCPIP_InstrumentDriver.isMeasReady() Exception: " + eX.toString());
            }

            """
            return True
        except Exception as e:
            self.theeventlog.updatestatus(
                'External_TCPIP_InstrumentDriver.ismeasready() Exception ' + str(e))
            return False

    def close(self):
        """ Close the External Instrument """
        print("Close")
