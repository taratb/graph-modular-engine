import unittest

from graph_api.graph import Graph
from graph_core.plugin_service import PluginService

class TestPluginCommunication(unittest.TestCase):

    def setUp(self):
        self.service = PluginService()
        self.service.load_plugins("graph_modular_engine.data_sources")
        self.service.load_plugins("graph_modular_engine.visualizers")

    def test_plugin_communication(self):
        graph = self.service.load_graph("stub-source")

        self.assertIsInstance(graph,Graph)
        self.assertEqual(len(graph.get_nodes()),1)

        html = self.service.render_graph("stub-visualizer",graph)

        self.assertEqual(html,"<div>Nodes: 1</div>")

    def test_missing_plugin(self):
        with self.assertRaises(LookupError):
            self.service.load_graph("unknown-source")
if __name__ == "__main__":
    unittest.main()