from geometry_msgs.msg import PoseStamped  # 导入用于表示带时间戳位姿的PoseStamped消息类型
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult  # 导入导航2简单指挥官的导航类和任务结果枚举
import rclpy  # 导入ROS 2 Python客户端库，用于节点初始化、自旋等操作
from rclpy.duration import Duration  # 导入Duration类，用于处理时间间隔


def main():  # 定义主函数，作为程序执行入口
    rclpy.init()  # 初始化rclpy环境，是ROS 2节点运行的必要前提
    navigator = BasicNavigator()  # 创建BasicNavigator实例，用于简化导航任务的执行
    # 等待导航启动完成
    navigator.waitUntilNav2Active()  # 等待Nav2导航系统完全启动并就绪
    # 设置目标点坐标
    goal_pose = PoseStamped()  # 创建PoseStamped实例，存储目标位姿信息
    goal_pose.header.frame_id = 'map'  # 设置目标位姿的坐标系为“map”（地图坐标系）
    goal_pose.header.stamp = navigator.get_clock().now().to_msg()  # 设置目标位姿的时间戳为当前导航实例的时钟时间
    goal_pose.pose.position.x = 1.0  # 设置目标位姿的x坐标为1.0米
    goal_pose.pose.position.y = 1.0  # 设置目标位姿的y坐标为1.0米
    goal_pose.pose.orientation.w = 1.0  # 设置目标位姿的四元数w分量为1.0（表示无旋转）
    # 发送目标接收反馈结果
    navigator.goToPose(goal_pose)  # 发送目标位姿，启动导航任务
    while not navigator.isTaskComplete():  # 循环判断导航任务是否完成
        feedback = navigator.getFeedback()  # 获取导航任务的反馈信息（如剩余时间、当前状态等）
        navigator.get_logger().info(  # 使用导航实例的日志器输出信息
            f'预计: {Duration.from_msg(feedback.estimated_time_remaining).nanoseconds / 1e9} s 后到达')  # 格式化输出预计剩余到达时间（纳秒转秒）
        # 超时自动取消
        if Duration.from_msg(feedback.navigation_time) > Duration(seconds=600.0):  # 判断导航耗时是否超过600秒（10分钟）
            navigator.cancelTask()  # 若超时，取消当前导航任务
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
    main()  # 调用主函数执行导航逻辑