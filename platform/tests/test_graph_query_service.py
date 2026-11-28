import unittest
from datetime import date

from graph_api.edge import Edge
from graph_api.graph import Graph
from graph_api.node import Node
from graph_core.graph_query_service import GraphQueryService


class TestGraphQueryService(unittest.TestCase):
    def setUp(self):
        self.graph = Graph(directed=True)
        data = [
            ("n1", "Ana Marija", 24, 8.5, date(2024, 5, 15)),
            ("n2", "Marko", 18, 7.0, date(2023, 6, 1)),
            ("n3", "Sara", 27, 9.5, date(2026, 1, 20)),
            ("n4", "Ivana", 30, 8.0, date(2022, 2, 10)),
        ]

        for node_id, name, age, score, created in data:
            node = Node(node_id)
            node.set_attribute("name", name)
            node.set_attribute("age", age)
            node.set_attribute("score", score)
            node.set_attribute("created", created)
            self.graph.add_node(node)

        for edge_id, source_id, target_id in (
            ("e1", "n1", "n2"),
            ("e2", "n2", "n3"),
            ("e3", "n3", "n4"),
            ("e4", "n3", "n1"),
        ):
            self.graph.add_edge(Edge(edge_id, source_id, target_id))

        self.service = GraphQueryService(self.graph)

    def assert_graph(self, graph, nodes, edges):
        self.assertEqual({node.get_id() for node in graph.get_nodes()}, set(nodes))
        self.assertEqual({edge.get_id() for edge in graph.get_edges()}, set(edges))

    def test_searches_attribute_values_case_insensitively(self):
        result = self.service.search("aNA")
        self.assert_graph(result, ["n1", "n4"], [])

    def test_searches_attribute_names(self):
        result = self.service.search("score")
        self.assert_graph(result, ["n1", "n2", "n3", "n4"], ["e1", "e2", "e3", "e4"])

    def test_searches_date_values(self):
        result = self.service.search("2026-01")
        self.assert_graph(result, ["n3"], [])

    def test_search_returns_subgraph_not_just_matching_nodes(self):
        result = self.service.search("a")
        self.assert_graph(result, ["n1", "n2", "n3", "n4"], ["e1", "e2", "e3", "e4"])
        result = self.service.reset()
        self.assertIs(result, self.graph)
        result = self.service.search("Sara")
        self.assert_graph(result, ["n3"], [])

    def test_filter_comparison_operators(self):
        cases = [
            ("age == 24", {"n1"}),
            ("age != 24", {"n2", "n3", "n4"}),
            ("age > 24", {"n3", "n4"}),
            ("age >= 24", {"n1", "n3", "n4"}),
            ("age < 24", {"n2"}),
            ("age <= 24", {"n1", "n2"}),
        ]
        for query, expected in cases:
            with self.subTest(query=query):
                self.service.reset()
                result = self.service.filter(query)
                self.assertEqual({n.get_id() for n in result.get_nodes()}, expected)

    def test_filter_keeps_only_edges_with_both_endpoints(self):
        result = self.service.filter("age >= 24")
        self.assert_graph(result, ["n1", "n3", "n4"], ["e3", "e4"])
        self.assertTrue(result.directed)

    def test_filter_float_values(self):
        result = self.service.filter("score > 8.5")
        self.assert_graph(result, ["n3"], [])

    def test_filter_date_values(self):
        result = self.service.filter("created >= 2024-05-15")
        self.assert_graph(result, ["n1", "n3"], ["e4"])

    def test_filter_string_values(self):
        result = self.service.filter('name == "Ana Marija"')
        self.assert_graph(result, ["n1"], [])

    def test_filter_integer_field_accepts_numeric_decimal_comparison(self):
        result = self.service.filter("age > 24.5")
        self.assert_graph(result, ["n3", "n4"], ["e3"])

    def test_successive_operations_apply_to_previous_result(self):
        self.service.filter("age >= 24")
        self.service.search("a")
        result = self.service.filter("age < 30")
        self.assert_graph(result, ["n1", "n3"], ["e4"])

    def test_reset_restores_complete_original_graph(self):
        self.service.filter("age > 24")
        self.service.search("Sara")
        result = self.service.reset()
        self.assertIs(result, self.graph)
        self.assert_graph(result, ["n1", "n2", "n3", "n4"], ["e1", "e2", "e3", "e4"])

    def test_empty_result_can_be_reset(self):
        result = self.service.filter("age > 100")
        self.assert_graph(result, [], [])
        self.assert_graph(self.service.search("name"), [], [])
        self.assert_graph(self.service.reset(), ["n1", "n2", "n3", "n4"], ["e1", "e2", "e3", "e4"])

    def test_nonexistent_attribute_returns_empty_subgraph(self):
        self.assert_graph(self.service.filter("height >= 170"), [], [])

    def test_original_graph_is_not_modified(self):
        result = self.service.filter("age >= 24")
        result.get_node("n1").set_attribute("age", 99)
        self.assertEqual(self.graph.get_node("n1").get_attributes()["age"], 24)
        self.assert_graph(self.graph, ["n1", "n2", "n3", "n4"], ["e1", "e2", "e3", "e4"])

    def test_invalid_query_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.service.search(42)
        with self.assertRaises(TypeError):
            self.service.filter(42)
        with self.assertRaises(TypeError):
            GraphQueryService("graph")

    def test_invalid_search_query_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.service.search(" ")

    def test_invalid_filter_syntax_raises_value_error(self):
        for query in ("age = 24", "age >", "age => 24", "something"):
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    self.service.filter(query)

    def test_invalid_filter_values_keep_previous_graph(self):
        previous_graph = self.service.filter("age >= 24")
        for query in ("age > unknown", "created < not-a-date", "score >= nan"):
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    self.service.filter(query)
                self.assertIs(self.service.current_graph, previous_graph)

    def test_undirected_graph_remains_undirected(self):
        graph = Graph()
        for node_id in ("n1", "n2", "n3"):
            node = Node(node_id)
            node.set_attribute("age", 20 if node_id != "n3" else 15)
            graph.add_node(node)
        graph.add_edge(Edge("e1", "n1", "n2"))
        graph.add_edge(Edge("e2", "n2", "n3"))

        result = GraphQueryService(graph).filter("age >= 20")
        self.assertFalse(result.directed)
        self.assert_graph(result, ["n1", "n2"], ["e1"])


if __name__ == "__main__":
    unittest.main()
