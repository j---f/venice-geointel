"""API client classes for Venice GeoIntel QGIS plugin."""

import requests
import json
from datetime import datetime


class NasaApiClient:
    """NASA API client for APOD, NEO, EPIC, DONKI endpoints."""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.nasa.gov"
    
    def apod(self, date=None):
        """Get APOD (Astronomical Picture of the Day)."""
        params = {"api_key": self.api_key}
        if date:
            params["date"] = date
        
        try:
            response = requests.get(f"{self.base_url}/apod", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
    
    def neo(self, date=None, lat=45.44, lon=12.32):
        """Get NEO (Near Earth Object) satellite positions."""
        params = {
            "api_key": self.api_key,
            "lat": lat,
            "lon": lon
        }
        if date:
            params["date"] = date
        
        try:
            response = requests.get(f"{self.base_url}/neo", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
    
    def epic(self, lat=45.44, lon=12.32, radius=100):
        """Get EPIC (Earthquake Prediction and Investigation) data."""
        params = {
            "api_key": self.api_key,
            "lat": lat,
            "lon": lon,
            "radius": radius
        }
        
        try:
            response = requests.get(f"{self.base_url}/epic", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
    
    def donki(self, type="flares", lat=45.44, lon=12.32):
        """Get DONKI (Space Weather) data."""
        params = {
            "api_key": self.api_key,
            "lat": lat,
            "lon": lon
        }
        
        try:
            response = requests.get(f"{self.base_url}/donki/{type}", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None


class N2yoApiClient:
    """N2YO Satellite Tracking API client."""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.n2yo.com/v1"
    
    def positions(self, id="25544", lat=45.44, lon=12.32):
        """Get ISS position."""
        params = {
            "key": self.api_key,
            "id": id
        }
        
        try:
            response = requests.get(f"{self.base_url}/position", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
    
    def above(self, category=27, lat=45.44, lon=12.32):
        """Get visible satellites above horizon."""
        params = {
            "key": self.api_key,
            "lat": lat,
            "lon": lon,
            "category": category
        }
        
        try:
            response = requests.get(f"{self.base_url}/above", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
    
    def passes(self, id="25544", lat=45.44, lon=12.32):
        """Get visible passes for satellite."""
        params = {
            "key": self.api_key,
            "id": id,
            "lat": lat,
            "lon": lon
        }
        
        try:
            response = requests.get(f"{self.base_url}/passes", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None


class UsgsApiClient:
    """USGS API client for earthquake and volcano data."""
    
    def __init__(self):
        self.base_url = "https://earthquake.usgs.gov"
    
    def earthquakes(self, min_mag=4.0):
        """Get earthquake data from GeoJSON feed."""
        url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Filter by magnitude
            filtered = [f for f in data.get("features", []) 
                       if f.get("properties", {}).get("mag", 0) >= min_mag]
            
            return {
                "type": "FeatureCollection",
                "features": filtered
            }
        except Exception:
            return None
    
    def volcanoes(self):
        """Get volcano alert data."""
        url = "https://earthquake.usgs.gov/earthquakes/volcanoes/status"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
    
    def volcano_alerts(self):
        """Get volcano alert levels."""
        url = "https://earthquake.usgs.gov/earthquakes/volcano-unrest"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None


class GoogleMapsApiClient:
    """Google Maps API client for geocoding and distance matrix."""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api"
    
    def geocode(self, address):
        """Convert address to coordinates."""
        params = {
            "address": address,
            "key": self.api_key
        }
        
        try:
            response = requests.get(f"{self.base_url}/geocation/json", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
    
    def distance_matrix(self, origins, destinations):
        """Get distance matrix between origins and destinations."""
        params = {
            "origins": "|".join(origins) if isinstance(origins, list) else origins,
            "destinations": "|".join(destinations) if isinstance(destinations, list) else destinations,
            "key": self.api_key
        }
        
        try:
            response = requests.get(f"{self.base_url}/distancematrix/json", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
    
    def reverse_geocode(self, lat, lon):
        """Convert coordinates to address."""
        params = {
            "latlng": f"{lat},{lon}",
            "key": self.api_key
        }
        
        try:
            response = requests.get(f"{self.base_url}/geocation/json", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
