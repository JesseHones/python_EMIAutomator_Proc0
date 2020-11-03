#coding=utf-8
"""
The EM-ISight Ubiquitous Server Application [USA] is a communication port 
that will allow user written custom applications to interface with the EM-ISight 
measurement automation by sending a series ASCII based commands. The USA 
port is a TCPIP socket on the EM-ISight controller (typically a PC), that 
can be connected to a network switch, or communication network of instruments 
where a user written application can send commands to each instrument to 
automate a measurement process. The USA port is by default a TCPIP socket, 
but it can also be accessed through a VISA alias.
"""

"""
USA Automation Server - Simplified Version - 1.0.0.110
"""

import sys
from PyQt5.QtWidgets import QApplication
from EMIautomator_Python_src.EMI_GUISupport import EMIGUISupport


if __name__ == '__main__':
    APP = QApplication(sys.argv)
    WINDOW = EMIGUISupport()
    WINDOW.show()
    sys.exit(APP.exec_())
