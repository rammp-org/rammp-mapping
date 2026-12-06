"""color_relay: republishes the scene camera's colour image as rgb8, the only colour encoding nvblox reads.

RAMMP's cameras publish bgr8, which nvblox_node rejects ("Unsupported image encoding"), so without this the
mesh has no colour. A frame already in rgb8 (or anything else) goes through untouched, so the relay can stay
in place if a camera driver ever publishes rgb8 itself.

Parameters: ``color_in`` (/scene_camera/color/image_raw), ``color_out`` (/scene_camera/color/image_rgb).
"""

from __future__ import annotations

import array

import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image


def bgr8_to_rgb8(data: bytes, width: int, height: int, step: int) -> bytes:
    """A bgr8 image's bytes (rows ``step`` bytes apart, maybe padded) as tightly packed rgb8."""
    rows = np.frombuffer(data, np.uint8, height * step).reshape(height, step)
    pixels = rows[:, : width * 3].reshape(height, width, 3)
    return np.ascontiguousarray(pixels[:, :, ::-1]).tobytes()


class ColorRelay(Node):
    def __init__(self) -> None:
        super().__init__("color_relay")
        color_in = self.declare_parameter(
            "color_in", "/scene_camera/color/image_raw"
        ).value
        color_out = self.declare_parameter(
            "color_out", "/scene_camera/color/image_rgb"
        ).value
        self._pub = self.create_publisher(Image, color_out, 10)
        # Best effort in: it matches a camera or bag publishing either best effort or reliable (a reliable
        # subscriber would get nothing from a best-effort camera). Reliable out, for nvblox's subscriber.
        self.create_subscription(
            Image, color_in, self._on_image, qos_profile_sensor_data
        )
        self._converted = False
        self.get_logger().info(f"{color_in} -> {color_out} (bgr8 as rgb8)")

    def _on_image(self, msg: Image) -> None:
        if msg.encoding == "bgr8":
            # array.array, not bytes: rclpy copies it straight into the message instead of element by element.
            msg.data = array.array(
                "B", bgr8_to_rgb8(bytes(msg.data), msg.width, msg.height, msg.step)
            )
            msg.step = msg.width * 3
            msg.encoding = "rgb8"
            if not self._converted:
                self._converted = True
                self.get_logger().info(
                    f"converting bgr8 to rgb8 ({msg.width}x{msg.height})"
                )
        self._pub.publish(msg)


def main(args: list[str] | None = None) -> None:
    rclpy.init(args=args)
    node = ColorRelay()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
