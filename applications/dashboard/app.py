"""
Web-based dashboard for robot monitoring and control
"""
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import sys
import threading
import time
sys.path.insert(0, '../..')

from ros.core import MessageBus, NodeManager, Message
from ros.utils import setup_logging
import logging

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ros-dashboard-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global state
message_bus = MessageBus()
node_manager = NodeManager(message_bus)
robot_state = {
    'status': 'stopped',
    'position': {'x': 0, 'y': 0, 'theta': 0},
    'sensors': {},
    'nodes': {}
}


class DashboardBridge:
    """Bridge between ROS and web dashboard"""

    def __init__(self, message_bus):
        self.message_bus = message_bus
        self._running = False
        self._thread = None

    def start(self):
        """Start listening to ROS messages"""
        self._running = True

        # Subscribe to all topics
        self.message_bus.subscribe('*', self.on_message)

        # Start status update thread
        self._thread = threading.Thread(target=self._update_loop, daemon=True)
        self._thread.start()

    def on_message(self, message: Message):
        """Handle ROS messages and broadcast to web clients"""
        # Update robot state
        if message.topic.startswith('robot/pose'):
            robot_state['position'] = message.data
        elif message.topic.startswith('sensors/'):
            sensor_type = message.topic.split('/')[-1]
            robot_state['sensors'][sensor_type] = message.data

        # Broadcast to web clients
        socketio.emit('ros_message', {
            'topic': message.topic,
            'data': message.data,
            'sender': message.sender,
            'timestamp': message.timestamp
        })

    def _update_loop(self):
        """Periodically update node status"""
        while self._running:
            robot_state['nodes'] = node_manager.get_node_status()
            socketio.emit('node_status', robot_state['nodes'])
            time.sleep(1.0)


# Initialize dashboard bridge
bridge = DashboardBridge(message_bus)


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/status')
def get_status():
    """Get current robot status"""
    return jsonify(robot_state)


@app.route('/api/nodes')
def get_nodes():
    """Get all registered nodes"""
    nodes = {name: node.is_running()
             for name, node in node_manager._nodes.items()}
    return jsonify(nodes)


@app.route('/api/topics')
def get_topics():
    """Get all active topics"""
    topics = message_bus.get_topics()
    return jsonify({'topics': topics})


@app.route('/api/messages/<topic>')
def get_messages(topic):
    """Get recent messages for a topic"""
    messages = message_bus.get_message_history(topic, limit=20)
    return jsonify([m.to_dict() for m in messages])


@app.route('/api/control/start', methods=['POST'])
def start_robot():
    """Start all nodes"""
    node_manager.start_all()
    robot_state['status'] = 'running'
    return jsonify({'success': True, 'status': 'running'})


@app.route('/api/control/stop', methods=['POST'])
def stop_robot():
    """Stop all nodes"""
    node_manager.stop_all()
    robot_state['status'] = 'stopped'
    return jsonify({'success': True, 'status': 'stopped'})


@app.route('/api/control/command', methods=['POST'])
def send_command():
    """Send command to robot"""
    data = request.json
    topic = data.get('topic', 'command')
    payload = data.get('data', {})

    from ros.core import Message
    msg = Message(topic=topic, data=payload, sender='dashboard')
    message_bus.publish(msg)

    return jsonify({'success': True})


@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    emit('status', {'message': 'Connected to ROS dashboard'})
    logging.info('Client connected to dashboard')


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logging.info('Client disconnected from dashboard')


@socketio.on('subscribe')
def handle_subscribe(data):
    """Handle topic subscription from client"""
    topic = data.get('topic')
    logging.info(f'Client subscribed to topic: {topic}')


def run_dashboard(host='0.0.0.0', port=5000, debug=False):
    """Run the dashboard server"""
    setup_logging(level=logging.INFO)

    # Start bridge
    bridge.start()

    logging.info(f'Starting ROS dashboard on http://{host}:{port}')
    socketio.run(app, host=host, port=port, debug=debug)


if __name__ == '__main__':
    run_dashboard(debug=True)
