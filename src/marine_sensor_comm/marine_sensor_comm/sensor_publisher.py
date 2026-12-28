from pathlib import Path
import json, math, random, time
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import String

class SensorPublisher(Node):
    def __init__(self):
        super().__init__('sensor_publisher')
        self.declare_parameter('qos_reliability', 'reliable')  # reliable | best_effort
        self.declare_parameter('loss_rate', 0.0)               # source omission probability 0..1
        self.declare_parameter('latency_ms', 0.0)              # simulated added latency
        self.declare_parameter('rate_hz', 10.0)
        rel = self.get_parameter('qos_reliability').value
        qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE if rel == 'reliable' else ReliabilityPolicy.BEST_EFFORT)
        self.pub = self.create_publisher(String, 'marine/telemetry', qos)
        seed = self.declare_parameter('seed', 42).value
        self.skip_rng = random.Random(seed)
        self.noise = random.Random(seed + 1)
        self.skip = self.get_parameter('loss_rate').value
        if not 0 <= self.skip <= 1:
            raise ValueError('SKIP must be between 0 and 1')
        Path('results').mkdir(exist_ok=True)
        self.log = open('results/source.csv', 'x', buffering=1)
        print('seq,event', file=self.log)
        self.seq = 0
        self.t0 = time.monotonic()
        self.timer = self.create_timer(1.0 / self.get_parameter('rate_hz').value, self.tick)
        self.get_logger().info(f'publishing marine/telemetry qos={rel}')

    def tick(self):
        if self.seq >= 100:
            self.timer.cancel()
            return
        if not self.seq and not self.pub.get_subscription_count():
            return
        self.seq += 1
        if self.skip_rng.random() < self.skip:
            print(f'{self.seq},skipped', file=self.log)
            return  # simulated loss: message never sent
        t = time.monotonic() - self.t0
        depth = round(20.0 + 5.0 * math.sin(t / 45.0), 3)
        msg = {
            'seq': self.seq,
            'stamp': time.monotonic(),
            'temperature_c': round(8.0 + 1.5 * math.sin(t / 30.0) + self.noise.gauss(0, 0.05), 3),
            'depth_m': depth,
            'pressure_kpa': round(101.3 + 9.8 * depth, 2),
        }
        latency = self.get_parameter('latency_ms').value / 1000.0
        if latency > 0:
            time.sleep(latency)
        self.pub.publish(String(data=json.dumps(msg)))
        print(f'{self.seq},published', file=self.log)

def main():
    rclpy.init()
    node = SensorPublisher()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.log.close()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
