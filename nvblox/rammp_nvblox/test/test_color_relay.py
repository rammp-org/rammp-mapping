"""bgr8_to_rgb8, without ROS."""

import sys
import types

import numpy as np

# The module imports rclpy and sensor_msgs at the top; stand-ins let the conversion be tested anywhere.
for name in (
    "rclpy",
    "rclpy.executors",
    "rclpy.node",
    "rclpy.qos",
    "sensor_msgs",
    "sensor_msgs.msg",
):
    sys.modules.setdefault(name, types.ModuleType(name))
sys.modules["rclpy.executors"].ExternalShutdownException = Exception
sys.modules["rclpy.node"].Node = object
sys.modules["rclpy.qos"].qos_profile_sensor_data = None
sys.modules["sensor_msgs.msg"].Image = object

from rammp_nvblox.color_relay import bgr8_to_rgb8  # noqa: E402


def test_channels_swap():
    bgr = np.array([[[1, 2, 3], [4, 5, 6]], [[7, 8, 9], [10, 11, 12]]], np.uint8)  # 2x2
    rgb = np.frombuffer(bgr8_to_rgb8(bgr.tobytes(), 2, 2, 6), np.uint8).reshape(2, 2, 3)
    assert rgb.tolist() == [[[3, 2, 1], [6, 5, 4]], [[9, 8, 7], [12, 11, 10]]]


def test_row_padding_is_dropped():
    # Rows of 2 pixels padded to 8 bytes: the padding must not leak into the output.
    rows = np.zeros((2, 8), np.uint8)
    rows[:, :6] = [[1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12]]
    rows[:, 6:] = 99
    out = bgr8_to_rgb8(rows.tobytes(), 2, 2, 8)
    assert len(out) == 12 and 99 not in out
    assert list(out[:3]) == [3, 2, 1]
