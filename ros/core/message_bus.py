"""
MessageBus - Central communication hub for publish-subscribe messaging
"""
import threading
from typing import Dict, List, Callable, Optional
from collections import defaultdict
import queue
import logging

from .message import Message

logger = logging.getLogger(__name__)


class MessageBus:
    """
    Central message bus for publish-subscribe communication between nodes
    """

    def __init__(self, max_queue_size: int = 1000):
        """
        Initialize the message bus

        Args:
            max_queue_size: Maximum size for message queues
        """
        self._subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self._message_queues: Dict[str, queue.Queue] = {}
        self._lock = threading.RLock()
        self._running = False
        self._max_queue_size = max_queue_size
        self._message_history: List[Message] = []
        self._max_history = 100

    def subscribe(self, topic: str, callback: Callable[[Message], None]) -> None:
        """
        Subscribe to a topic

        Args:
            topic: Topic name to subscribe to
            callback: Function to call when message is received
        """
        with self._lock:
            if callback not in self._subscribers[topic]:
                self._subscribers[topic].append(callback)
                logger.debug(f"Subscribed to topic: {topic}")

    def unsubscribe(self, topic: str, callback: Callable[[Message], None]) -> None:
        """
        Unsubscribe from a topic

        Args:
            topic: Topic name to unsubscribe from
            callback: The callback function to remove
        """
        with self._lock:
            if callback in self._subscribers[topic]:
                self._subscribers[topic].remove(callback)
                logger.debug(f"Unsubscribed from topic: {topic}")

    def publish(self, message: Message) -> None:
        """
        Publish a message to a topic

        Args:
            message: Message to publish
        """
        with self._lock:
            # Store in history
            self._message_history.append(message)
            if len(self._message_history) > self._max_history:
                self._message_history.pop(0)

            # Notify subscribers
            topic = message.topic
            if topic in self._subscribers:
                for callback in self._subscribers[topic]:
                    try:
                        callback(message)
                    except Exception as e:
                        logger.error(f"Error in subscriber callback for topic {topic}: {e}")

            # Handle wildcard subscriptions
            if '*' in self._subscribers:
                for callback in self._subscribers['*']:
                    try:
                        callback(message)
                    except Exception as e:
                        logger.error(f"Error in wildcard subscriber callback: {e}")

    def get_topics(self) -> List[str]:
        """Get list of all active topics"""
        with self._lock:
            return list(self._subscribers.keys())

    def get_subscriber_count(self, topic: str) -> int:
        """Get number of subscribers for a topic"""
        with self._lock:
            return len(self._subscribers.get(topic, []))

    def get_message_history(self, topic: Optional[str] = None, limit: int = 10) -> List[Message]:
        """
        Get recent message history

        Args:
            topic: Optional topic to filter by
            limit: Maximum number of messages to return
        """
        with self._lock:
            if topic:
                messages = [m for m in self._message_history if m.topic == topic]
            else:
                messages = self._message_history
            return messages[-limit:]

    def clear_history(self) -> None:
        """Clear message history"""
        with self._lock:
            self._message_history.clear()
