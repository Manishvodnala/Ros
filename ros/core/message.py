"""
Message class for inter-node communication
"""
import time
from typing import Any, Dict
from dataclasses import dataclass, field


@dataclass
class Message:
    """
    Base message class for ROS communication

    Attributes:
        topic: The topic this message is published to
        data: The message payload
        sender: The node that sent this message
        timestamp: When the message was created
        metadata: Additional message metadata
    """
    topic: str
    data: Any
    sender: str = ""
    timestamp: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __repr__(self) -> str:
        return f"Message(topic='{self.topic}', sender='{self.sender}', timestamp={self.timestamp})"

    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary"""
        return {
            'topic': self.topic,
            'data': self.data,
            'sender': self.sender,
            'timestamp': self.timestamp,
            'metadata': self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """Create message from dictionary"""
        return cls(
            topic=data.get('topic', ''),
            data=data.get('data'),
            sender=data.get('sender', ''),
            timestamp=data.get('timestamp', time.time()),
            metadata=data.get('metadata', {})
        )
