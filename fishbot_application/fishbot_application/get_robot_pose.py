import rclpy  # 导入ROS 2的Python客户端库rclpy，用于ROS 2节点的创建与通信
from rclpy.node import Node  # 从rclpy.node模块导入Node类，作为自定义节点的基类
from tf2_ros import TransformListener, Buffer  # 导入TF2的变换监听器和缓冲区，用于处理坐标变换
from tf_transformations import euler_from_quaternion  # 导入四元数转欧拉角的工具函数


class TFListener(Node):  # 定义继承自Node的TFListener类，用于监听坐标变换

    def __init__(self):  # 类的初始化方法
        super().__init__('tf2_listener')  # 调用父类Node的构造函数，设置节点名称为'tf2_listener'
        self.buffer = Buffer()  # 创建TF缓冲区对象，用于存储坐标变换数据
        self.listener = TransformListener(self.buffer, self)  # 创建TF变换监听器，关联缓冲区和当前节点
        self.timer = self.create_timer(1, self.get_transform)  # 创建定时器，每1秒触发一次get_transform方法

    def get_transform(self):  # 定义获取坐标变换的方法
        try:  # 尝试执行坐标变换查询操作，捕获可能的异常
            tf = self.buffer.lookup_transform(  # 从缓冲区查询坐标变换
                'map', 'base_footprint', rclpy.time.Time(seconds=0), rclpy.time.Duration(seconds=1))  # 参数：目标帧map、源帧base_footprint、时间戳（0表示最新）、超时时间1秒
            transform = tf.transform  # 提取变换中的具体平移和旋转信息
            rotation_euler = euler_from_quaternion([  # 将四元数旋转转换为欧拉角（滚转、俯仰、偏航）
                transform.rotation.x,
                transform.rotation.y,
                transform.rotation.z,
                transform.rotation.w
            ])
            self.get_logger().info(  # 输出信息日志，打印平移、四元数旋转和欧拉角旋转
                f'平移:{transform.translation},旋转四元数:{transform.rotation}:旋转欧拉角:{rotation_euler}')
        except Exception as e:  # 捕获所有异常
            self.get_logger().warn(f'不能够获取坐标变换，原因: {str(e)}')  # 输出警告日志，提示异常原因


def main():  # 定义主函数
    rclpy.init()  # 初始化rclpy环境
    node = TFListener()  # 创建TFListener节点实例
    rclpy.spin(node)  # 自旋节点，保持节点运行并处理回调函数
    rclpy.shutdown()  # 关闭rclpy环境


if __name__ == '__main__':  # 判断是否直接运行该脚本
    main()  # 调用主函数执行节点逻辑