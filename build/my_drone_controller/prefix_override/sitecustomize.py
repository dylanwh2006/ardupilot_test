import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/dylanwh2006/ardu_ws/src/install/my_drone_controller'
