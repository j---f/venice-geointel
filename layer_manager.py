"""Layer manager for Venice GeoIntel QGIS plugin."""

from qgis.core import (
    QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY,
    QgsField, QgsProject, QgsLayerTreeGroup,
    QgsWkbTypes, QgsCoordinateReferenceSystem
)
from qgis.PyQt.QtCore import QVariant
import math


class LayerManager:
    """Manages QGIS layers for the Venice GeoIntel plugin."""
    
    def __init__(self):
        self.project = QgsProject.instance()
        self.group_name = "Venice GeoIntel"
    
    def create_satellite_point_layer(self, positions):
        """Create satellite point layer from positions data."""
        if not positions:
            return None
        
        # Create layer with fields
        layer = QgsVectorLayer("Point?crs=epsg:4326", "Satellites", "memory")
        provider = layer.dataProvider()
        
        # Add fields
        fields = [
            QgsField("name", QVariant.String),
            QgsField("lat", QVariant.Double),
            QgsField("lon", QVariant.Double),
            QgsField("alt", QVariant.Double),
            QgsField("timestamp", QVariant.String)
        ]
        
        provider.addAttributes(fields)
        layer.updateFields()
        
        # Add features
        features = []
        for pos in positions:
            if isinstance(pos, dict):
                feature = QgsFeature()
                
                # Get coordinates
                lat = pos.get("lat", pos.get("latitude", 0))
                lon = pos.get("lon", pos.get("longitude", 0))
                alt = pos.get("alt", pos.get("altitude", 0))
                name = pos.get("name", pos.get("satellite", "Unknown"))
                timestamp = pos.get("timestamp", pos.get("time", ""))
                
                # Create point geometry
                geom = QgsGeometry.fromPointXY(QgsPointXY(lon, lat))
                feature.setGeometry(geom)
                
                # Set attributes
                attrs = [name, lat, lon, alt, str(timestamp)]
                feature.setAttributes(attrs)
                features.append(feature)
        
        if features:
            provider.addFeatures(features)
        
        return layer
    
    def create_earthquake_layer(self, quakes):
        """Create earthquake point layer from earthquake data."""
        if not quakes or "features" not in quakes:
            return None
        
        # Create layer with fields
        layer = QgsVectorLayer("Point?crs=epsg:4326", "Earthquakes", "memory")
        
        # Add fields
        fields = [
            QgsField("place", QVariant.String),
            QgsField("mag", QVariant.Double),
            QgsField("depth", QVariant.Double),
            QgsField("time", QVariant.String),
            QgsField("url", QVariant.String)
        ]
        
        provider = layer.dataProvider()
        provider.addAttributes(fields)
        layer.updateFields()
        
        # Add features
        features = []
        for feature in quakes.get("features", []):
            props = feature.get("properties", {})
            geom = feature.get("geometry", {})
            
            place = props.get("place", "")
            mag = props.get("mag", 0)
            depth = props.get("depth", 0)
            time = props.get("time", "")
            url = props.get("url", "")
            
            # Get coordinates from geometry
            coords = geom.get("coordinates", [0, 0, 0])
            lon = coords[0] if len(coords) > 0 else 0
            lat = coords[1] if len(coords) > 1 else 0
            
            # Create point geometry
            qgs_geom = QgsGeometry.fromPointXY(QgsPointXY(lon, lat))
            
            qgs_feature = QgsFeature()
            qgs_feature.setGeometry(qgs_geom)
            qgs_feature.setAttributes([place, mag, depth, str(time), url])
            features.append(qgs_feature)
        
        if features:
            provider.addFeatures(features)
        
        return layer
    
    def create_volcano_layer(self, alerts):
        """Create volcano alert layer from alert data."""
        if not alerts:
            return None
        
        # Create layer with fields
        layer = QgsVectorLayer("Point?crs=epsg:4326", "Volcanoes", "memory")
        
        # Add fields
        fields = [
            QgsField("title", QVariant.String),
            QgsField("alert_level", QVariant.String),
            QgsField("lat", QVariant.Double),
            QgsField("lon", QVariant.Double)
        ]
        
        provider = layer.dataProvider()
        provider.addAttributes(fields)
        layer.updateFields()
        
        # Add features
        features = []
        
        # Handle different alert formats
        if isinstance(alerts, dict):
            # Handle dict format with coordinates
            if "features" in alerts:
                for feature in alerts["features"]:
                    props = feature.get("properties", {})
                    geom = feature.get("geometry", {})
                    coords = geom.get("coordinates", [0, 0, 0])
                    
                    qgs_feature = QgsFeature()
                    qgs_geom = QgsGeometry.fromPointXY(QgsPointXY(coords[0], coords[1]))
                    qgs_feature.setGeometry(qgs_geom)
                    qgs_feature.setAttributes([
                        props.get("title", ""),
                        props.get("alert_level", ""),
                        coords[1],
                        coords[0]
                    ])
                    features.append(qgs_feature)
        
        if features:
            provider.addFeatures(features)
        
        return layer
    
    def add_layer(self, layer, group_name="Venice GeoIntel"):
        """Add layer to project under specified group."""
        if not layer:
            return False
        
        # Find or create group
        root = self.project.layerTreeRoot()
        group = root.findGroup(group_name)
        
        if not group:
            group = root.addGroup(group_name)
        
        # Add layer to group
        self.project.addMapLayer(layer, False)
        group.addLayer(layer)
        
        return True
    
    def clear_group(self, group_name="Venice GeoIntel"):
        """Remove all layers in the specified group."""
        root = self.project.layerTreeRoot()
        group = root.findGroup(group_name)
        
        if group:
            # Remove all layers in group
            for layer_node in group.children():
                if hasattr(layer_node, 'layer'):
                    self.project.removeMapLayer(layer_node.layer())
            
            # Remove the group itself
            root.removeChildNode(group)
    
    def clear_all_layers(self):
        """Remove all Venice GeoIntel layers."""
        self.clear_group("Venice GeoIntel")
