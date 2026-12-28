import os
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    qos = os.getenv("QOS", "reliable")
    if qos not in ("reliable", "best_effort"):
        raise ValueError(qos)
    params = dict(
        qos_reliability=qos,
        loss_rate=float(os.getenv("SKIP", "0.1")),
        latency_ms=0.0,
        rate_hz=10.0,
        seed=int(os.getenv("SEED", "42")),
    )
    return LaunchDescription(
        [
            Node(
                package="marine_sensor_comm",
                executable="telemetry_subscriber",
                parameters=[{"qos_reliability": qos}],
            ),
            Node(
                package="marine_sensor_comm",
                executable="sensor_publisher",
                parameters=[params],
            ),
        ]
    )
