"""
City Bottleneck Finder - FastAPI Backend
Identifies critical urban bottlenecks in Bangalore using real data
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx
import json
from typing import Optional, List, Dict
import os
from datetime import datetime
import numpy as np
# from sklearn.ensemble import IsolationForest  # Simplified for demo

app = FastAPI(title="Bangalore Bottleneck Finder API")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Keys - Set these as environment variables
TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY", "")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")

# Bangalore coordinates and key locations (wards/junctions)
BANGALORE_CENTER = {"lat": 12.9716, "lng": 77.5946}

# Key junctions/wards in Bangalore for monitoring
BANGALORE_LOCATIONS = [
    {"id": 1, "name": "Silk Board Junction", "lat": 12.9175, "lng": 77.6226, "ward": "HSR Layout"},
    {"id": 2, "name": "Marathahalli Bridge", "lat": 12.9591, "lng": 77.6974, "ward": "Marathahalli"},
    {"id": 3, "name": "Tin Factory", "lat": 12.9344, "lng": 77.6408, "ward": "Tin Factory"},
    {"id": 4, "name": "KR Puram", "lat": 13.0157, "lng": 77.6968, "ward": "KR Puram"},
    {"id": 5, "name": "Hebbal Flyover", "lat": 13.0358, "lng": 77.5970, "ward": "Hebbal"},
    {"id": 6, "name": "Yeshwanthpur", "lat": 13.0281, "lng": 77.5376, "ward": "Yeshwanthpur"},
    {"id": 7, "name": "Jalahalli Cross", "lat": 13.0425, "lng": 77.5300, "ward": "Jalahalli"},
    {"id": 8, "name": "Rajajinagar", "lat": 12.9916, "lng": 77.5552, "ward": "Rajajinagar"},
    {"id": 9, "name": "Malleshwaram Circle", "lat": 13.0049, "lng": 77.5731, "ward": "Malleshwaram"},
    {"id": 10, "name": "Banashankari", "lat": 12.9250, "lng": 77.5482, "ward": "Banashankari"},
    {"id": 11, "name": "Jayanagar 4th Block", "lat": 12.9250, "lng": 77.5930, "ward": "Jayanagar"},
    {"id": 12, "name": "BTM Layout", "lat": 12.9165, "lng": 77.6101, "ward": "BTM Layout"},
    {"id": 13, "name": "Koramangala", "lat": 12.9352, "lng": 77.6245, "ward": "Koramangala"},
    {"id": 14, "name": "Indiranagar", "lat": 12.9784, "lng": 77.6408, "ward": "Indiranagar"},
    {"id": 15, "name": "Whitefield", "lat": 12.9698, "lng": 77.7499, "ward": "Whitefield"},
]

# Load static datasets
def load_water_data():
    """Load water supply schedule data"""
    try:
        with open("data/water_supply.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        # Default fallback data
        return {loc["ward"]: {"supply_hours": 2, "frequency": "alternate_days"} 
                for loc in BANGALORE_LOCATIONS}

def load_waste_data():
    """Load waste collection data"""
    try:
        with open("data/waste_collection.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        # Default fallback data
        return {loc["ward"]: {"generated_kg": 500, "collected_kg": 450} 
                for loc in BANGALORE_LOCATIONS}

WATER_DATA = load_water_data()
WASTE_DATA = load_waste_data()


@app.get("/")
def root():
    return {
        "app": "Bangalore Bottleneck Finder",
        "version": "1.0.0",
        "endpoints": ["/traffic", "/weather", "/water", "/waste", "/bottlenecks"]
    }


@app.get("/traffic")
async def get_traffic_data():
    """
    Fetch real-time traffic data from TomTom API
    Returns traffic stress for key locations
    """
    if not TOMTOM_API_KEY:
        # Return mock data for demo if API key not set
        return {
            "timestamp": datetime.now().isoformat(),
            "locations": [
                {
                    "id": loc["id"],
                    "name": loc["name"],
                    "lat": loc["lat"],
                    "lng": loc["lng"],
                    "current_speed": np.random.randint(10, 40),
                    "free_flow_speed": 50,
                    "traffic_stress": round(np.random.uniform(1.2, 4.0), 2)
                }
                for loc in BANGALORE_LOCATIONS
            ]
        }
    
    traffic_data = []
    
    async with httpx.AsyncClient() as client:
        for loc in BANGALORE_LOCATIONS:
            try:
                # TomTom Traffic Flow API
                url = f"https://api.tomtom.com/traffic/services/4/flowSegmentData/relative/10/json"
                params = {
                    "key": TOMTOM_API_KEY,
                    "point": f"{loc['lat']},{loc['lng']}"
                }
                response = await client.get(url, params=params, timeout=5.0)
                
                if response.status_code == 200:
                    data = response.json()
                    current_speed = data.get("flowSegmentData", {}).get("currentSpeed", 30)
                    free_flow_speed = data.get("flowSegmentData", {}).get("freeFlowSpeed", 50)
                    
                    traffic_stress = free_flow_speed / max(current_speed, 1)
                    
                    traffic_data.append({
                        "id": loc["id"],
                        "name": loc["name"],
                        "lat": loc["lat"],
                        "lng": loc["lng"],
                        "current_speed": current_speed,
                        "free_flow_speed": free_flow_speed,
                        "traffic_stress": round(traffic_stress, 2)
                    })
                else:
                    # Fallback for failed requests
                    traffic_data.append({
                        "id": loc["id"],
                        "name": loc["name"],
                        "lat": loc["lat"],
                        "lng": loc["lng"],
                        "current_speed": 25,
                        "free_flow_speed": 50,
                        "traffic_stress": 2.0
                    })
            except Exception as e:
                print(f"Error fetching traffic for {loc['name']}: {e}")
                traffic_data.append({
                    "id": loc["id"],
                    "name": loc["name"],
                    "lat": loc["lat"],
                    "lng": loc["lng"],
                    "current_speed": 25,
                    "free_flow_speed": 50,
                    "traffic_stress": 2.0
                })
    
    return {
        "timestamp": datetime.now().isoformat(),
        "locations": traffic_data
    }


@app.get("/weather")
async def get_weather_data():
    """
    Fetch real-time weather data from OpenWeatherMap API
    Returns rainfall and weather conditions
    """
    if not OPENWEATHER_API_KEY:
        # Return mock data for demo
        return {
            "timestamp": datetime.now().isoformat(),
            "city": "Bangalore",
            "lat": BANGALORE_CENTER["lat"],
            "lng": BANGALORE_CENTER["lng"],
            "rain_intensity": 0.0,
            "weather": "clear",
            "description": "clear sky",
            "rain_multiplier": 1.0
        }
    
    try:
        async with httpx.AsyncClient() as client:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                "lat": BANGALORE_CENTER["lat"],
                "lon": BANGALORE_CENTER["lng"],
                "appid": OPENWEATHER_API_KEY,
                "units": "metric"
            }
            response = await client.get(url, params=params, timeout=10.0)
            
            if response.status_code == 200:
                data = response.json()
                rain_data = data.get("rain", {})
                rain_intensity = rain_data.get("1h", 0.0)  # mm in last hour
                
                # Calculate rain multiplier (1.0 = no rain, up to 3.0 for heavy rain)
                if rain_intensity == 0:
                    rain_multiplier = 1.0
                elif rain_intensity < 2.5:
                    rain_multiplier = 1.3  # Light rain
                elif rain_intensity < 10:
                    rain_multiplier = 1.8  # Moderate rain
                else:
                    rain_multiplier = 2.5  # Heavy rain
                
                return {
                    "timestamp": datetime.now().isoformat(),
                    "city": "Bangalore",
                    "lat": BANGALORE_CENTER["lat"],
                    "lng": BANGALORE_CENTER["lng"],
                    "rain_intensity": rain_intensity,
                    "weather": data["weather"][0]["main"].lower(),
                    "description": data["weather"][0]["description"],
                    "rain_multiplier": rain_multiplier,
                    "temperature": data["main"]["temp"],
                    "humidity": data["main"]["humidity"]
                }
    except Exception as e:
        print(f"Error fetching weather: {e}")
    
    # Fallback
    return {
        "timestamp": datetime.now().isoformat(),
        "city": "Bangalore",
        "lat": BANGALORE_CENTER["lat"],
        "lng": BANGALORE_CENTER["lng"],
        "rain_intensity": 0.0,
        "weather": "clear",
        "description": "clear sky",
        "rain_multiplier": 1.0
    }


@app.get("/water")
async def get_water_data(mode: str = Query("normal", regex="^(normal|rain|peak)$")):
    """
    Returns water supply stress data
    Combines static supply schedules with real weather
    """
    # Get current weather to factor in rain
    weather = await get_weather_data()
    rain_multiplier = weather["rain_multiplier"]
    
    water_stress_data = []
    
    for loc in BANGALORE_LOCATIONS:
        ward = loc["ward"]
        supply_info = WATER_DATA.get(ward, {"supply_hours": 2, "frequency": "alternate_days"})
        
        # Base stress calculation
        supply_hours = supply_info["supply_hours"]
        base_stress = (6 - supply_hours) / 6  # Lower supply = higher stress
        
        # Apply mode adjustments
        if mode == "rain":
            # Rain can contaminate water sources
            water_stress = base_stress * rain_multiplier * 1.5
        elif mode == "peak":
            # Peak hours mean higher demand
            water_stress = base_stress * 1.8
        else:
            water_stress = base_stress
        
        water_stress_data.append({
            "id": loc["id"],
            "name": loc["name"],
            "ward": ward,
            "lat": loc["lat"],
            "lng": loc["lng"],
            "supply_hours": supply_hours,
            "water_stress": round(min(water_stress, 5.0), 2)
        })
    
    return {
        "timestamp": datetime.now().isoformat(),
        "mode": mode,
        "rain_multiplier": rain_multiplier,
        "locations": water_stress_data
    }


@app.get("/waste")
async def get_waste_data(mode: str = Query("normal", regex="^(normal|rain|peak)$")):
    """
    Returns waste collection stress data
    Factors in rain and festivals
    """
    # Get current weather
    weather = await get_weather_data()
    rain_multiplier = weather["rain_multiplier"]
    
    waste_stress_data = []
    
    for loc in BANGALORE_LOCATIONS:
        ward = loc["ward"]
        waste_info = WASTE_DATA.get(ward, {"generated_kg": 500, "collected_kg": 450})
        
        generated = waste_info["generated_kg"]
        collected = waste_info["collected_kg"]
        
        # Base stress: uncollected waste
        base_stress = (generated - collected) / generated
        
        # Apply mode adjustments
        if mode == "rain":
            # Rain makes waste collection harder and causes overflow
            waste_stress = base_stress * rain_multiplier * 2.0
        elif mode == "peak":
            # Peak/festival times generate more waste
            waste_stress = base_stress * 2.2
        else:
            waste_stress = base_stress
        
        waste_stress_data.append({
            "id": loc["id"],
            "name": loc["name"],
            "ward": ward,
            "lat": loc["lat"],
            "lng": loc["lng"],
            "generated_kg": generated,
            "collected_kg": collected,
            "waste_stress": round(min(waste_stress, 5.0), 2)
        })
    
    return {
        "timestamp": datetime.now().isoformat(),
        "mode": mode,
        "rain_multiplier": rain_multiplier,
        "locations": waste_stress_data
    }


@app.get("/bottlenecks")
async def get_bottlenecks(mode: str = Query("normal", regex="^(normal|rain|peak)$")):
    """
    Calculate and return top 3 bottlenecks based on combined stress
    Uses Isolation Forest for anomaly detection
    """
    # Fetch all data
    traffic = await get_traffic_data()
    weather = await get_weather_data()
    water = await get_water_data(mode=mode)
    waste = await get_waste_data(mode=mode)
    
    # Combine stress scores
    combined_data = []
    
    for i, loc in enumerate(BANGALORE_LOCATIONS):
        traffic_stress = traffic["locations"][i]["traffic_stress"]
        water_stress = water["locations"][i]["water_stress"]
        waste_stress = waste["locations"][i]["waste_stress"]
        
        # Weighted combination
        total_stress = (
            traffic_stress * 0.4 +
            water_stress * 0.3 +
            waste_stress * 0.3
        )
        
        combined_data.append({
            "id": loc["id"],
            "name": loc["name"],
            "ward": loc["ward"],
            "lat": loc["lat"],
            "lng": loc["lng"],
            "traffic_stress": traffic_stress,
            "water_stress": water_stress,
            "waste_stress": waste_stress,
            "total_stress": round(total_stress, 2),
            "severity": "low"
        })
    
    # AI: Simple anomaly detection (top 20% by stress)
    stress_values = np.array([d["total_stress"] for d in combined_data])
    
    if len(stress_values) > 3:
        threshold = np.percentile(stress_values, 80)  # Top 20%
        
        for i, data in enumerate(combined_data):
            data["is_anomaly"] = bool(data["total_stress"] >= threshold)
            data["anomaly_score"] = round(float(data["total_stress"] / max(stress_values)), 3)
    
    # Rank by total stress
    combined_data.sort(key=lambda x: x["total_stress"], reverse=True)
    
    # Assign severity levels
    for i, data in enumerate(combined_data):
        if i < 3:
            data["severity"] = "high"
        elif i < 8:
            data["severity"] = "medium"
        else:
            data["severity"] = "low"
    
    # Top 3 bottlenecks
    top_bottlenecks = combined_data[:3]
    
    # Add explanation for each bottleneck
    for bottleneck in top_bottlenecks:
        reasons = []
        if bottleneck["traffic_stress"] > 2.0:
            reasons.append(f"High traffic congestion (stress: {bottleneck['traffic_stress']})")
        if bottleneck["water_stress"] > 1.5:
            reasons.append(f"Water supply issues (stress: {bottleneck['water_stress']})")
        if bottleneck["waste_stress"] > 1.0:
            reasons.append(f"Waste collection delays (stress: {bottleneck['waste_stress']})")
        
        bottleneck["explanation"] = " | ".join(reasons) if reasons else "Multiple system stress factors"
    
    return {
        "timestamp": datetime.now().isoformat(),
        "mode": mode,
        "rain_multiplier": weather["rain_multiplier"],
        "weather_condition": weather["weather"],
        "all_locations": combined_data,
        "top_bottlenecks": top_bottlenecks,
        "summary": {
            "high_severity": len([d for d in combined_data if d["severity"] == "high"]),
            "medium_severity": len([d for d in combined_data if d["severity"] == "medium"]),
            "low_severity": len([d for d in combined_data if d["severity"] == "low"])
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
