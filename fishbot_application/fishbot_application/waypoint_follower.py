from geometry_msgs.msg import PoseStamped  # 导入用于表示带时间戳位姿的PoseStamped消息类型
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult  # 导入导航2简单指挥官的导航类和任务结果枚举
import rclpy  # 导入ROS 2 Python客户端库，用于节点初始化、自旋等操作
from rclpy.duration import Duration  # 导入Duration类，用于处理时间间隔


def main():  # 定义主函数，作为程序执行入口
    rclpy.init()  # 初始化rclpy环境，是ROS 2节点运行的必要前提
    navigator = BasicNavigator()  # 创建BasicNavigator实例，用于简化多目标路点导航任务的执行
    navigator.waitUntilNav2Active()  # 等待Nav2导航系统完全启动并就绪
    # 创建点集
    goal_poses = []  # 初始化路点列表，用于存储多个目标位姿
    goal_pose1 = PoseStamped()  # 创建第一个路点的位姿实例
    goal_pose1.header.frame_id = 'map'  # 设置第一个路点的坐标系为“map”（地图坐标系）
    goal_pose1.header.stamp = navigator.get_clock().now().to_msg()  # 设置第一个路点的时间戳为当前导航实例的时钟时间
    goal_pose1.pose.position.x = 0.0  # 设置第一个路点的x坐标为0.0米
    goal_pose1.pose.position.y = 0.0  # 设置第一个路点的y坐标为0.0米
    goal_pose1.pose.orientation.w = 1.0  # 设置第一个路点的四元数w分量为1.0（表示无旋转）
    goal_poses.append(goal_pose1)  # 将第一个路点添加到路点列表中
    goal_pose2 = PoseStamped()  # 创建第二个路点的位姿实例
    goal_pose2.header.frame_id = 'map'  # 设置第二个路点的坐标系为“map”
    goal_pose2.header.stamp = navigator.get_clock().now().to_msg()  # 设置第二个路点的时间戳为当前导航实例的时钟时间
    goal_pose2.pose.position.x = 2.0  # 设置第二个路点的x坐标为2.0米
    goal_pose2.pose.position.y = 0.0  # 设置第二个路点的y坐标为0.0米
    goal_pose2.pose.orientation.w = 1.0  # 设置第二个路点的四元数w分量为1.0
    goal_poses.append(goal_pose2)  # 将第二个路点添加到路点列表中
    goal_pose3 = PoseStamped()  # 创建第三个路点的位姿实例
    goal_pose3.header.frame_id = 'map'  # 设置第三个路点的坐标系为“map”
    goal_pose3.header.stamp = navigator.get_clock().now().to_msg()  # 设置第三个路点的时间戳为当前导航实例的时钟时间
    goal_pose3.pose.position.x = 2.0  # 设置第三个路点的x坐标为2.0米
    goal_pose3.pose.position.y = 2.0  # 设置第三个路点的y坐标为2.0米
    goal_pose3.pose.orientation.w = 1.0  # 设置第三个路点的四元数w分量为1.0
    goal_poses.append(goal_pose3)  # 将第三个路点添加到路点列表中
    # 调用路点导航服务
    navigator.followWaypoints(goal_poses)  # 调用路点导航接口，启动多目标顺序导航任务
    # 判断结束及获取反馈
    while not navigator.isTaskComplete():  # 循环判断导航任务是否完成
        feedback = navigator.getFeedback()  # 获取导航任务的反馈信息（如当前执行的路点编号）
        navigator.get_logger().info(  # 使用导航实例的日志器输出信息
            f'当前目标编号：{feedback.current_waypoint}')  # 格式化输出当前正在执行的路点索引
    # 最终结果判断
    result = navigator.getResult()  # 获取导航任务的最终结果
    if result == TaskResult.SUCCEEDED:  # 判断结果是否为成功
        navigator.get_logger().info('导航结果：成功')  # 输出成功日志
    elif result == TaskResult.CANCELED:  # 判断结果是否为取消
        navigator.get_logger().warn('导航结果：被取消')  # 输出警告日志
    elif result == TaskResult.FAILED:  # 判断结果是否为失败
        navigator.get_logger().error('导航结果：失败')  # 输出错误日志
    else:  # 处理其他未定义的结果情况
        navigator.get_logger().error('导航结果：返回状态无效')  # 输出无效状态的错误日志


if __name__ == '__main__':  # 判断是否直接运行该脚本
    main()  # 调用主函数执行多目标路点导航逻辑