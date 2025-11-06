"""
Autonomous Surveillance Robot Application
Features: Patrol routes, motion detection, recording, alerts
"""
import sys
sys.path.insert(0, '../..')

from ros.core import Node, MessageBus, NodeManager, Message
from ros.actuators import Servo, Wheel
from ros.sensors import Camera, LIDAR, IMU
from ros.navigation import PathPlanner, Waypoint, Localization, Pose2D
from ros.utils import setup_logging
import logging
import time
import numpy as np
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime


class SurveillanceState(Enum):
    """Surveillance robot states"""
    IDLE = "idle"
    PATROLLING = "patrolling"
    INVESTIGATING = "investigating"
    TRACKING = "tracking"
    RETURNING_TO_BASE = "returning"
    ALERT = "alert"


@dataclass
class PatrolRoute:
    """Patrol route configuration"""
    name: str
    waypoints: List[Waypoint]
    repeat: bool = True
    dwell_time: float = 2.0  # Seconds to wait at each waypoint


@dataclass
class SecurityEvent:
    """Security event record"""
    event_id: str
    timestamp: datetime
    event_type: str  # "motion", "intrusion", "anomaly"
    location: Waypoint
    severity: int  # 1-5
    description: str
    image_captured: bool = False


class PatrolController(Node):
    """Controls patrol behavior"""

    def __init__(self, name: str, message_bus: MessageBus):
        super().__init__(name, message_bus, rate_hz=5.0)

        # Hardware
        self.left_wheel = Wheel("left_wheel", wheel_radius=0.075)
        self.right_wheel = Wheel("right_wheel", wheel_radius=0.075)
        self.camera_pan = Servo("camera_pan", min_angle=-90, max_angle=90)
        self.camera_tilt = Servo("camera_tilt", min_angle=-30, max_angle=30)

        # Navigation
        self.localization = Localization()
        self.path_planner = PathPlanner(grid_size=(150, 150), resolution=0.1)

        # State
        self.state = SurveillanceState.IDLE
        self.current_route: Optional[PatrolRoute] = None
        self.current_waypoint_idx = 0
        self.waypoint_reached_time = 0.0
        self.wheelbase = 0.35
        self.base_location = Waypoint(0.0, 0.0)

        # Patrol routes
        self.patrol_routes: List[PatrolRoute] = []

    def add_patrol_route(self, route: PatrolRoute):
        """Add a patrol route"""
        self.patrol_routes.append(route)
        logging.info(f"Added patrol route: {route.name} with {len(route.waypoints)} waypoints")

    def on_start(self):
        """Initialize patrol controller"""
        # Initialize hardware
        self.left_wheel.initialize()
        self.right_wheel.initialize()
        self.camera_pan.initialize()
        self.camera_tilt.initialize()

        # Center camera
        self.camera_pan.center()
        self.camera_tilt.set_angle(0)

        # Subscribe to events
        self.subscribe("security/event", self.on_security_event)
        self.subscribe("control/patrol", self.on_patrol_command)

        logging.info("Patrol controller initialized")

    def on_patrol_command(self, message: Message):
        """Handle patrol commands"""
        command = message.data.get('command')

        if command == 'start' and self.patrol_routes:
            self.current_route = self.patrol_routes[0]
            self.current_waypoint_idx = 0
            self.state = SurveillanceState.PATROLLING
            logging.info(f"Starting patrol: {self.current_route.name}")

        elif command == 'stop':
            self.state = SurveillanceState.IDLE
            self._stop_robot()
            logging.info("Patrol stopped")

        elif command == 'return_to_base':
            self.state = SurveillanceState.RETURNING_TO_BASE
            logging.info("Returning to base")

    def on_security_event(self, message: Message):
        """Handle security events"""
        event_type = message.data.get('type')
        severity = message.data.get('severity', 1)

        if severity >= 3:  # High severity
            self.state = SurveillanceState.INVESTIGATING
            location = message.data.get('location', [0, 0])
            self.investigate_location = Waypoint(location[0], location[1])
            logging.warning(f"High severity event detected: {event_type}")

    def update(self):
        """Patrol control loop"""
        pose = self.localization.get_pose()

        if self.state == SurveillanceState.IDLE:
            self._stop_robot()

        elif self.state == SurveillanceState.PATROLLING:
            self._patrol_route(pose)

        elif self.state == SurveillanceState.INVESTIGATING:
            self._investigate(pose)

        elif self.state == SurveillanceState.RETURNING_TO_BASE:
            self._return_to_base(pose)

        # Publish status
        self.publish("patrol/status", {
            'state': self.state.value,
            'position': (pose.x, pose.y, pose.theta),
            'current_route': self.current_route.name if self.current_route else None,
            'waypoint_progress': f"{self.current_waypoint_idx + 1}/{len(self.current_route.waypoints)}"
                if self.current_route else "N/A"
        })

    def _patrol_route(self, pose: Pose2D):
        """Execute patrol route"""
        if not self.current_route:
            return

        waypoint = self.current_route.waypoints[self.current_waypoint_idx]

        # Navigate to waypoint
        if not self._reached_waypoint(pose, waypoint):
            self._navigate_to(pose, waypoint)
        else:
            # Reached waypoint - dwell
            if self.waypoint_reached_time == 0:
                self.waypoint_reached_time = time.time()
                self._stop_robot()
                self._scan_area()  # Pan camera
                logging.info(f"Reached waypoint {self.current_waypoint_idx + 1}")

            # Wait at waypoint
            if time.time() - self.waypoint_reached_time >= self.current_route.dwell_time:
                # Move to next waypoint
                self.current_waypoint_idx += 1
                self.waypoint_reached_time = 0

                # Check if route complete
                if self.current_waypoint_idx >= len(self.current_route.waypoints):
                    if self.current_route.repeat:
                        self.current_waypoint_idx = 0
                        logging.info("Patrol route complete, repeating...")
                    else:
                        self.state = SurveillanceState.IDLE
                        logging.info("Patrol route complete")

    def _investigate(self, pose: Pose2D):
        """Investigate a location"""
        if not hasattr(self, 'investigate_location'):
            self.state = SurveillanceState.PATROLLING
            return

        if not self._reached_waypoint(pose, self.investigate_location):
            self._navigate_to(pose, self.investigate_location)
        else:
            # Arrived - perform investigation
            self._stop_robot()
            self._scan_area()
            time.sleep(3.0)  # Investigate

            # Return to patrol
            self.state = SurveillanceState.PATROLLING
            logging.info("Investigation complete, resuming patrol")

    def _return_to_base(self, pose: Pose2D):
        """Return to base location"""
        if not self._reached_waypoint(pose, self.base_location):
            self._navigate_to(pose, self.base_location)
        else:
            self._stop_robot()
            self.state = SurveillanceState.IDLE
            logging.info("Returned to base")

    def _navigate_to(self, pose: Pose2D, waypoint: Waypoint):
        """Navigate to waypoint"""
        dx = waypoint.x - pose.x
        dy = waypoint.y - pose.y
        desired_heading = np.arctan2(dy, dx)

        heading_error = desired_heading - pose.theta
        while heading_error > np.pi:
            heading_error -= 2 * np.pi
        while heading_error < -np.pi:
            heading_error += 2 * np.pi

        angular_velocity = 0.8 * heading_error
        linear_velocity = 0.6 * (1.0 - abs(heading_error) / np.pi)

        self._set_velocity(linear_velocity, angular_velocity)

    def _scan_area(self):
        """Scan area with camera"""
        # Pan camera left and right
        for angle in [-90, -45, 0, 45, 90, 0]:
            self.camera_pan.set_angle(angle)
            time.sleep(0.3)

    def _set_velocity(self, linear: float, angular: float):
        """Set robot velocity"""
        left_vel = linear - (angular * self.wheelbase / 2.0)
        right_vel = linear + (angular * self.wheelbase / 2.0)

        self.left_wheel.set_velocity(left_vel)
        self.right_wheel.set_velocity(right_vel)

        dt = 1.0 / self.rate_hz
        self.localization.update_velocity(linear, angular, dt)

    def _stop_robot(self):
        """Stop robot"""
        self.left_wheel.set_velocity(0.0)
        self.right_wheel.set_velocity(0.0)

    def _reached_waypoint(self, pose: Pose2D, waypoint: Waypoint,
                         threshold: float = 0.4) -> bool:
        """Check if reached waypoint"""
        dx = waypoint.x - pose.x
        dy = waypoint.y - pose.y
        return np.sqrt(dx**2 + dy**2) < threshold


