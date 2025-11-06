"""
Sensor demonstration example
Shows all sensor types and their usage
"""
import sys
sys.path.insert(0, '..')

from ros.sensors import Camera, LIDAR, IMU, GPS, Ultrasonic
from ros.utils import setup_logging
import logging
import time


def demo_camera():
    """Demonstrate camera sensor"""
    logging.info("=== Camera Demo ===")

    camera = Camera("demo_camera", width=640, height=480, fps=30)
    camera.initialize()

    for i in range(5):
        data = camera.read()
        logging.info(f"Frame {i+1}: {data.width}x{data.height}, shape={data.image.shape}")
        time.sleep(0.1)

    logging.info(f"Total frames captured: {camera.get_frame_count()}\n")


def demo_lidar():
    """Demonstrate LIDAR sensor"""
    logging.info("=== LIDAR Demo ===")

    lidar = LIDAR("demo_lidar", num_points=360, max_range=10.0)
    lidar.initialize()

    for i in range(3):
        data = lidar.read()
        logging.info(f"Scan {i+1}: {len(data.ranges)} points")
        logging.info(f"  Min distance: {data.ranges.min():.2f}m")
        logging.info(f"  Max distance: {data.ranges.max():.2f}m")
        logging.info(f"  Mean distance: {data.ranges.mean():.2f}m")

        # Get Cartesian points
        points = data.get_cartesian_points()
        logging.info(f"  Cartesian points shape: {points.shape}")
        time.sleep(0.1)

    logging.info("")


def demo_imu():
    """Demonstrate IMU sensor"""
    logging.info("=== IMU Demo ===")

    imu = IMU("demo_imu", sample_rate=100.0)
    imu.initialize()

    for i in range(3):
        data = imu.read()
        logging.info(f"Reading {i+1}:")
        logging.info(f"  Acceleration: {data.acceleration}")
        logging.info(f"  Gyroscope: {data.gyroscope}")
        logging.info(f"  Temperature: {data.temperature:.1f}°C")

        if data.orientation is not None:
            rpy = data.get_roll_pitch_yaw()
            if rpy is not None:
                logging.info(f"  Roll/Pitch/Yaw: {rpy}")
        time.sleep(0.1)

    logging.info("")


def demo_gps():
    """Demonstrate GPS sensor"""
    logging.info("=== GPS Demo ===")

    gps = GPS("demo_gps", update_rate=1.0)
    gps.initialize({'initial_latitude': 37.7749, 'initial_longitude': -122.4194})

    for i in range(3):
        data = gps.read()
        logging.info(f"Reading {i+1}:")
        logging.info(f"  Position: ({data.latitude:.6f}, {data.longitude:.6f})")
        logging.info(f"  Altitude: {data.altitude:.1f}m")
        logging.info(f"  Speed: {data.speed:.2f}m/s, Heading: {data.heading:.1f}°")
        logging.info(f"  Satellites: {data.satellites}, HDOP: {data.hdop:.2f}")
        time.sleep(1.0)

    logging.info("")


def demo_ultrasonic():
    """Demonstrate ultrasonic sensor"""
    logging.info("=== Ultrasonic Demo ===")

    ultrasonic = Ultrasonic("demo_ultrasonic", min_range=0.02, max_range=4.0)
    ultrasonic.initialize()

    for i in range(5):
        data = ultrasonic.read()
        logging.info(f"Reading {i+1}: distance={data.distance:.3f}m, "
                   f"confidence={data.confidence:.2f}, valid={data.is_valid()}")
        time.sleep(0.1)

    # Demo multiple readings
    data = ultrasonic.read_multiple(num_samples=5)
    logging.info(f"Median of 5 samples: {data.distance:.3f}m\n")


def main():
    """Main function"""
    setup_logging(level=logging.INFO)

    logging.info("ROS Sensor Demonstration\n")

    demo_camera()
    demo_lidar()
    demo_imu()
    demo_gps()
    demo_ultrasonic()

    logging.info("All sensor demos completed!")


if __name__ == "__main__":
    main()
