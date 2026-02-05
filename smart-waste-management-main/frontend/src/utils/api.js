const BASE_URL = "http://localhost:4000";
function generateVehicleLicense(cityId, index) {
  const timestamp = Date.now().toString().slice(-5); // Last 5 digits of timestamp
  return `VEH-${cityId}-${timestamp}-${index}`;
}
export const fetchOptimizedRoute = async() => {
  try {
    const response = await fetch(`${BASE_URL}/api/test/build-graph`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });

    const data = await response.json();

    if (!response.ok) {
      // Use backend error message if available
      const errorMessage = data.error || data.message || "Failed to fetch optimized route";
      throw new Error(errorMessage);
    }

    // Ensure routes array exists
    if (!data.routes) {
      console.warn("Response missing routes array, defaulting to empty array");
      return { routes: [] };
    }

    return data;
  } catch (error) {
    console.error("Error fetching optimized route:", error);
    // Re-throw with a more user-friendly message if it's a network error
    if (error.message === "Failed to fetch" || error.name === "TypeError") {
      throw new Error("Cannot connect to server. Please ensure the backend is running on http://localhost:4000");
    }
    throw error;
  }
}

export const sendOptimizationSetup = async ({
  bins,
  vehicles,
  startLocation,
}) => {
  try {
    // ✅ GUARDS (VERY IMPORTANT)
    if (!startLocation) {
      throw new Error("Start location is not selected");
    }

    if (!bins || bins.length === 0) {
      throw new Error("No bins available for optimization");
    }

    if (!vehicles || vehicles.length === 0) {
      throw new Error("No vehicles available for optimization");
    }

    const city_id = bins[0].city_id;

    const payload = {
      bins: bins.map((bin) => ({
        city_id: bin.city_id,
        bin_id: bin.id,
        latitude: bin.lat,
        longitude: bin.lng,
        capacity: 100,
        fill_percentage: bin.fill,
      })),
      vehicles: vehicles.map((vehicle, idx) => ({
        city_id: city_id,
        vehicle_license: generateVehicleLicense(city_id, idx + 1),
        load_capacity: vehicle.capacity,
        latitude: startLocation.lat,
        longitude: startLocation.lng,
        current_load: 0,
        assigned_bins: [],
        status: "available",
      })),
    };

    const response = await fetch(`${BASE_URL}/api/optimize/setup`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      // Use backend error message if available
      const errorMessage = data.error || data.message || "Optimization setup failed";
      throw new Error(errorMessage);
    }

    return data;
  } catch (error) {
    console.error("Error sending optimization setup:", error.message);
    // Re-throw with a more user-friendly message if it's a network error
    if (error.message === "Failed to fetch" || error.name === "TypeError") {
      throw new Error("Cannot connect to server. Please ensure the backend is running on http://localhost:4000");
    }
    throw error;
  }
};

export const fetchBinById = async (binId) => {
  try {
    const response = await fetch(`${BASE_URL}/api/bins/id/${binId}`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      const errorMessage = data.error || data.message || `Failed to fetch bin ${binId}`;
      throw new Error(errorMessage);
    }
    
    console.log("Response from fetchBinById:", data);
    return data;
  } catch (error) {
    console.error(`Error fetching bin ${binId}:`, error);
    // Re-throw with a more user-friendly message if it's a network error
    if (error.message === "Failed to fetch" || error.name === "TypeError") {
      throw new Error("Cannot connect to server. Please ensure the backend is running on http://localhost:4000");
    }
    throw error;
  }
};
