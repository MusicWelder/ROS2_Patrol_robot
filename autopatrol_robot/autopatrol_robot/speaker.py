import rclpy  # 导入ROS 2的Python客户端库，用于节点创建与通信
from rclpy.node import Node  # 导入Node类，作为自定义节点的基类
from autopatrol_interfaces.srv import SpeachText  # 导入自定义的语音合成服务接口
import espeakng  # 导入espeakng库，用于实现文本转语音功能


class Speaker(Node):  # 定义继承自Node的Speaker类，实现语音合成服务节点
    def __init__(self, node_name):  # 类的初始化方法，接收节点名称参数
        super().__init__(node_name)  # 调用父类构造函数，初始化节点
        self.speech_service = self.create_service(  # 创建服务端，提供语音合成服务
            SpeachText, 'speech_text', self.speak_text_callback)  # 服务类型为SpeachText，服务名为'speech_text'，回调函数为speak_text_callback
        self.speaker = espeakng.Speaker()  # 初始化espeakng的Speaker实例，用于文本转语音
        self.speaker.voice = 'zh'  # 设置语音为中文（'zh'）

    def speak_text_callback(self, request, response):  # 服务回调函数，处理语音合成请求
        self.get_logger().info('正在朗读 %s' % request.text)  # 输出日志，提示正在朗读的文本
        self.speaker.say(request.text)  # 调用espeakng的say方法，朗读请求中的文本
        self.speaker.wait()  # 等待语音朗读完成
        response.result = True  # 设置服务响应的结果为成功（True）
        return response  # 返回服务响应


def main(args=None):  # 主函数，程序执行入口
    rclpy.init(args=args)  # 初始化rclpy环境
    node = Speaker('speaker')  # 创建Speaker节点实例，节点名称为'speaker'
    rclpy.spin(node)  # 自旋节点，保持节点运行并处理服务请求
    rclpy.shutdown()  # 关闭rclpy环境