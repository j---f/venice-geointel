def classFactory(iface):
    from .venice_geointel import VeniceGeoIntelPlugin
    return VeniceGeoIntelPlugin(iface)
