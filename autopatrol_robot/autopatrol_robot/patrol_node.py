import rclpy  # 导入ROS 2的Python客户端库，用于节点创建与管理
from geometry_msgs.msg import PoseStamped, Pose  # 导入位姿相关消息类型，用于表示带时间戳的位姿和基础位姿
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult  # 导入导航相关类，简化导航任务执行和结果判断
from tf2_ros import TransformListener, Buffer  # 导入TF2相关类，用于监听和存储坐标变换
from tf_transformations import euler_from_quaternion, quaternion_from_euler  # 导入坐标变换工具，实现四元数与欧拉角的转换
from rclpy.duration import Duration  # 导入时间间隔类，用于处理时间相关操作
# 添加服务接口
from autopatrol_interfaces.srv import SpeachText  # 导入自定义的语音合成服务接口
from sensor_msgs.msg import Image  # 导入图像消息类型，用于接收图像数据
from cv_bridge import CvBridge  # 导入CVBridge，用于ROS图像消息与OpenCV图像的转换
import cv2  # 导入OpenCV库，用于图像处理和保存


class PatrolNode(BasicNavigator):  # 定义巡逻节点类，继承自BasicNavigator以复用导航功能
    def __init__(self, node_name='patrol_node'):  # 类的初始化方法，指定节点名称
        super().__init__(node_name)  # 调用父类构造函数，初始化节点
        # 导航相关定义
        self.declare_parameter('initial_point', [0.0, 0.0, 0.0])  # 声明初始位姿参数（x, y, yaw），默认值为[0,0,0]
        self.declare_parameter('target_points', [0.0, 0.0, 0.0, 1.0, 1.0, 1.57])  # 声明目标点参数（每3个元素一组：x,y,yaw）
        self.initial_point_ = self.get_parameter('initial_point').value  # 获取初始位姿参数值
        self.target_points_ = self.get_parameter('target_points').value  # 获取目标点参数值
        # 实时位置获取 TF 相关定义
        self.buffer_ = Buffer()  # 创建TF缓冲区，用于存储坐标变换数据
        self.listener_ = TransformListener(self.buffer_, self)  # 创建TF监听器，关联缓冲区和当前节点
        self.speach_client_ = self.create_client(SpeachText, 'speech_text')  # 创建语音合成服务客户端，服务名为'speech_text'

        # 订阅与保存图像相关定义
        self.declare_parameter('image_save_path', '')  # 声明图像保存路径参数，默认为空
        self.image_save_path = self.get_parameter('image_save_path').value  # 获取图像保存路径参数值
        self.bridge = CvBridge()  # 创建CVBridge实例，用于图像格式转换
        self.latest_image = None  # 初始化最新图像变量，用于暂存接收到的图像
        self.subscription_image = self.create_subscription(  # 创建图像订阅器
            Image, '/camera_sensor/image_raw', self.image_callback, 10)  # 订阅'/camera_sensor/image_raw'话题，回调函数为image_callback，队列长度10

    def image_callback(self, msg):  # 图像消息回调函数
        """
        将最新的消息放到 latest_image 中
        """
        self.latest_image = msg  # 将接收到的图像消息保存到latest_image变量

    def record_image(self):  # 记录图像的方法
        """
        记录图像
        """
        if self.latest_image is not None:  # 若存在最新图像
          pose = self.get_current_pose()  # 获取当前机器人位姿
          cv_image = self.bridge.imgmsg_to_cv2(self.latest_image)  # 将ROS图像消息转换为OpenCV格式
          # 以当前位姿的x、y坐标为文件名保存图像（保留两位小数）
          cv2.imwrite(f'{self.image_save_path}image_{pose.translation.x:3.2f}_{pose.translation.y:3.2f}.png', cv_image)


    def speach_text(self, text):  # 调用语音合成服务的方法
        """
        调用服务播放语音
        """
        while not self.speach_client_.wait_for_service(timeout_sec=1.0):  # 等待语音服务上线，超时1秒重试
            self.get_logger().info('语合成服务未上线，等待中。。。')  # 输出等待日志

        request = SpeachText.Request()  # 创建服务请求对象
        request.text = text  # 设置请求文本内容
        future = self.speach_client_.call_async(request)  # 异步调用服务
        rclpy.spin_until_future_complete(self, future)  # 等待服务调用结果
        if future.result() is not None:  # 若服务调用成功
            result = future.result().result  # 获取服务返回结果
            if result:  # 若结果为成功
                self.get_logger().info(f'语音合成成功：{text}')  # 输出成功日志
            else:  # 若结果为失败
                self.get_logger().warn(f'语音合成失败：{text}')  # 输出警告日志
        else:  # 若服务调用失败
            self.get_logger().warn('语音合成服务请求失败')  # 输出警告日志

    def get_pose_by_xyyaw(self, x, y, yaw):  # 将x、y、偏航角转换为PoseStamped消息的方法
        """
        通过 x,y,yaw 合成 PoseStamped
        """
        pose = PoseStamped()  # 创建PoseStamped实例
        pose.header.frame_id = 'map'  # 设置坐标系为地图坐标系（map）
        pose.pose.position.x = x  # 设置x坐标
        pose.pose.position.y = y  # 设置y坐标
        rotation_quat = quaternion_from_euler(0, 0, yaw)  # 将偏航角（yaw）转换为四元数（滚转、俯仰均为0）
        pose.pose.orientation.x = rotation_quat[0]  # 设置四元数x分量
        pose.pose.orientation.y = rotation_quat[1]  # 设置四元数y分量
        pose.pose.orientation.z = rotation_quat[2]  # 设置四元数z分量
        pose.pose.orientation.w = rotation_quat[3]  # 设置四元数w分量
        return pose  # 返回合成的位姿消息

    def init_robot_pose(self):  # 初始化机器人位姿的方法
        """
        初始化机器人位姿
        """
        # 从参数获取初始化点
        self.initial_point_ = self.get_parameter('initial_point').value  # 重新获取初始位姿参数（确保最新）
        # 合成位姿并进行初始化
        self.setInitialPose(self.get_pose_by_xyyaw(  # 调用父类方法设置初始位姿
            self.initial_point_[0], self.initial_point_[1], self.initial_point_[2]))  # 使用初始点的x、y、yaw合成位姿
        # 等待直到导航激活
        self.waitUntilNav2Active()  # 等待Nav2导航系统完全启动并就绪

    def get_target_points(self):  # 获取目标点集合的方法
        """
        通过参数值获取目标点集合        
        """
        points = []  # 初始化目标点列表
        self.target_points_ = self.get_parameter('target_points').value  # 重新获取目标点参数（确保最新）
        for index in range(int(len(self.target_points_)/3)):  # 每3个元素为一个目标点（x,y,yaw），循环处理
            x = self.target_points_[index*3]  # 获取x坐标
            y = self.target_points_[index*3+1]  # 获取y坐标
            yaw = self.target_points_[index*3+2]  # 获取偏航角
            points.append([x, y, yaw])  # 将目标点添加到列表
            self.get_logger().info(f'获取到目标点: {index}->({x},{y},{yaw})')  # 输出目标点信息日志
        return points  # 返回目标点列表

    def nav_to_pose(self, target_pose):  # 导航到指定位姿的方法
        """
        导航到指定位姿
        """
        self.waitUntilNav2Active()  # 确保导航系统已激活
        result = self.goToPose(target_pose)  # 调用父类方法，发送目标位姿并启动导航
        while not self.isTaskComplete():  # 循环等待导航任务完成
            feedback = self.getFeedback()  # 获取导航反馈信息
            if feedback:  # 若有反馈信息
                # 输出预计剩余到达时间（纳秒转换为秒）
                self.get_logger().info(f'预计: {Duration.from_msg(feedback.estimated_time_remaining).nanoseconds / 1e9} s 后到达')
        # 最终结果判断
        result = self.getResult()  # 获取导航任务最终结果
        if result == TaskResult.SUCCEEDED:  # 若成功
            self.get_logger().info('导航结果：成功')  # 输出成功日志
        elif result == TaskResult.CANCELED:  # 若被取消
            self.get_logger().warn('导航结果：被取消')  # 输出警告日志
        elif result == TaskResult.FAILED:  # 若失败
            self.get_logger().error('导航结果：失败')  # 输出错误日志
        else:  # 其他情况
            self.get_logger().error('导航结果：返回状态无效')  # 输出无效状态日志

    def get_current_pose(self):  # 通过TF获取当前位姿的方法
        """
        通过TF获取当前位姿
        """
        while rclpy.ok():  # 当ROS 2环境正常运行时
            try:  # 尝试获取坐标变换
                tf = self.buffer_.lookup_transform(  # 从TF缓冲区查询变换
                    'map', 'base_footprint', rclpy.time.Time(seconds=0), rclpy.time.Duration(seconds=1))  # 参数：目标帧map、源帧base_footprint、最新时间戳、超时1秒
                transform = tf.transform  # 提取变换中的平移和旋转信息
                rotation_euler = euler_from_quaternion([  # 将四元数转换为欧拉角（滚转、俯仰、偏航）
                    transform.rotation.x,
                    transform.rotation.y,
                    transform.rotation.z,
                    transform.rotation.w
                ])
                # 输出当前位姿信息（平移、四元数旋转、欧拉角旋转）
                self.get_logger().info(
                    f'平移:{transform.translation},旋转四元数:{transform.rotation}:旋转欧拉角:{rotation_euler}')
                return transform  # 返回当前位姿变换信息
            except Exception as e:  # 若获取失败
                self.get_logger().warn(f'不能够获取坐标变换，原因: {str(e)}')  # 输出警告日志


