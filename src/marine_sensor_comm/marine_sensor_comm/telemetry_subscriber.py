from pathlib import Path
import csv, json, time
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import String

class TelemetrySubscriber(Node):
    def __init__(self):
        super().__init__('telemetry_subscriber')
        self.declare_parameter('qos_reliability', 'reliable')
        self.declare_parameter('csv_path', 'results/telemetry.csv')
        rel = self.get_parameter('qos_reliability').value
        qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE if rel == 'reliable' else ReliabilityPolicy.BEST_EFFORT)
        self.sub = self.create_subscription(String, 'marine/telemetry', self.on_msg, qos)
        self.received = 0
        self.max_seq = 0
        self.latencies = []
        Path('results').mkdir(exist_ok=True)
        self.csv = open(self.get_parameter('csv_path').value, 'x', newline='', buffering=1)
        self.writer = csv.writer(self.csv)
        self.writer.writerow(['seq', 'temperature_c', 'depth_m', 'pressure_kpa', 'latency_ms'])
        self.timer = self.create_timer(5.0, self.report)

    def on_msg(self, msg):
        d = json.loads(msg.data)
        latency_ms = (time.monotonic() - d['stamp']) * 1000.0
        self.received += 1
        self.max_seq = max(self.max_seq, d['seq'])
        self.latencies.append(latency_ms)
        self.writer.writerow([d['seq'], d['temperature_c'], d['depth_m'], d['pressure_kpa'], round(latency_ms, 2)])
        self.csv.flush()

    def report(self):
        if self.max_seq == 0:
            return
        avg = sum(self.latencies) / len(self.latencies)
        self.get_logger().info(f'received={self.received} mean_sample_age={avg:.1f}ms')

def main():
    rclpy.init()
    node = TelemetrySubscriber()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.csv.close()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
