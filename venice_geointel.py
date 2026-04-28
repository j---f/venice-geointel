"""Main Venice GeoIntel QGIS plugin module."""

from qgis.PyQt.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QCheckBox, QLineEdit, QTabWidget, QGroupBox, QFormLayout,
    QMessageBox, QApplication, QFrame
)
from qgis.PyQt.QtCore import Qt, QThread, pyqtSignal, QSettings, QTimer
from qgis.PyQt.QtGui import QColor
from qgis.core import QgsProject

import json
import os
import sys
from datetime import datetime
import math

# Import our modules
from .api_clients import NasaApiClient, N2yoApiClient, UsgsApiClient, GoogleMapsApiClient
from .layer_manager import LayerManager


class VeniceGeoIntelWorker(QThread):
    """Worker thread for async data fetching."""
    
    data_ready = pyqtSignal(object)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.function = None
        self.args = ()
        self.kwargs = {}
    
    def set_function(self, func, *args, **kwargs):
        """Set the function to execute."""
        self.function = func
        self.args = args
        self.kwargs = kwargs
    
    def run(self):
        """Execute the function and emit results."""
        if self.function is None:
            self.error_occurred.emit("No function set")
            return
        
        try:
            result = self.function(*self.args, **self.kwargs)
            self.data_ready.emit(result)
        except Exception as e:
            self.error_occurred.emit(str(e))


class VeniceGeoIntelPlugin:
    """Main Venice GeoIntel QGIS plugin class."""
    
    def __init__(self, iface):
        """Initialize the plugin."""
        self.iface = iface
        self.layer_manager = LayerManager()
        self.settings = QSettings()
        
        # API clients
        self.nasa_client = None
        self.n2yo_client = None
        self.usgs_client = None
        self.google_maps_client = None
        
        # Timers
        self.timers = {}
        
        # Worker thread
        self.worker = VeniceGeoIntelWorker()
        self.worker.data_ready.connect(self._on_worker_data_ready)
        self.worker.error_occurred.connect(self._on_worker_error)
    
    def initGui(self):
        """Initialize the plugin GUI."""
        # Create API clients
        self._init_api_clients()
        
        # Create main widget
        self.main_widget = VeniceGeoIntelMainWidget(self)
        
        # Setup timers
        self._setup_timers()
    
    def unload(self):
        """Unload the plugin."""
        # Stop timers
        for timer_name, timer in self.timers.items():
            timer.stop()
        
        # Remove dock widget
        if hasattr(self, 'main_widget') and self.main_widget:
            self.iface.removeDockWidget(self.main_widget)
            self.main_widget = None
    
    def _init_api_clients(self):
        """Initialize all API clients from settings."""
        # NASA API
        nasa_key = self.settings.value("venice_geointel/nasa_key", "o1SoZJFvwEtXz3YHl008Fu6idgaBgPZzLkVvMV1i")
        self.nasa_client = NasaApiClient(nasa_key)
        
        # N2YO API
        n2yo_key = self.settings.value("venice_geointel/n2yo_key", "C8AFSY-6LW5R7-54K6KK-5P22")
        self.n2yo_client = N2yoApiClient(n2yo_key)
        
        # USGS API (no key required)
        self.usgs_client = UsgsApiClient()
        
        # Google Maps API
        google_key = self.settings.value("venice_geointel/google_key", "AIzaSyAbBbpz3KGv39nd7ZbBMiDtY4Ld_4D-qGc")
        self.google_maps_client = GoogleMapsApiClient(google_key)
    
    def _setup_timers(self):
        """Setup automatic refresh timers."""
        # Satellite refresh (30 seconds)
        self.satellite_timer = QTimer(self)
        self.satellite_timer.timeout.connect(self.refresh_satellites)
        self.satellite_timer.setInterval(30000)  # 30 seconds
        self.timers["satellites"] = self.satellite_timer
        
        # Earthquake refresh (5 minutes)
        self.earthquake_timer = QTimer(self)
        self.earthquake_timer.timeout.connect(self.refresh_earthquakes)
        self.earthquake_timer.setInterval(300000)  # 5 minutes
        self.timers["earthquakes"] = self.earthquake_timer
        
        # Weather refresh (10 minutes)
        self.weather_timer = QTimer(self)
        self.weather_timer.timeout.connect(self.refresh_weather)
        self.weather_timer.setInterval(600000)  # 10 minutes
        self.timers["weather"] = self.weather_timer
        
        # NASA APOD refresh (1 hour)
        self.nasa_timer = QTimer(self)
        self.nasa_timer.timeout.connect(self.refresh_nasa_apod)
        self.nasa_timer.setInterval(3600000)  # 1 hour
        self.timers["nasa"] = self.nasa_timer
    
    def refresh_satellites(self):
        """Refresh satellite data."""
        worker = VeniceGeoIntelWorker()
        worker.data_ready.connect(self._on_worker_data_ready)
        worker.error_occurred.connect(self._on_worker_error)
        
        def fetch_positions():
            return self.n2yo_client.positions() if self.n2yo_client else None
        
        worker.set_function(fetch_positions)
        worker.start()
    
    def refresh_earthquakes(self):
        """Refresh earthquake data."""
        worker = VeniceGeoIntelWorker()
        worker.data_ready.connect(self._on_worker_data_ready)
        worker.error_occurred.connect(self._on_worker_error)
        
        def fetch_earthquakes():
            return self.usgs_client.earthquakes(min_mag=4.0) if self.usgs_client else None
        
        worker.set_function(fetch_earthquakes)
        worker.start()
    
    def refresh_weather(self):
        """Refresh weather data."""
        worker = VeniceGeoIntelWorker()
        worker.data_ready.connect(self._on_worker_data_ready)
        worker.error_occurred.connect(self._on_worker_error)
        
        def fetch_weather():
            return self.nasa_client.donki(type="flares") if self.nasa_client else None
        
        worker.set_function(fetch_weather)
        worker.start()
    
    def refresh_nasa_apod(self):
        """Refresh NASA APOD."""
        worker = VeniceGeoIntelWorker()
        worker.data_ready.connect(self._on_worker_data_ready)
        worker.error_occurred.connect(self._on_worker_error)
        
        def fetch_apod():
            return self.nasa_client.apod() if self.nasa_client else None
        
        worker.set_function(fetch_apod)
        worker.start()
    
    def _on_worker_data_ready(self, data):
        """Handle worker data ready signal."""
        if isinstance(data, dict) and "features" in data:
            # Earthquake data
            layer = self.layer_manager.create_earthquake_layer(data)
            if layer:
                self.layer_manager.add_layer(layer)
        elif isinstance(data, dict) and "position" in data:
            # Satellite positions
            positions = [data] if isinstance(data, dict) else data
            layer = self.layer_manager.create_satellite_point_layer([data] if isinstance(data, dict) else [data])
            if layer:
                self.layer_manager.add_layer(layer)
    
    def _on_worker_error(self, error_msg):
        """Handle worker error signal."""
        print(f"Venice GeoIntel Error: {error_msg}")