def main():  # 主函数
    rclpy.init()  # 初始化ROS 2环境
    patrol = PatrolNode()  # 创建PatrolNode节点实例
    patrol.speach_text(text='正在初始化位置')  # 调用语音合成，提示正在初始化位置
    patrol.init_robot_pose()  # 执行机器人位姿初始化
    patrol.speach_text(text='位置初始化完成')  # 语音提示初始化完成

    while rclpy.ok():  # 当ROS 2环境正常运行时，循环执行巡逻任务
        for point in patrol.get_target_points():  # 遍历所有目标点
            x, y, yaw = point[0], point[1], point[2]  # 解析目标点的x、y、偏航角
            # 导航到目标点
            target_pose = patrol.get_pose_by_xyyaw(x, y, yaw)  # 合成目标点位姿消息
            patrol.speach_text(text=f'准备前往目标点{x},{y}')  # 语音提示准备前往目标点
            patrol.nav_to_pose(target_pose)  # 执行导航到目标点
            patrol.speach_text(text=f"已到达目标点{x},{y},准备记录图像")  # 语音提示到达并准备记录图像
            patrol.record_image()  # 记录当前位置的图像
            patrol.speach_text(text=f"图像记录完成")  # 语音提示图像记录完成
    rclpy.shutdown()  # 关闭ROS 2环境


if __name__ == '__main__':  # 判断是否直接运行该脚本
    main()  # 调用主函数执行巡逻逻辑