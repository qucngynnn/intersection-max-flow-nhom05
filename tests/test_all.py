# Phụ trách: Nguyễn Tấn Quốc
# Vai trò: Unit test kiểm chứng tự động
import unittest
from src.datasets import build_custom_expanded_scenario, build_network_from_scenario
from src.solver import MaxFlowSolver
from src.checker import FlowChecker


class TestHangXanhMaxFlow(unittest.TestCase):

    def test_graph_dimensions_meet_requirements(self):
        net = build_network_from_scenario("hien_trang")
        self.assertGreaterEqual(net.num_vertices, 20)
        self.assertGreaterEqual(net.num_edges, 40)
        self.assertEqual(net.num_vertices, 22)
        self.assertEqual(net.num_edges, 44)

    def test_scenario_0_hien_trang(self):
        net = build_network_from_scenario("hien_trang")
        res_bfs = MaxFlowSolver.solve_edmonds_karp(net)
        res_dfs = MaxFlowSolver.solve_ford_fulkerson_dfs(net)

        self.assertEqual(res_bfs.max_flow, 5500)
        self.assertTrue(FlowChecker.cross_compare(res_bfs, res_dfs))
        report = FlowChecker.verify(net, res_bfs)
        self.assertTrue(report.is_valid, msg=f"Lỗi kiểm định: {report.errors}")
        self.assertEqual({e.edge_id for e in res_bfs.min_cut_edges}, {"E41", "E42", "E43", "E44"})

    def test_scenario_1_and_2_improvements(self):
        for sc in ("cai_tao_1", "cai_tao_2"):
            net = build_network_from_scenario(sc)
            res = MaxFlowSolver.solve_edmonds_karp(net)
            self.assertEqual(res.max_flow, 8050)
            self.assertTrue(FlowChecker.verify(net, res).is_valid)

    def test_custom_expanded_scenario(self):
        net_exp = build_custom_expanded_scenario("cai_tao_2", extra_lane_boost=300)
        res_bfs = MaxFlowSolver.solve_edmonds_karp(net_exp)
        res_dfs = MaxFlowSolver.solve_ford_fulkerson_dfs(net_exp)
        self.assertEqual(res_bfs.max_flow, 8100)
        self.assertTrue(FlowChecker.cross_compare(res_bfs, res_dfs))
        self.assertTrue(FlowChecker.verify(net_exp, res_bfs).is_valid)


if __name__ == "__main__":
    unittest.main(verbosity=2)