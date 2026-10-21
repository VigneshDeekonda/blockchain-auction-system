
import hashlib
import json
import time


class Blockchain:
    def __init__(self):
        self.chain = []
        self.create_block(
            transactions=[],
            previous_hash="0"
        )

    def create_block(self, transactions, previous_hash):
        block = {
            "index": len(self.chain) + 1,
            "timestamp": time.time(),
            "transactions": transactions,
            "previous_hash": previous_hash,
        }

        block["hash"] = self.calculate_hash(block)
        self.chain.append(block)
        return block

    @staticmethod
    def calculate_hash(block):
        block_data = {
            key: value
            for key, value in block.items()
            if key != "hash"
        }
        encoded = json.dumps(
            block_data,
            sort_keys=True
        ).encode()

        return hashlib.sha256(encoded).hexdigest()

    def add_bid(self, bidder, amount):
        transaction = {
            "bidder": bidder,
            "amount": amount,
            "timestamp": time.time(),
        }

        previous_hash = self.chain[-1]["hash"]

        return self.create_block(
            transactions=[transaction],
            previous_hash=previous_hash
        )

    def is_valid(self):
        for i, block in enumerate(self.chain):
            if block["hash"] != self.calculate_hash(block):
                return False

            if i > 0:
                previous_block = self.chain[i - 1]

                if block["previous_hash"] != previous_block["hash"]:
                    return False

        return True
