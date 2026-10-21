
from blockchain import Blockchain


class Auction:
    def __init__(self):
        self.blockchain = Blockchain()
        self.current_highest_bid = 0
        self.highest_bidder = None
        self.bids = []
        self.auction_ended = False

    def place_bid(self, bidder, amount):
        if self.auction_ended:
            return False, "The auction has ended."

        if not bidder.strip():
            return False, "Please enter your name."

        if amount <= self.current_highest_bid:
            return False, (
                f"Your bid must be higher than "
                f"{self.current_highest_bid}."
            )

        self.current_highest_bid = amount
        self.highest_bidder = bidder.strip()

        self.bids.append({
            "bidder": self.highest_bidder,
            "amount": amount
        })

        self.blockchain.add_bid(
            self.highest_bidder,
            amount
        )

        return True, "Bid accepted and recorded on the blockchain!"

    def end_auction(self):
        self.auction_ended = True

    def get_winner(self):
        if self.highest_bidder is None:
            return None, 0

        return self.highest_bidder, self.current_highest_bid
