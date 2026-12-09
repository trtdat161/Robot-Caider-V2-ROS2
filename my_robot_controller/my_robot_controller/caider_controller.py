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
        self.serial_connection = None # None biểu thị chưa có giá trị hoặc không có object
        if serial_port:
            try:
                self.serial_connection = serial.Serial(
                    port=serial_port,
                    baudrate=baud_rate,
                    timeout=0
                ) 
                # in ra xem debug
                self.get_logger().info(f'Connected to ESP32: {serial_port}')

            except serial.SerialException as error:
                self.get_logger().info(f'UART connection failed {error}')

        else:
            self.get_logger().info('UART disabled. Running in ROS-only mode')


        # Subscriber: receive robot commands  lắng nghe dữ liệu được publish lên một Topic
        self.command_subscriber = self.create_subscription(
            String,
            '/caider/hardware/command',
            self.command_callback, # nếu có () thì lại là gọi hàm ngay lập tức. Hai cách hoàn toàn khác nhau!  
            10
        )
        # publish hardware status
        self.status_publisher = self.create_publisher(
            String,
            '/caider/hardware/status',
            10
        )

        # Timer: continuously check ESP32 responses
        self.serial_timer = self.create_timer(
            0.05,
            self.read_serial_data # cu 0.5s la goi lai ham
        )

        self.allowed_commands = {
            'WAVE',
            'HANDSHAKE',
            'STOP',
            'HOME'
        }


    def command_callback(self, msg): # Hàm xử lý khi nhận message
        command = msg.data.strip().upper() # loai bo khoan trang va bien thanh chu hoa

        if command not in self.allowed_commands:
            self.get_logger().info(f'Invalid command {command}')
            return
        
        payload = { 
            'command' : command
        }
        # dong goi du lieu json Tạo một Python Dictionary chứa lệnh cần gửi, 
        # Vì chúng ta muốn đóng gói lệnh theo một cấu trúc dữ liệu thống nhất để sau đó chuyển thành JSON.

        if self.serial_connection is None:
            self.get_logger().warning(f'UART unavailable. Command: {command}')
            return

        
        # validate xong moi qua xu ly
        try:
            data = json.dumps(payload + '\n') # Chuyển Dictionary thành chuỗi JSON

            self.serial_connection.write(data.encode('utf-8')) 
            # .encode Chuyển chuỗi Python thành bytes do UART truyền dữ liệu dưới dạng byte, vì vậy cần chuyển chuỗi thành bytes trước khi gửi
            # Thực hiện ghi dữ liệu xuống cổng Serial đang kết nối với ESP32.
            
            self.get_logger().info(f'send command: {command}')
            # ghi log vao ros2 Log này xác nhận chương trình đã thực hiện lệnh ghi dữ liệu, chưa chứng minh ESP32 đã thực thi

        except serial.SerialException as error:
            self.get_logger().error(f'UART write error: {error}')

    # Method tiếp theo: read_serial_data() Đây là phần giao tiếp theo chiều ngược lại: ESP32 → ROS 2
    def read_serial_data(self):
        if self.serial_connection is None:
            return

        try: 
            # in_waiting là thuộc tính của PySerial, 
            # cho biết hiện có bao nhiêu byte đang chờ được đọc trong bộ đệm nhận (receive buffer).
            # in_waiting = 0: Chưa có byte nào chờ đọc.
            # in_waiting = 10: Có 10 byte đang chờ đọc.
            # Nếu lớn hơn 0 thì tiếp tục đọc.
            if self.serial_connection.in_waiting > 0:
                response = self.serial_connection.readline() # Đọc dữ liệu từ ESP32 

                if response: 
                    response_text = response.decode( # Chuyển bytes thành String python, 
                        'utf-8',
                        errors='replace', # Nếu gặp byte không giải mã được thì thay bằng ký tự thay thế thay vì phát sinh lỗi giải mã.
                    ).strip()

                    if response_text:
                        status_msg = String()
                        status_msg.data = response_text # Message String của ROS 2 có trường dữ liệu tên là data
                        
                        # publish message lên ROS 2 Topic.
                        self.status_publisher.publish( 
                            status_msg
                        )
                        # goi lai thuoc tinh status_publisher vaf su dung .publish của Publisher object do ROS 2 cung cấp

                        self.get_logger().info(f'ESP32 response {response_text}')

        except serial.SerialException as error:
            self.get_logger().error(f'UART read error: {error}')


    # dọn dẹp tài nguyên khi ROS 2 Node kết thúc.
    def destroy_node(self):
        # Đóng kết nối UART
        if self.serial_connection is not None:
            self.serial_connection.close()

        super().destroy_node()



def main(args=None):

    rclpy.init(args=args)

    node = CaiderHardwareBridge()
    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally: # dọn dẹp tài nguyên khi ROS 2 Node kết thúc.
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
