"""
Node - Base class for all ROS nodes
"""
import threading
import time
import logging
from typing import Optional, Callable, Dict, Any
from abc import ABC, abstractmethod

from .message import Message
from .message_bus import MessageBus

logger = logging.getLogger(__name__)


class Node(ABC):
    """
    Base class for all ROS nodes

    A node is an independent processing unit that can:
    - Publish messages to topics
    - Subscribe to topics
    - Process data
    - Manage its own lifecycle
    """

    def __init__(self, name: str, message_bus: MessageBus, rate_hz: float = 10.0):
        """
        Initialize a node

        Args:
            name: Unique name for this node
            message_bus: The message bus to use for communication
            rate_hz: Node execution rate in Hz
        """
        self.name = name
        self.message_bus = message_bus
        self.rate_hz = rate_hz
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()
        self._subscriptions: Dict[str, Callable] = {}

        logger.info(f"Node '{self.name}' initialized")

    def start(self) -> None:
        """Start the node"""
        if self._running:
            logger.warning(f"Node '{self.name}' is already running")
            return

        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info(f"Node '{self.name}' started")

    def stop(self) -> None:
        """Stop the node"""
        if not self._running:
            return

        self._running = False
        if self._thread:
            self._thread.join(timeout=5.0)

        # Unsubscribe from all topics
        for topic, callback in self._subscriptions.items():
            self.message_bus.unsubscribe(topic, callback)

        logger.info(f"Node '{self.name}' stopped")

    def _run_loop(self) -> None:
        """Main execution loop"""
        period = 1.0 / self.rate_hz

        self.on_start()

        while self._running:
            start_time = time.time()

            try:
                self.update()
            except Exception as e:
                logger.error(f"Error in node '{self.name}' update: {e}")

            # Sleep to maintain rate
            elapsed = time.time() - start_time
            sleep_time = max(0, period - elapsed)
            time.sleep(sleep_time)

        self.on_shutdown()

    def publish(self, topic: str, data: Any, metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Publish a message to a topic

        Args:
            topic: Topic to publish to
            data: Message data
            metadata: Optional metadata
        """
        message = Message(
            topic=topic,
            data=data,
            sender=self.name,
            metadata=metadata or {}
        )
        self.message_bus.publish(message)

    def subscribe(self, topic: str, callback: Callable[[Message], None]) -> None:
        """
        Subscribe to a topic

        Args:
            topic: Topic to subscribe to
            callback: Function to call when message received
        """
        self._subscriptions[topic] = callback
        self.message_bus.subscribe(topic, callback)

    def unsubscribe(self, topic: str) -> None:
        """
        Unsubscribe from a topic

        Args:
            topic: Topic to unsubscribe from
        """
        if topic in self._subscriptions:
            callback = self._subscriptions[topic]
            self.message_bus.unsubscribe(topic, callback)
            del self._subscriptions[topic]

    @abstractmethod
    def update(self) -> None:
        """
        Main update method called at the node's rate
        Override this in subclasses
        """
        pass

    def on_start(self) -> None:
        """Called when node starts. Override in subclasses."""
        pass

    def on_shutdown(self) -> None:
        """Called when node shuts down. Override in subclasses."""
        pass

    def is_running(self) -> bool:
        """Check if node is running"""
        return self._running
