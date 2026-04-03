#!/usr/bin/env python3
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    realsense_node = Node(
        package='realsense2_camera',
        executable='realsense2_camera_node',
        name='realsense2_camera',
        namespace='camera',
        parameters=[{
            'serial_no': '308222300572',
            'enable_color': True,
            'enable_depth': True,
            'enable_accel': False,
            'enable_gyro': False,
            'rgb_camera.color_profile': '848x480x30',
            'depth_module.depth_profile': '848x480x30',
            'align_depth.enable': True,
            'pointcloud.enable': False,
        }],
        output='screen',
    )

    rtabmap_odom_node = Node(
        package='rtabmap_odom',
        executable='rgbd_odometry',
        name='rtabmap_odom',
        output='screen',
        parameters=[{
            'wait_imu_to_init': False,
            'subscribe_depth': True,
            'subscribe_rgb': True,
            'frame_id': 'camera_color_optical_frame',
            'odom_frame_id': 'odom',
            'publish_tf': True,
            'approx_sync': True,
            'Vis/MinInliers': '7',
            'RGBD/LinearUpdate': '0.0',
            'RGBD/AngularUpdate': '0.0',
        }],
        remappings=[
            ('rgb/image',       '/camera/realsense2_camera/color/image_raw'),
            ('rgb/camera_info', '/camera/realsense2_camera/color/camera_info'),
            ('depth/image',     '/camera/realsense2_camera/aligned_depth_to_color/image_raw'),
        ],
    )

    rtabmap_node = Node(
        package='rtabmap_slam',
        executable='rtabmap',
        name='rtabmap',
        output='screen',
        parameters=[{
            'wait_imu_to_init': False,
            'subscribe_depth': True,
            'subscribe_rgb': True,
            'frame_id': 'camera_color_optical_frame',
            'odom_frame_id': 'odom',
            'map_frame_id': 'map',
            'publish_tf': True,
            'approx_sync': True,
            'map_always_update': True,
            'Vis/MinInliers': '7',
            'RGBD/LinearUpdate': '0.0',
            'RGBD/AngularUpdate': '0.0',
            'Rtabmap/TimeThr': '0',
            'Rtabmap/DetectionRate': '1',
            'Rtabmap/LoopThr': '0.05',
            # Optical frame: Y=down, Z=forward
            # Disable height filtering entirely — project ALL depth points
            # NormalsSegmentation=false + wide height range = everything shows up
            'Grid/CellSize': '0.05',
            'Grid/RangeMax': '5.0',
            'Grid/RangeMin': '0.1',
            'Grid/NormalsSegmentation': 'false',
            'Grid/3D': 'false',
            'Grid/Sensor': '1',
            'Grid/GroundIsObstacle': 'false',
            'map_empty_ray_tracing': True,
            # Accept ALL height values — no filtering
            'Grid/MaxObstacleHeight': '100.0',
            'Grid/MinGroundHeight': '-100.0',
            'Grid/MaxGroundHeight': '100.0',
            'Mem/IncrementalMemory': 'true',
            'Mem/InitWMWithAllNodes': 'false',
        }],
        remappings=[
            ('rgb/image',       '/camera/realsense2_camera/color/image_raw'),
            ('rgb/camera_info', '/camera/realsense2_camera/color/camera_info'),
            ('depth/image',     '/camera/realsense2_camera/aligned_depth_to_color/image_raw'),
            ('odom',            '/odom'),
        ],
    )

    rosbridge_node = Node(
        package='rosbridge_server',
        executable='rosbridge_websocket',
        name='rosbridge_websocket',
        parameters=[{
            'port': 9090,
            'address': '0.0.0.0',
            'ssl': False,
            'authenticate': False,
            'fragment_timeout': 600,
            'delay_between_messages': 0,
            'max_message_size': 10000000,
            'unregister_timeout': 10.0,
        }],
        output='screen',
    )

    rosapi_node = Node(
        package='rosapi',
        executable='rosapi_node',
        name='rosapi',
        output='screen',
    )

    return LaunchDescription([
        realsense_node,
        rtabmap_odom_node,
        rtabmap_node,
        rosbridge_node,
        rosapi_node,
    ])
