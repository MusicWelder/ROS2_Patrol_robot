# 导入操作系统相关模块（用于文件路径处理）
import os
# 导入launch模块（用于构建启动描述）
import launch
# 导入launch_ros模块（用于启动ROS 2节点）
import launch_ros
# 从ament_index_python.packages导入get_package_share_directory（用于获取功能包安装路径）
from ament_index_python.packages import get_package_share_directory
# 导入PythonLaunchDescriptionSource（用于加载其他Python格式的启动文件）
from launch.launch_description_sources import PythonLaunchDescriptionSource


# 定义生成启动描述的函数（ROS 2启动文件的核心入口）
def generate_launch_description():
    # 获取fishbot_navigation2功能包的安装路径（存储自定义导航配置）
    fishbot_navigation2_dir = get_package_share_directory(
        'fishbot_navigation2')
    # 获取nav2_bringup功能包的安装路径（导航2的官方启动文件所在包）
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    # 拼接RViz配置文件的完整路径（使用nav2_bringup中的默认视图配置）
    rviz_config_dir = os.path.join(
        nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz')
    
    # 创建"使用仿真时间"的启动配置（默认值为true，适配Gazebo仿真）
    use_sim_time = launch.substitutions.LaunchConfiguration(
        'use_sim_time', default='true')
    # 创建地图文件路径的启动配置（默认使用fishbot_navigation2功能包下的maps/room.yaml）
    map_yaml_path = launch.substitutions.LaunchConfiguration(
        'map', default=os.path.join(fishbot_navigation2_dir, 'maps', 'room.yaml'))
    # 创建导航参数文件路径的启动配置（默认使用fishbot_navigation2功能包下的config/nav2_params.yaml）
    nav2_param_path = launch.substitutions.LaunchConfiguration(
        'params_file', default=os.path.join(fishbot_navigation2_dir, 'config', 'nav2_params.yaml'))

    # 返回启动描述对象（包含所有待启动的节点和配置）
    return launch.LaunchDescription([
        # 声明"use_sim_time"启动参数（允许启动时通过命令行修改，默认值为上述配置）
        launch.actions.DeclareLaunchArgument('use_sim_time', default_value=use_sim_time,
                                             description='Use simulation (Gazebo) clock if true'),
        # 声明"map"启动参数（允许启动时指定自定义地图路径，默认值为上述配置）
        launch.actions.DeclareLaunchArgument('map', default_value=map_yaml_path,
                                             description='Full path to map file to load'),
        # 声明"params_file"启动参数（允许启动时指定自定义导航参数文件，默认值为上述配置）
        launch.actions.DeclareLaunchArgument('params_file', default_value=nav2_param_path,
                                             description='Full path to param file to load'),

        # 包含nav2_bringup功能包中的bringup_launch.py启动文件（加载导航2核心节点）
        launch.actions.IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [nav2_bringup_dir, '/launch', '/bringup_launch.py']),  # 拼接bringup_launch.py的路径
            # 向被包含的启动文件传递参数（覆盖其默认参数）
            launch_arguments={
                'map': map_yaml_path,          # 指定地图路径
                'use_sim_time': use_sim_time,  # 指定是否使用仿真时间
                'params_file': nav2_param_path}.items(),  # 指定导航参数文件
        ),
        # 启动RViz2节点（用于可视化导航过程）
        launch_ros.actions.Node(
            package='rviz2',                 # 节点所属功能包
            executable='rviz2',              # 节点可执行文件名
            name='rviz2',                    # 节点名称
            arguments=['-d', rviz_config_dir],  # 指定RViz配置文件（使用导航2默认视图）
            parameters=[{'use_sim_time': use_sim_time}],  # 配置RViz使用仿真时间
            output='screen'),                # 节点输出打印到终端
    ])