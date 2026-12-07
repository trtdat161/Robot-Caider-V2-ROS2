import json

import rclpy # lấy toàn bộ module thì ko cần from
import serial # lấy toàn bộ module thì ko cần from

from rclpy.node import Node # Chỉ lấy một thành phần cụ thể từ module nen co from
from std_msgs.msg import String # Chỉ lấy một thành phần cụ thể từ module nen co from

class CaiderHardwareBridge(Node):
    def __init__(self):
        super().__init__('caider_hardware_bright') # khởi tạo ROS 2 Node tên caider_hardware_bright

        # ROS2 parameter
        self.declare_parameter('serial_port', ''); # Tên Parameter: serial_port, Giá trị mặc định: chuỗi rỗng.
        self.declare_parameter('baud_rate', 115200); # 

        # truyen tham so
        serial_port = self.get_parameter(
            'serial_port',
        ).value

        baud_rate = self.get_parameter(
            'baud_rate'
        ).value
        # .value lấy giá trị thực tế của Parameter đó

        # Khởi tạo kết nối UART, Đây là phần Python kết hợp với giao tiếp phần cứng:
        self.serial_connection = None


def main(args=None):


if __name__ == '__main__':
    main()
