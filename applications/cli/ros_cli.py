#!/usr/bin/env python3
"""
ROS Command Line Interface
Control and monitor robots from the command line
"""
import sys
import argparse
import time
sys.path.insert(0, '../..')

from ros.core import MessageBus, NodeManager, Message
from ros.utils import setup_logging, ConfigManager
import logging


class ROSCLI:
    """ROS Command Line Interface"""

    def __init__(self):
        self.message_bus = MessageBus()
        self.node_manager = NodeManager(self.message_bus)

    def list_nodes(self):
        """List all registered nodes"""
        nodes = self.node_manager.get_all_nodes()

        if not nodes:
            print("No nodes registered")
            return

        print("\n📋 Registered Nodes:")
        print("=" * 60)
        for node in nodes:
            status = "🟢 Running" if node.is_running() else "🔴 Stopped"
            print(f"  {node.name:30} {status:15} @ {node.rate_hz}Hz")
        print("=" * 60)

    def list_topics(self):
        """List all active topics"""
        topics = self.message_bus.get_topics()

        if not topics:
            print("No active topics")
            return

        print("\n📡 Active Topics:")
        print("=" * 60)
        for topic in topics:
            count = self.message_bus.get_subscriber_count(topic)
            print(f"  {topic:40} ({count} subscribers)")
        print("=" * 60)

    def monitor_topic(self, topic: str, duration: int = 10):
        """Monitor messages on a topic"""
        print(f"\n👁️  Monitoring topic: {topic}")
        print(f"Duration: {duration} seconds")
        print("=" * 60)

        messages_received = []

        def callback(message: Message):
            messages_received.append(message)
            timestamp = time.strftime('%H:%M:%S', time.localtime(message.timestamp))
            print(f"[{timestamp}] From: {message.sender}")
            print(f"  Data: {message.data}")
            print("-" * 60)

        self.message_bus.subscribe(topic, callback)

        time.sleep(duration)

        print(f"\nReceived {len(messages_received)} messages")

    def publish_message(self, topic: str, data: str):
        """Publish a message to a topic"""
        # Try to parse data as JSON
        import json
        try:
            data_parsed = json.loads(data)
        except:
            data_parsed = data

        message = Message(topic=topic, data=data_parsed, sender="cli")
        self.message_bus.publish(message)

        print(f"✅ Published to {topic}: {data_parsed}")

    def start_nodes(self):
        """Start all nodes"""
        print("\n▶️  Starting all nodes...")
        self.node_manager.start_all()
        print("✅ All nodes started")

    def stop_nodes(self):
        """Stop all nodes"""
        print("\n⏹️  Stopping all nodes...")
        self.node_manager.stop_all()
        print("✅ All nodes stopped")

    def status(self):
        """Show system status"""
        print("\n" + "=" * 60)
        print("🤖 ROS SYSTEM STATUS")
        print("=" * 60)

        # Node status
        node_status = self.node_manager.get_node_status()
        running = sum(1 for status in node_status.values() if status)
        total = len(node_status)

        print(f"\n📊 Nodes: {running}/{total} running")

        # Topic status
        topics = self.message_bus.get_topics()
        print(f"📡 Topics: {len(topics)} active")

        # Recent activity
        history = self.message_bus.get_message_history(limit=5)
        print(f"💬 Recent messages: {len(history)}")

        if history:
            print("\nLast 5 messages:")
            for msg in history[-5:]:
                timestamp = time.strftime('%H:%M:%S', time.localtime(msg.timestamp))
                print(f"  [{timestamp}] {msg.topic} from {msg.sender}")

        print("=" * 60)

    def run_example(self, example_name: str):
        """Run an example application"""
        examples = {
            'sensor': '../../examples/sensor_demo.py',
            'actuator': '../../examples/actuator_demo.py',
            'simple': '../../examples/simple_robot.py',
            'navigation': '../../examples/autonomous_navigation.py'
        }

        if example_name not in examples:
            print(f"Unknown example: {example_name}")
            print(f"Available examples: {', '.join(examples.keys())}")
            return

        import subprocess
        print(f"\n🚀 Running example: {example_name}")
        subprocess.run([sys.executable, examples[example_name]])


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='ROS Command Line Interface',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  ros-cli status                    Show system status
  ros-cli list nodes                List all nodes
  ros-cli list topics               List all topics
  ros-cli monitor sensor/lidar 10   Monitor topic for 10 seconds
  ros-cli publish cmd/vel '{"x":1}' Publish message to topic
  ros-cli start                     Start all nodes
  ros-cli stop                      Stop all nodes
  ros-cli run sensor                Run sensor example
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # List command
    list_parser = subparsers.add_parser('list', help='List resources')
    list_parser.add_argument('resource', choices=['nodes', 'topics'],
                            help='Resource to list')

    # Monitor command
    monitor_parser = subparsers.add_parser('monitor', help='Monitor a topic')
    monitor_parser.add_argument('topic', help='Topic to monitor')
    monitor_parser.add_argument('duration', type=int, nargs='?', default=10,
                               help='Duration in seconds (default: 10)')

    # Publish command
    publish_parser = subparsers.add_parser('publish', help='Publish a message')
    publish_parser.add_argument('topic', help='Topic to publish to')
    publish_parser.add_argument('data', help='Message data (JSON format)')

    # Start/Stop commands
    subparsers.add_parser('start', help='Start all nodes')
    subparsers.add_parser('stop', help='Stop all nodes')

    # Status command
    subparsers.add_parser('status', help='Show system status')

    # Run command
    run_parser = subparsers.add_parser('run', help='Run an example')
    run_parser.add_argument('example',
                           choices=['sensor', 'actuator', 'simple', 'navigation'],
                           help='Example to run')

    args = parser.parse_args()

    # Setup logging
    setup_logging(level=logging.WARNING)  # Quiet for CLI

    # Create CLI
    cli = ROSCLI()

    # Execute command
    if args.command == 'list':
        if args.resource == 'nodes':
            cli.list_nodes()
        elif args.resource == 'topics':
            cli.list_topics()

    elif args.command == 'monitor':
        cli.monitor_topic(args.topic, args.duration)

    elif args.command == 'publish':
        cli.publish_message(args.topic, args.data)

    elif args.command == 'start':
        cli.start_nodes()

    elif args.command == 'stop':
        cli.stop_nodes()

    elif args.command == 'status':
        cli.status()

    elif args.command == 'run':
        cli.run_example(args.example)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
