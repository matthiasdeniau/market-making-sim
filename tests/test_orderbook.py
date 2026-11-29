from collections import deque

from mmsim.orderbook import Order, OrderBook


def test_carnet_vide():
    ob = OrderBook()
    assert ob.best_bid() is None
    assert ob.best_ask() is None
    assert ob.mid_price() is None
    assert ob.spread() is None


def test_meilleurs_prix():
    ob = OrderBook()
    ob.bids[9980] = deque([Order(1, "buy", 9980, 10, 0)])
    ob.bids[9990] = deque([Order(2, "buy", 9990, 5, 1)])
    ob.asks[10010] = deque([Order(3, "sell", 10010, 3, 2)])
    ob.asks[10020] = deque([Order(4, "sell", 10020, 4, 3)])

    assert ob.best_bid() == 9990
    assert ob.best_ask() == 10010
    assert ob.spread() == 20
    assert ob.mid_price() == 10000


def test_ordre_limite_reste_dans_le_carnet():
    ob = OrderBook()
    ob.add_limit_order(1, "buy", 9990, 5)
    assert ob.best_bid() == 9990


def test_execution_simple():
    ob = OrderBook()
    ob.add_limit_order(1, "sell", 10010, 5)
    trades = ob.add_limit_order(2, "buy", 10010, 5)
    assert len(trades) == 1
    assert trades[0].price == 10010
    assert trades[0].quantity == 5
    assert ob.best_ask() is None


def test_execution_partielle():
    ob = OrderBook()
    ob.add_limit_order(1, "sell", 10010, 3)
    ob.add_limit_order(2, "buy", 10010, 5)
    assert ob.best_ask() is None
    assert ob.best_bid() == 10010
    assert ob.orders[2].quantity == 2


def test_prix_du_trade_est_celui_de_l_ordre_present():
    ob = OrderBook()
    ob.add_limit_order(1, "sell", 10010, 5)
    trades = ob.add_limit_order(2, "buy", 10050, 5)
    assert trades[0].price == 10010


def test_vente_traverse_plusieurs_niveaux():
    ob = OrderBook()
    ob.add_limit_order(1, "buy", 9990, 2)
    ob.add_limit_order(2, "buy", 9980, 2)
    trades = ob.add_limit_order(3, "sell", 9980, 3)
    assert [(t.price, t.quantity) for t in trades] == [(9990, 2), (9980, 1)]
    assert ob.best_bid() == 9980
