"""Minimale Blockchain mit eigener Coin (MyCoin)."""
import hashlib
import json
import time

COIN_NAME = "MyCoin"
DIFFICULTY = 4
MINING_REWARD = 50


class Block:
    def __init__(self, index, transactions, previous_hash, timestamp=None):
        self.index = index
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.timestamp = timestamp or time.time()
        self.nonce = 0
        self.hash = self.compute_hash()

    def compute_hash(self):
        data = json.dumps(
            [self.index, self.transactions, self.previous_hash, self.timestamp, self.nonce],
            sort_keys=True,
        )
        return hashlib.sha256(data.encode()).hexdigest()

    def mine(self, difficulty=DIFFICULTY):
        while not self.hash.startswith("0" * difficulty):
            self.nonce += 1
            self.hash = self.compute_hash()


class Blockchain:
    def __init__(self):
        genesis = Block(0, [], "0", timestamp=0)
        genesis.mine()
        self.chain = [genesis]
        self.pending = []

    def balance(self, address):
        total = 0
        for block in self.chain:
            for tx in block.transactions:
                if tx["to"] == address:
                    total += tx["amount"]
                if tx["from"] == address:
                    total -= tx["amount"]
        return total

    def add_transaction(self, sender, to, amount):
        if amount <= 0:
            raise ValueError("Betrag muss positiv sein")
        pending_out = sum(t["amount"] for t in self.pending if t["from"] == sender)
        if sender != "network" and self.balance(sender) - pending_out < amount:
            raise ValueError("Nicht genug Guthaben")
        self.pending.append({"from": sender, "to": to, "amount": amount})

    def mine_pending(self, miner):
        txs = self.pending + [{"from": "network", "to": miner, "amount": MINING_REWARD}]
        block = Block(len(self.chain), txs, self.chain[-1].hash)
        block.mine()
        self.chain.append(block)
        self.pending = []
        return block

    def is_valid(self):
        for prev, cur in zip(self.chain, self.chain[1:]):
            if cur.hash != cur.compute_hash() or cur.previous_hash != prev.hash:
                return False
            if not cur.hash.startswith("0" * DIFFICULTY):
                return False
        return True


if __name__ == "__main__":
    bc = Blockchain()
    bc.mine_pending("alice")
    bc.add_transaction("alice", "bob", 20)
    bc.mine_pending("alice")
    print(f"{COIN_NAME}: alice={bc.balance('alice')} bob={bc.balance('bob')} valid={bc.is_valid()}")
