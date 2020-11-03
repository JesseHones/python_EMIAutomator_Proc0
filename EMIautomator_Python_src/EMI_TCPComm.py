# coding=utf-8
import threading
import socket
import queue
import sys
from PyQt5 import QtCore

class Reply:
    """ TCP """
    (SUCCESS, ERROR) = range(2)

    def __init__(self, type, data=None):
        self.type = type
        self.data = data


class Command(object):
    """ Command """
    CONNECT, WRITE, READ, CLOSE = range(4)

    def __init__(self, type, data=None):
        self.type = type
        self.data = data


class SocketClientThread(threading.Thread):
    """
    Implements the threading using command queue
    """

    def __init__(self, cmd_q=None, reply_q=None, sock=None):
        """
        Initalize the Socket Client Thread
            :param cmd_q=None: Command Queue
            :param reply_q=None: Command Queue
            :param sock=None: Command Queue
        """
        super(SocketClientThread, self).__init__()
        self.cmd_queue = cmd_q or queue.Queue()
        self.reply_queue = reply_q or queue.Queue()
        self.alive = threading.Event()
        self.alive.set()

        if sock is None:
            self.sock = socket.socket(
                socket.AF_INET, socket.SOCK_STREAM)
        else:
            self.sock = sock

        self.timeout = 1000
        self.handlers = {
            Command.CONNECT: self._handle_connect,
            Command.CLOSE: self._handle_close,
            Command.WRITE: self._handle_write,
            Command.READ: self._handle_read,
        }

    def run(self):
        """
        TCP Client Thread, Continously send and receives the data
        """
        while self.alive.isSet():
            try:
                if not self.cmd_queue.empty():
                    # Queue.get with timeout to allow checking self.alive
                    cmd = self.cmd_queue.get(True, 1)
                    self.handlers[cmd.type](cmd)
            except queue.Empty as e:
                continue

    def _handle_connect(self, cmd):
        """
        Connect to the Socket
        """
        try:
            self.sock.connect((cmd.data[0], cmd.data[1]))
            self.reply_queue.put(self.successevent())
        except IOError as e:
            self.reply_queue.put(self.errorevent(str(e)))

    def _handle_write(self, cmd):
        """
        Write the Command into TCP Socket
        """
        try:
            msg = str(cmd.data)
            self.sock.sendall(msg.encode())
            sys.stdout.flush()
            self.reply_queue.put(self.successevent())
        except IOError as e:
            self.reply_queue.put(self.errorevent(str(e)))

    def _handle_read(self, cmd):
        """
        Read from the TCP Socket
        """
        try:
            incomingmsg = self.sock.recv(2048).decode('utf-8')
            if (incomingmsg.strip() != '') & (len(incomingmsg) >= 1):
                self.reply_queue.put(self.successevent(incomingmsg))
                return
            self.reply_queue.put(self.errorevent('Socket closed prematurely'))
        except IOError as e:
            self.reply_queue.put(self.errorevent(str(e)))

    def join(self, timeout=None):
        """
        Clear the Thread
        """
        try:
            self.alive.clear()
            threading.Thread.join(self, timeout)
        except Exception as e:
            print(str(e))

    def _handle_close(self, cmd):
        """
        Close the Socket
        """
        try:
            self.sock.close()
        except Exception as e:
            print(str(e))

    def successevent(self, msg = None):
        """
        Log the Success into reply queue
        """
        try:
            return Reply(Reply.SUCCESS, msg)
        except Exception as e:
            print(str(e))

    def errorevent(self, exe):
        """
        Log the Error in the reply queue
        """
        try:
            return Reply(Reply.ERROR, exe)
        except Exception as e:
            print(str(e))


class TCPSocketComm(QtCore.QObject):
    """ Handles read, write and query on the client """

    updateStatusSignal = QtCore.pyqtSignal(str)

    def __init__(self, eventlog=None):
        QtCore.QObject.__init__(self, parent=None)
        self.log = eventlog
        self.clientthread = SocketClientThread()
        self.clientthread.start()
        self.clientthread.demon = True

    def write(self, cmd):
        """
        Write the command to the client
        """
        success = 0
        try:
            cmd += '\n'
            self.clientthread.cmd_queue.put(Command(Command.WRITE, cmd))
            reply = self.clientthread.reply_queue.get(block=True)
            if reply.type == Reply.SUCCESS:
                success = Reply.SUCCESS
        except Exception as e:
            self.log.updatestatus('TCPSocketHandler.write: Exception ' + str(e))

        return success

    def read(self, timeout=None):
        """
        Read the response from the client
        """
        response = ''
        try:
            self.clientthread.cmd_queue.put(Command(Command.READ))
            msg = self.clientthread.reply_queue.get(block=True, timeout=timeout)
            if msg.type == Reply.SUCCESS:
                response = msg.data
        except Exception as e:
            self.log.updatestatus('TCPSocketHandler.read: Exception ' + str(e))

        return response

    def query(self, cmd, timeout=None):
        """
        Query the Client
        """
        reply = ''
        try:
            success = self.write(cmd)
            if success == Reply.SUCCESS:
                msg = self.read(timeout)
                if msg != '':
                    reply = msg
        except Exception as e:
            self.log.updatestatus('TCPSocketHandler.query: Exception ' + str(e))

        return reply

    def connect(self, host_address, port_no):
        """
        Connect the Client
        """
        success = 0
        try:
            self.clientthread.cmd_queue.put(Command(Command.CONNECT, (host_address, port_no)))
            reply = self.clientthread.reply_queue.get(block=True)
            if reply.type == Reply.SUCCESS:
                success = Reply.SUCCESS
                self.log.updatestatus(
                    'TCPSocket.Connected: Client Host Address ' + str(host_address))
            elif reply.type == Reply.ERROR:
                success = reply.data
                self.log.updatestatus('TCP Error ' + success)
        except Exception as e:
            self.log.updatestatus('TCPSocket.connect: Exception ' + str(e))
        return success

    def close(self, timeout=None):
        """
        Close the TCP Thread
            :param timeout=None: Timeout Value
        """
        try:
            self.clientthread.cmd_queue.put(Command(Command.CLOSE))
            self.clientthread.join(timeout)
        except Exception as e:
            self.log.updatestatus('TCPSocket.Close: Exception ' + str(e))
