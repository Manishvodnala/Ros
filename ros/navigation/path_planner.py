"""
Path planning algorithms
"""
from dataclasses import dataclass
from typing import List, Tuple, Optional
import numpy as np
import logging

logger = logging.getLogger(__name__)


@dataclass
class Waypoint:
    """Represents a waypoint in a path"""
    x: float
    y: float
    heading: Optional[float] = None  # Optional heading in radians

    def distance_to(self, other: 'Waypoint') -> float:
        """Calculate distance to another waypoint"""
        return np.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)

    def to_tuple(self) -> Tuple[float, float]:
        """Convert to (x, y) tuple"""
        return (self.x, self.y)


@dataclass
class Path:
    """Represents a planned path"""
    waypoints: List[Waypoint]
    total_distance: float = 0.0

    def __post_init__(self):
        """Calculate total path distance"""
        if len(self.waypoints) > 1:
            self.total_distance = sum(
                self.waypoints[i].distance_to(self.waypoints[i+1])
                for i in range(len(self.waypoints) - 1)
            )

    def get_point_at_distance(self, distance: float) -> Optional[Waypoint]:
        """
        Get waypoint at a specific distance along the path

        Args:
            distance: Distance along path

        Returns:
            Waypoint at that distance, or None if beyond path
        """
        if distance < 0 or distance > self.total_distance:
            return None

        current_distance = 0.0
        for i in range(len(self.waypoints) - 1):
            segment_length = self.waypoints[i].distance_to(self.waypoints[i+1])

            if current_distance + segment_length >= distance:
                # Interpolate between waypoints
                t = (distance - current_distance) / segment_length
                w1, w2 = self.waypoints[i], self.waypoints[i+1]

                x = w1.x + t * (w2.x - w1.x)
                y = w1.y + t * (w2.y - w1.y)

                return Waypoint(x, y)

            current_distance += segment_length

        return self.waypoints[-1]


class PathPlanner:
    """
    Path planning using various algorithms
    """

    def __init__(self, grid_size: Tuple[int, int] = (100, 100),
                 resolution: float = 0.1):
        """
        Initialize path planner

        Args:
            grid_size: Grid dimensions (width, height)
            resolution: Grid resolution in meters
        """
        self.grid_size = grid_size
        self.resolution = resolution
        self.obstacle_map = np.zeros(grid_size, dtype=bool)

        logger.info(f"PathPlanner initialized: grid={grid_size}, resolution={resolution}m")

    def set_obstacle(self, x: float, y: float, radius: float = 0.5) -> None:
        """
        Add a circular obstacle to the map

        Args:
            x: X position in meters
            y: Y position in meters
            radius: Obstacle radius in meters
        """
        # Convert world coordinates to grid coordinates
        gx = int(x / self.resolution)
        gy = int(y / self.resolution)
        gr = int(radius / self.resolution)

        # Mark obstacle region
        for i in range(max(0, gx - gr), min(self.grid_size[0], gx + gr + 1)):
            for j in range(max(0, gy - gr), min(self.grid_size[1], gy + gr + 1)):
                if (i - gx)**2 + (j - gy)**2 <= gr**2:
                    self.obstacle_map[i, j] = True

    def clear_obstacles(self) -> None:
        """Clear all obstacles from the map"""
        self.obstacle_map.fill(False)

    def plan_straight_line(self, start: Waypoint, goal: Waypoint) -> Path:
        """
        Plan a straight line path

        Args:
            start: Start waypoint
            goal: Goal waypoint

        Returns:
            Straight line path
        """
        return Path(waypoints=[start, goal])

    def plan_astar(self, start: Waypoint, goal: Waypoint) -> Optional[Path]:
        """
        A* path planning algorithm

        Args:
            start: Start waypoint
            goal: Goal waypoint

        Returns:
            Planned path or None if no path found
        """
        import heapq

        # Convert to grid coordinates
        start_grid = (int(start.x / self.resolution), int(start.y / self.resolution))
        goal_grid = (int(goal.x / self.resolution), int(goal.y / self.resolution))

        # Check bounds
        if not self._is_valid_grid_point(start_grid) or not self._is_valid_grid_point(goal_grid):
            logger.warning("Start or goal is out of bounds")
            return None

        # Check if blocked
        if self.obstacle_map[start_grid] or self.obstacle_map[goal_grid]:
            logger.warning("Start or goal is in obstacle")
            return None

        # A* algorithm
        open_set = [(0, start_grid)]
        came_from = {}
        g_score = {start_grid: 0}
        f_score = {start_grid: self._heuristic(start_grid, goal_grid)}

        while open_set:
            _, current = heapq.heappop(open_set)

            if current == goal_grid:
                # Reconstruct path
                path_grid = self._reconstruct_path(came_from, current)
                waypoints = [
                    Waypoint(x * self.resolution, y * self.resolution)
                    for x, y in path_grid
                ]
                return Path(waypoints=waypoints)

            # Explore neighbors (8-connected)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1),
                          (-1, -1), (-1, 1), (1, -1), (1, 1)]:
                neighbor = (current[0] + dx, current[1] + dy)

                if not self._is_valid_grid_point(neighbor) or self.obstacle_map[neighbor]:
                    continue

                tentative_g = g_score[current] + np.sqrt(dx**2 + dy**2)

                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + self._heuristic(neighbor, goal_grid)
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))

        logger.warning("No path found")
        return None

    def _is_valid_grid_point(self, point: Tuple[int, int]) -> bool:
        """Check if grid point is valid"""
        x, y = point
        return 0 <= x < self.grid_size[0] and 0 <= y < self.grid_size[1]

    def _heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> float:
        """Euclidean distance heuristic"""
        return np.sqrt((a[0] - b[0])**2 + (a[1] - b[1])**2)

    def _reconstruct_path(self, came_from: dict, current: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Reconstruct path from A* came_from dict"""
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path

    def smooth_path(self, path: Path, smoothing_factor: float = 0.5) -> Path:
        """
        Smooth a path using simple averaging

        Args:
            path: Path to smooth
            smoothing_factor: Smoothing strength (0-1)

        Returns:
            Smoothed path
        """
        if len(path.waypoints) <= 2:
            return path

        smoothed = [path.waypoints[0]]

        for i in range(1, len(path.waypoints) - 1):
            prev = path.waypoints[i-1]
            curr = path.waypoints[i]
            next_wp = path.waypoints[i+1]

            # Average with neighbors
            new_x = curr.x + smoothing_factor * ((prev.x + next_wp.x) / 2 - curr.x)
            new_y = curr.y + smoothing_factor * ((prev.y + next_wp.y) / 2 - curr.y)

            smoothed.append(Waypoint(new_x, new_y))

        smoothed.append(path.waypoints[-1])

        return Path(waypoints=smoothed)
