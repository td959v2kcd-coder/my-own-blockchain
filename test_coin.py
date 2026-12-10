import unittest

from coin import Blockchain, MINING_REWARD


class CoinTest(unittest.TestCase):
    def test_mining_reward(self):
        bc = Blockchain()
        bc.mine_pending("alice")
        self.assertEqual(bc.balance("alice"), MINING_REWARD)

    def test_transfer(self):
        bc = Blockchain()
        bc.mine_pending("alice")
        bc.add_transaction("alice", "bob", 20)
        bc.mine_pending("alice")
        self.assertEqual(bc.balance("bob"), 20)
        self.assertEqual(bc.balance("alice"), 2 * MINING_REWARD - 20)

    def test_insufficient_funds(self):
        bc = Blockchain()
        with self.assertRaises(ValueError):
            bc.add_transaction("alice", "bob", 1)

    def test_invalid_amount(self):
        bc = Blockchain()
        with self.assertRaises(ValueError):
            bc.add_transaction("network", "bob", -5)

    def test_tamper_detected(self):
        bc = Blockchain()
        bc.mine_pending("alice")
        bc.mine_pending("alice")
        self.assertTrue(bc.is_valid())
        bc.chain[1].transactions[0]["amount"] = 1000
        self.assertFalse(bc.is_valid())


if __name__ == "__main__":
    unittest.main()
