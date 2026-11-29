from collections import deque
from dataclasses import dataclass


@dataclass
class Order:
    id: int
    side: str  # "buy" ou "sell"
    price: int  # en ticks (ex : 9990 = 99,90 €)
    quantity: int  # quantité restante
    timestamp: int


@dataclass
class Trade:
    price: int
    quantity: int
    buy_id: int
    sell_id: int


class OrderBook:
    def __init__(self):
        self.bids: dict[int, deque[Order]] = {}
        self.asks: dict[int, deque[Order]] = {}
        self.orders: dict[int, Order] = {}
        self.trades: list[Trade] = []
        self._clock = 0

    def best_bid(self) -> int | None:
        """Prix d'achat le plus haut, ou None si aucun acheteur."""
        if not self.bids:
            return None
        return max(self.bids)

    def best_ask(self) -> int | None:
        """Prix de vente le plus bas, ou None si aucun vendeur."""
        if not self.asks:
            return None
        return min(self.asks)

    def mid_price(self) -> float | None:
        """Milieu entre best bid et best ask, ou None si un côté est vide."""
        bid, ask = self.best_bid(), self.best_ask()
        if bid is None or ask is None:
            return None
        return (bid + ask) / 2

    def spread(self) -> int | None:
        """Écart entre best ask et best bid, ou None si un côté est vide."""
        bid, ask = self.best_bid(), self.best_ask()
        if bid is None or ask is None:
            return None
        return ask - bid

    def add_limit_order(
        self, order_id: int, side: str, price: int, quantity: int
    ) -> list[Trade]:
        """Exécute ce qui croise, puis place le reliquat dans le carnet."""
        order = Order(order_id, side, price, quantity, self._clock)
        self._clock += 1

        trades = self._match(order, price)

        if order.quantity > 0:
            book = self.bids if side == "buy" else self.asks
            if price not in book:
                book[price] = deque()
            book[price].append(order)
            self.orders[order_id] = order

        return trades

    def add_market_order(self, order_id: int, side: str, quantity: int) -> list[Trade]:
        """Exécute immédiatement au meilleur prix disponible.

        La quantité non exécutée (carnet vide en face) est abandonnée :
        un ordre au marché ne reste jamais dans le carnet.
        """
        order = Order(order_id, side, 0, quantity, self._clock)
        self._clock += 1
        limit = float("inf") if side == "buy" else float("-inf")
        return self._match(order, limit)

    def cancel(self, order_id: int) -> bool:
        """Retire un ordre du carnet. Renvoie False s'il n'existe pas (ou plus)."""
        order = self.orders.pop(order_id, None)
        if order is None:
            return False
        book = self.bids if order.side == "buy" else self.asks
        queue = book[order.price]
        queue.remove(order)
        if not queue:
            del book[order.price]
        return True

    def _match(self, order: Order, limit_price) -> list[Trade]:
        """Exécute `order` contre le côté opposé tant que les prix croisent."""
        new_trades = []
        opposite = self.asks if order.side == "buy" else self.bids

        while order.quantity > 0 and opposite:
            if order.side == "buy":
                best_price = self.best_ask()
                if best_price > limit_price:
                    break
            else:
                best_price = self.best_bid()
                if best_price < limit_price:
                    break

            queue = opposite[best_price]
            resting = queue[0]

            qty = min(order.quantity, resting.quantity)

            if order.side == "buy":
                trade = Trade(best_price, qty, buy_id=order.id, sell_id=resting.id)
            else:
                trade = Trade(best_price, qty, buy_id=resting.id, sell_id=order.id)
            new_trades.append(trade)
            self.trades.append(trade)

            order.quantity -= qty
            resting.quantity -= qty

            if resting.quantity == 0:
                queue.popleft()
                del self.orders[resting.id]

            if not queue:
                del opposite[best_price]

        return new_trades
