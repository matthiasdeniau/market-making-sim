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


def test_ordre_marche_traverse_plusieurs_niveaux():
    ob = OrderBook()
    ob.add_limit_order(1, "sell", 10010, 2)
    ob.add_limit_order(2, "sell", 10020, 2)
    trades = ob.add_market_order(3, "buy", 3)
    assert [(t.price, t.quantity) for t in trades] == [(10010, 2), (10020, 1)]
    assert ob.best_ask() == 10020
    assert ob.orders[2].quantity == 1


def test_ordre_marche_carnet_vide():
    ob = OrderBook()
    trades = ob.add_market_order(1, "buy", 5)
    assert trades == []
    assert ob.best_bid() is None  # le reliquat n'est pas placé


def test_priorite_temps():
    ob = OrderBook()
    ob.add_limit_order(1, "sell", 10010, 5)
    ob.add_limit_order(2, "sell", 10010, 5)
    trades = ob.add_market_order(3, "buy", 5)
    assert trades[0].sell_id == 1  # premier arrivé, premier servi


def test_annulation():
    ob = OrderBook()
    ob.add_limit_order(1, "buy", 9990, 5)
    assert ob.cancel(1) is True
    assert ob.best_bid() is None  # le niveau de prix a disparu
    assert ob.cancel(1) is False  # déjà annulé


def test_ordre_annule_pas_execute():
    ob = OrderBook()
    ob.add_limit_order(1, "sell", 10010, 5)
    ob.add_limit_order(2, "sell", 10010, 5)
    ob.cancel(1)
    trades = ob.add_market_order(3, "buy", 5)
    assert trades[0].sell_id == 2
