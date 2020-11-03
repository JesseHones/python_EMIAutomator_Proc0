
This python script is written based on the Java program 
which designed by Jesse Hones. 

Note:This is an example. User has to be very cautious and careful when operating
the software with robot

*** License *** 
This is code under APREL INC and code should not be redistributed without 
authorization

*** Support ****
For any support regarding the software structure or class structure please review
USA Automation Server documentation. This code is provided as it is 
and support would be very limited unless user buys USA 
Automation Server Package from the APREL

For support with the code please contact at
support@aprel.com

*** Requirement ***
1. Python 3.6.4
2. pip 9.0.1
3. PyQt5 
4. QT Designer
5. Visual Studio Code or Some Editor 
6. EM-ISight 4.5.2449
7. pyinstaller 3.3.1(for software build)
For detailed instructions on installation please refer to the installation manual

*** Known Issues ***
1. If the USAAutomationServer-Python is closed it also tries to close and start 
the EM-ISight USA Automation Socket Server. Some times if there are internal issues the
USAAutomationServer-Python can't start the EM-ISight Automation Socket Server. If you want 
to restart the Application make sure to stop and start EM-ISight Automation Socket server.

Workaround : While closing the USAAutomationServer-Python please close EM-ISight also. 
