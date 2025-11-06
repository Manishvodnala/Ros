"""
NodeManager - Manages the lifecycle of all nodes in the system
"""
import logging
from typing import Dict, List, Optional
import signal
import sys

from .node import Node
from .message_bus import MessageBus

logger = logging.getLogger(__name__)


class NodeManager:
    """
    Manages the lifecycle of all nodes in the ROS system
    """

    def __init__(self, message_bus: Optional[MessageBus] = None):
        """
        Initialize the node manager

        Args:
            message_bus: Optional message bus (creates new one if not provided)
        """
        self.message_bus = message_bus or MessageBus()
        self._nodes: Dict[str, Node] = {}
        self._running = False

        # Register signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        logger.info("NodeManager initialized")

    def register_node(self, node: Node) -> None:
        """
        Register a node with the manager

        Args:
            node: Node to register
        """
        if node.name in self._nodes:
            logger.warning(f"Node '{node.name}' already registered, replacing")

        self._nodes[node.name] = node
        logger.info(f"Node '{node.name}' registered")

    def unregister_node(self, name: str) -> None:
        """
        Unregister a node

        Args:
            name: Name of node to unregister
        """
        if name in self._nodes:
            node = self._nodes[name]
            if node.is_running():
                node.stop()
            del self._nodes[name]
            logger.info(f"Node '{name}' unregistered")

    def get_node(self, name: str) -> Optional[Node]:
        """
        Get a node by name

        Args:
            name: Node name

        Returns:
            Node if found, None otherwise
        """
        return self._nodes.get(name)

    def get_all_nodes(self) -> List[Node]:
        """Get list of all registered nodes"""
        return list(self._nodes.values())

    def start_all(self) -> None:
        """Start all registered nodes"""
        self._running = True
        for node in self._nodes.values():
            if not node.is_running():
                node.start()
        logger.info("All nodes started")

    def stop_all(self) -> None:
        """Stop all registered nodes"""
        self._running = False
        for node in self._nodes.values():
            if node.is_running():
                node.stop()
        logger.info("All nodes stopped")

    def start_node(self, name: str) -> bool:
        """
        Start a specific node

        Args:
            name: Node name

        Returns:
            True if started successfully
        """
        node = self.get_node(name)
        if node:
            node.start()
            return True
        return False

    def stop_node(self, name: str) -> bool:
        """
        Stop a specific node

        Args:
            name: Node name

        Returns:
            True if stopped successfully
        """
        node = self.get_node(name)
        if node:
            node.stop()
            return True
        return False

    def get_node_status(self) -> Dict[str, bool]:
        """Get running status of all nodes"""
        return {name: node.is_running() for name, node in self._nodes.items()}

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, shutting down...")
        self.stop_all()
        sys.exit(0)

    def spin(self) -> None:
        """
        Keep the manager running until interrupted
        Blocks the current thread
        """
        import time

        self.start_all()

        try:
            while self._running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
        finally:
            self.stop_all()
