import unittest

from shed import checks, export, money, search
from tests.helpers import member, store, tool


class Data(unittest.TestCase):
    def test_next_id(self):
        self.assertEqual(store(tools=[tool(7)]).next_id("tools", "T", 3), "T008")
        self.assertEqual(store().next_id("tools", "T", 3), "T001")

    def test_money(self):
        self.assertEqual(money.read("12.50"), 1250)
        self.assertEqual(money.plain(1250), "12.50")

    def test_find(self):
        made = store(tools=[tool(1, "Ladder"), tool(2, "Saw", notes="hangs behind the ladder")])
        self.assertEqual([t["id"] for t in search.find(made, "ladder")], ["T001", "T002"])

    def test_check(self):
        made = store(tools=[tool(1), tool(1)], members=[member(1)])
        self.assertEqual(checks.problems(made), ["tools: T001 is there twice"])

    def test_export_has_a_header(self):
        self.assertTrue(export.to_csv(store(members=[member(1)]), "members").startswith("id"))


if __name__ == "__main__":
    unittest.main()
