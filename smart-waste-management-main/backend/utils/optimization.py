from flask import Blueprint, request, jsonify
from models.bin_model import Bin
from models.vehicle_model import Vehicle
from utils.graph_building import compute_multi_vehicle_route
import heapq
from config.config import db

optimization_routes = Blueprint('optimization_routes', __name__)
test_routes = Blueprint("test_routes", __name__)

@optimization_routes.route('/optimize/setup', methods=['POST'])
def setup_optimization():
    try:
        # Check if request has JSON data
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400

        bins = data.get('bins', [])
        vehicles = data.get('vehicles', [])
        start_location = data.get('start_location', {})
        
        # Validate required data
        if not bins or len(bins) == 0:
            return jsonify({"error": "No bins provided. Please add bins first."}), 400
        
        if not vehicles or len(vehicles) == 0:
            return jsonify({"error": "No vehicles provided. Please add vehicles first."}), 400
        
        # Validate bin data structure
        for i, bin_data in enumerate(bins):
            required_fields = ['bin_id', 'city_id', 'latitude', 'longitude', 'fill_percentage']
            for field in required_fields:
                if field not in bin_data:
                    return jsonify({"error": f"Bin {i+1} missing required field: {field}"}), 400
        
        # Validate vehicle data structure
        for i, vehicle_data in enumerate(vehicles):
            required_fields = ['city_id', 'vehicle_license', 'load_capacity', 'latitude', 'longitude']
            for field in required_fields:
                if field not in vehicle_data:
                    return jsonify({"error": f"Vehicle {i+1} missing required field: {field}"}), 400
            
            # Ensure current_load is 0 for new vehicles
            if 'current_load' not in vehicle_data:
                vehicle_data['current_load'] = 0
        
        print("Start Location:", start_location)
        print("Bins:", len(bins), "bins")
        print("Vehicles:", len(vehicles), "vehicles")

        # Clear existing data
        db.bins.delete_many({})
        db.vehicles.delete_many({})
        
        # Save Bins
        saved_bins = []
        for bin_data in bins:
            try:
                new_bin = Bin(
                    bin_id=bin_data['bin_id'],
                    city_id=bin_data['city_id'],
                    latitude=bin_data['latitude'],
                    longitude=bin_data['longitude'],
                    capacity=bin_data.get('capacity', 100),
                    fill_percentage=bin_data['fill_percentage']
                )
                new_bin.save()
                saved_bins.append(bin_data['bin_id'])
            except Exception as e:
                print(f"Error saving bin {bin_data.get('bin_id', 'unknown')}: {e}")
                return jsonify({"error": f"Failed to save bin {bin_data.get('bin_id', 'unknown')}: {str(e)}"}), 500

        # Save Vehicles
        saved_vehicles = []
        for vehicle_data in vehicles:
            try:
                new_vehicle = Vehicle(
                    city_id=vehicle_data['city_id'],
                    vehicle_license=vehicle_data['vehicle_license'],
                    load_capacity=vehicle_data['load_capacity'],
                    latitude=vehicle_data['latitude'],
                    longitude=vehicle_data['longitude'],
                    current_load=vehicle_data.get('current_load', 0),  # Ensure it starts at 0
                    assigned_bins=vehicle_data.get('assigned_bins', []),
                    status=vehicle_data.get('status', "available")
                )
                new_vehicle.save()
                saved_vehicles.append(vehicle_data['vehicle_license'])
            except Exception as e:
                print(f"Error saving vehicle {vehicle_data.get('vehicle_license', 'unknown')}: {e}")
                return jsonify({"error": f"Failed to save vehicle {vehicle_data.get('vehicle_license', 'unknown')}: {str(e)}"}), 500

        return jsonify({
            "message": "Bins and Vehicles saved successfully",
            "bins_saved": len(saved_bins),
            "vehicles_saved": len(saved_vehicles)
        }), 201
        
    except Exception as e:
        print(f"Error in setup_optimization: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


@test_routes.route('/test/build-graph', methods=['GET'])
def test_graph():
    try:
        result = compute_multi_vehicle_route()
        # compute_multi_vehicle_route() already returns a jsonify response, so return it directly
        return result
    except Exception as e:
        print(f"Error in test_graph: {e}")
        return jsonify({
            "error": f"Failed to compute routes: {str(e)}",
            "routes": []
        }), 500
