

class EMIScanStatus(object):
    """ Scan variables """

    profileName = ''
    manualScanMode = False
    dataPreviewDelay = 0

    def __init__(self):
        self.waitRobot = True
        self.waitMeasure = True
        self.waitExternal = True
        self.stopScan = False
        self.killChildren = False
        self.emiPointsFromFile = False
        # Represents the state of the scan whether it is initalized or not
        self.scaninitalized = False

        # Reset Varaiables
        self.scanState = 0
        self.totalScanPointsLayer = 0
        self.total_layers = 0

        # Total Points
        self.layer_theta = 0
        self.layer_xpoints = 0
        self.layer_ypoints = 0
        self.layer_current = 0
        # Current Points
        self.curLayer = 0
        self.curTheta = 0
        self.curXpoint = 0
        self.curYpoint = 0

        self.scannedPoints = 0

    def reset(self):
        self.scanState = 0

        self.total_layers = 0
        self.layer_theta = 0
        self.layer_xpoints = 0
        self.layer_ypoints = 0
        self.layer_current = 0

        self.scannedPoints = 0

        self.waitRobot = True
        self.waitMeasure = True
        self.waitExternal = True

    def totalscanpoints(self):
        """ Calculate total number of points per layer"""
        return self.layer_xpoints * self.layer_ypoints * self.layer_theta