class MotionDetector(Node):
    """Detects motion from camera feed"""

    def __init__(self, name: str, message_bus: MessageBus):
        super().__init__(name, message_bus, rate_hz=10.0)
        self.camera = Camera("surveillance_camera", width=1280, height=720)
        self.previous_frame = None
        self.motion_threshold = 0.1
        self.event_count = 0

    def on_start(self):
        """Initialize motion detector"""
        self.camera.initialize()
        logging.info("Motion detector initialized")

    def update(self):
        """Detect motion"""
        # Capture frame
        frame_data = self.camera.read()
        current_frame = frame_data.image

        if self.previous_frame is not None:
            # Simple motion detection (frame difference)
            diff = np.mean(np.abs(current_frame - self.previous_frame))

            if diff > self.motion_threshold:
                # Motion detected
                self.event_count += 1

                event = SecurityEvent(
                    event_id=f"EVT{self.event_count:04d}",
                    timestamp=datetime.now(),
                    event_type="motion",
                    location=Waypoint(0, 0),  # Would use localization
                    severity=2,
                    description="Motion detected in camera view",
                    image_captured=True
                )

                self.publish("security/event", {
                    'type': event.event_type,
                    'severity': event.severity,
                    'timestamp': str(event.timestamp),
                    'event_id': event.event_id
                })

                logging.info(f"Motion detected! Event ID: {event.event_id}")

        self.previous_frame = current_frame


