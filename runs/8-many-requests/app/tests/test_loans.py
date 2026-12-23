import unittest
from datetime import date

from shed import loans, overdue
from shed.errors import ShedError
from tests.helpers import TODAY, member, settings, store, tool


class Loans(unittest.TestCase):
    def setUp(self):
        self.store = store(tools=[tool(1), tool(2, retired=True), tool(3, dangerous=True)], members=[member(1), member(2, category="junior")])

    def test_out_and_back(self):
        loan, _ = loans.checkout(self.store, TODAY, "T001", "M001", settings())
        self.assertEqual(loan["start"], "2026-03-03")
        loans.take_back(self.store, date(2026, 3, 5), loan["id"], settings())
        self.assertEqual(loans.open_loans(self.store), [])
        self.assertEqual(loan["late_fee"], 0)

    def test_retired_tool_stays(self):
        with self.assertRaises(ShedError):
            loans.checkout(self.store, TODAY, "T002", "M001", settings())

    def test_tool_goes_out_once(self):
        loans.checkout(self.store, TODAY, "T001", "M001", settings())
        with self.assertRaises(ShedError):
            loans.checkout(self.store, TODAY, "T001", "M001", settings())

    def test_dangerous_not_for_juniors(self):
        with self.assertRaises(ShedError):
            loans.checkout(self.store, TODAY, "T003", "M002", settings())

    def test_overdue(self):
        loans.checkout(self.store, TODAY, "T001", "M001", settings())
        self.assertEqual(overdue.late_loans(self.store, TODAY), [])
        self.assertEqual(len(overdue.late_loans(self.store, date(2026, 6, 2))), 1)


if __name__ == "__main__":
    unittest.main()
