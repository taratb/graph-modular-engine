from importlib.metadata import entry_points
from graph_api.graph import Graph

class  PluginService:

    def __init__(self):
        self.plugins = {}

    def load_plugins(self,group:str):
        found_plugins = []

        for ep in entry_points(group=group):
            plugin_class = ep.load()
            plugin = plugin_class()
            found_plugins.append(plugin)

        self.plugins[group] = found_plugins

    def get_plugin(self,group:str,identifier:str):
        for plugin in self.plugins.get(group,[]):
            if plugin.identifier() == identifier:
                return plugin
        raise LookupError(f"Plugin '{identifier}' not found")

    def load_graph(self,source_id:str,**kwargs)->Graph:
        source = self.get_plugin(
            "graph_modular_engine.data_sources",source_id
        )
        return source.load(**kwargs)
    def render_graph(self,visualizer_id:str,graph:Graph)->str:
        visualizer = self.get_plugin(
            "graph_modular_engine.visualizers",visualizer_id
        )
        return visualizer.render(graph)