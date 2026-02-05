from flask import Flask, request, jsonify
from flask_socketio import SocketIO
from flask_cors import CORS
from routes.bin_routes import bin_routes
from routes.vehicle_routes import vehicle_routes
from utils.optimization import optimization_routes, test_routes
from datetime import datetime, timezone

app=Flask(__name__)
# Enable CORS for frontend running on port 5173
CORS(app, resources={r"/*": {"origins": ["http://localhost:5173", "http://localhost:4000"]}}, supports_credentials=True, allow_headers=["Content-Type", "Authorization"])
socketIo = SocketIO(app, cors_allowed_origins=["http://localhost:5173", "http://localhost:4000"])

app.register_blueprint(bin_routes, url_prefix='/api')
app.register_blueprint(vehicle_routes, url_prefix='/api')
app.register_blueprint(optimization_routes, url_prefix='/api')
app.register_blueprint(test_routes, url_prefix='/api')

@app.route('/')
def home():
    return "Smart Waste Management System Simulator"

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        "ok": True,
        "service": "smart-waste-backend",
        "time": datetime.now(timezone.utc).isoformat()
    }), 200


@socketIo.on('update_bin')
def handle_bin_update(data):
    print(f"Bin update received: {data}")
    socketIo.emit('bin_update', data, broadcast=True)

@socketIo.on('update_route')
def handle_route_update(data):
    print(f"Route update received: {data}")
    socketIo.emit('route_update', data, broadcast=True)

@app.before_request
def handle_preflight():
    if request.method == 'OPTIONS':
        response = app.make_default_options_response()
        headers = {
            'Access-Control-Allow-Origin': request.headers.get('Origin', '*'),
            'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization',
            'Access-Control-Max-Age': '3600'
        }
        return '', 200, headers

if __name__ == '__main__':
    socketIo.run(app, host='localhost', port=4000, debug=True)