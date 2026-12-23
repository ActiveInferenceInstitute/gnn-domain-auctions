import unittest

from auction_study.config import FAMILIES, INSTANCES_PER_FAMILY
from auction_study.generator import (
    exact_oracle,
    generate_all,
    generate_instance,
    independent_assignment_oracle,
    split_welfare,
)


def additive_table(item_values):
    table = {0: 0}
    for mask in range(1, 8):
        table[mask] = sum(item_values[i] for i in range(3) if mask & (1 << i))
    return table


class GeneratorOracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.instances = generate_all()

    def test_instance_space_is_pinned(self):
        self.assertEqual(len(self.instances), len(FAMILIES) * INSTANCES_PER_FAMILY)
        counts = {family: 0 for family in FAMILIES}
        for instance in self.instances:
            counts[instance.family] += 1
        self.assertEqual(counts, {family: 64 for family in FAMILIES})
        self.assertEqual(self.instances[0].label, "additive-00")
        self.assertEqual(self.instances[0].seed, 1000)
        self.assertEqual(self.instances[-1].seed, 3063)

    def test_generation_is_deterministic(self):
        first = generate_instance("complements", 7)
        second = generate_instance("complements", 7)
        self.assertEqual(first.values, second.values)
        self.assertEqual(first.commitment(), second.commitment())

    def test_valuations_nonnegative_and_monotone(self):
        for instance in self.instances:
            for table in instance.values.values():
                self.assertEqual(table[0], 0)
                for mask in range(1, 8):
                    self.assertGreaterEqual(table[mask], 0)
                    for bit in range(3):
                        if mask & (1 << bit):
                            self.assertGreaterEqual(table[mask], table[mask ^ (1 << bit)])

    def test_family_properties(self):
        additive = generate_instance("additive", 0)
        for table in additive.values.values():
            self.assertEqual(table[3], table[1] + table[2])
        complements = generate_instance("complements", 0)
        for table in complements.values.values():
            self.assertGreaterEqual(table[3], table[1] + table[2])
        substitutes = generate_instance("substitutes", 0)
        for table in substitutes.values.values():
            self.assertLessEqual(table[3], table[1] + table[2])

    def test_known_additive_case(self):
        table1 = additive_table([10, 20, 30])
        table2 = additive_table([15, 10, 5])
        values = {1: table1, 2: table2}
        split, welfare = exact_oracle(values)
        self.assertEqual(split, 6)
        self.assertEqual(welfare, 65)
        independent_split, independent_welfare = independent_assignment_oracle(values)
        self.assertEqual((independent_split, independent_welfare), (6, 65))
        self.assertEqual(split_welfare(values, 6), welfare)

    def test_known_complements_case(self):
        # Bidder 2 values the whole bundle much more than its parts.
        values = {
            1: {0: 0, 1: 10, 2: 10, 4: 10, 3: 20, 5: 20, 6: 20, 7: 30},
            2: {0: 0, 1: 0, 2: 0, 4: 0, 3: 0, 5: 0, 6: 0, 7: 100},
        }
        split, welfare = exact_oracle(values)
        self.assertEqual(split, 0)
        self.assertEqual(welfare, 100)
        self.assertEqual(independent_assignment_oracle(values)[1], 100)

    def test_oracle_matches_independent_assignment_for_all_instances(self):
        for instance in self.instances:
            split, welfare = exact_oracle(instance.values)
            independent_split, independent_welfare = independent_assignment_oracle(instance.values)
            self.assertAlmostEqual(welfare, independent_welfare, places=9)
            self.assertTrue(split in range(8))
            self.assertTrue(independent_split in range(8))

    def test_oracle_tie_breaks_to_smaller_mask(self):
        # All splits tie when all values are equal for every nonempty bundle.
        table = {0: 0, **{mask: 10 for mask in range(1, 8)}}
        values = {1: table, 2: table}
        split, welfare = exact_oracle(values)
        self.assertEqual((split, welfare), (1, 20))


if __name__ == "__main__":
    unittest.main()
