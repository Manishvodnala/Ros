"""
Actuator demonstration example
Shows motor, servo, and wheel control
"""
import sys
sys.path.insert(0, '..')

from ros.actuators import Motor, Servo, Wheel, MotorCommand, ServoCommand
from ros.utils import setup_logging
import logging
import time


def demo_motor():
    """Demonstrate motor control"""
    logging.info("=== Motor Demo ===")

    motor = Motor("demo_motor", max_rpm=6000.0, has_encoder=True)
    motor.initialize()

    # Test different speeds
    speeds = [0.5, 1.0, 0.0, -0.5, -1.0, 0.0]

    for speed in speeds:
        motor.set_speed(speed, mode="normalized")
        logging.info(f"Motor speed: {motor.get_speed():.2f} (normalized), "
                   f"RPM: {motor.get_rpm():.0f}")
        time.sleep(0.5)

    motor.stop()
    logging.info("Motor stopped\n")


def demo_servo():
    """Demonstrate servo control"""
    logging.info("=== Servo Demo ===")

    servo = Servo("demo_servo", min_angle=0.0, max_angle=180.0)
    servo.initialize()

    # Test different angles
    angles = [0, 45, 90, 135, 180, 90]

    for angle in angles:
        servo.set_angle(angle)
        logging.info(f"Servo angle: {servo.get_angle():.1f}°")
        time.sleep(0.5)

    servo.center()
    logging.info(f"Servo centered at: {servo.get_angle():.1f}°\n")


def demo_wheel():
    """Demonstrate wheel control"""
    logging.info("=== Wheel Demo ===")

    wheel = Wheel("demo_wheel", wheel_radius=0.05, max_rpm=300.0)
    wheel.initialize()

    # Test different velocities
    velocities = [0.1, 0.3, 0.5, 0.3, 0.0, -0.2, 0.0]

    for vel in velocities:
        wheel.set_velocity(vel)
        logging.info(f"Wheel velocity: {wheel.get_velocity():.3f} m/s, "
                   f"RPM: {wheel.get_rpm():.1f}")
        time.sleep(0.5)

    wheel.stop()
    logging.info(f"Distance traveled: {wheel.get_distance_traveled():.3f}m\n")


def demo_differential_drive():
    """Demonstrate differential drive control"""
    logging.info("=== Differential Drive Demo ===")

    left_wheel = Wheel("left_wheel", wheel_radius=0.05)
    right_wheel = Wheel("right_wheel", wheel_radius=0.05)

    left_wheel.initialize()
    right_wheel.initialize()

    maneuvers = [
        ("Forward", 0.3, 0.3),
        ("Turn left", 0.1, 0.3),
        ("Turn right", 0.3, 0.1),
        ("Rotate left", -0.2, 0.2),
        ("Backward", -0.2, -0.2),
        ("Stop", 0.0, 0.0)
    ]

    for name, left_vel, right_vel in maneuvers:
        left_wheel.set_velocity(left_vel)
        right_wheel.set_velocity(right_vel)
        logging.info(f"{name}: L={left_vel:.2f} m/s, R={right_vel:.2f} m/s")
        time.sleep(1.0)

    logging.info("")


def main():
    """Main function"""
    setup_logging(level=logging.INFO)

    logging.info("ROS Actuator Demonstration\n")

    demo_motor()
    demo_servo()
    demo_wheel()
    demo_differential_drive()

    logging.info("All actuator demos completed!")


if __name__ == "__main__":
    main()