class SecurityMonitor(Node):
    """Monitors and logs security events"""

    def __init__(self, name: str, message_bus: MessageBus):
        super().__init__(name, message_bus, rate_hz=1.0)
        self.events: List[SecurityEvent] = []
        self.alert_count = 0

    def on_start(self):
        """Initialize security monitor"""
        self.subscribe("security/event", self.on_security_event)
        logging.info("Security monitor initialized")

    def on_security_event(self, message: Message):
        """Handle security events"""
        # Log event
        self.events.append(message.data)
        self.alert_count += 1

        # Publish alert if high severity
        if message.data.get('severity', 0) >= 4:
            self.publish("security/alert", {
                'urgent': True,
                'event': message.data
            })
            logging.critical(f"SECURITY ALERT: {message.data}")

    def update(self):
        """Monitor security status"""
        # Publish statistics
        self.publish("security/stats", {
            'total_events': len(self.events),
            'alert_count': self.alert_count
        })


def main():
    """Main surveillance robot application"""
    setup_logging(level=logging.INFO)

    logging.info("=" * 60)
    logging.info("AUTONOMOUS SURVEILLANCE ROBOT SYSTEM")
    logging.info("=" * 60)

    # Create message bus and node manager
    message_bus = MessageBus()
    node_manager = NodeManager(message_bus)

    # Create nodes
    patrol_controller = PatrolController("patrol_controller", message_bus)
    motion_detector = MotionDetector("motion_detector", message_bus)
    security_monitor = SecurityMonitor("security_monitor", message_bus)

    # Register nodes
    node_manager.register_node(patrol_controller)
    node_manager.register_node(motion_detector)
    node_manager.register_node(security_monitor)

    # Add patrol routes
    patrol_controller.add_patrol_route(PatrolRoute(
        name="Perimeter Patrol",
        waypoints=[
            Waypoint(0, 0),
            Waypoint(10, 0),
            Waypoint(10, 10),
            Waypoint(0, 10),
        ],
        repeat=True,
        dwell_time=3.0
    ))

    # Start system
    logging.info("Starting surveillance system...")
    node_manager.start_all()

    # Start patrol
    time.sleep(1.0)
    patrol_start_msg = Message(topic="control/patrol", data={'command': 'start'})
    message_bus.publish(patrol_start_msg)

    # Run
    try:
        time.sleep(60)  # Run for 60 seconds
    except KeyboardInterrupt:
        logging.info("Interrupted by user")

    # Shutdown
    logging.info("Shutting down surveillance system...")
    node_manager.stop_all()


if __name__ == "__main__":
    main()
