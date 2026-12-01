# market-making-sim

Simulateur de market-making en Python : carnet d'ordres à cours limité, stratégies de cotation (naïve et Avellaneda-Stoikov) et analyse du PnL par simulation.

## Objectif

Un market maker cote en permanence un prix d'achat (bid) et un prix de vente (ask) et gagne l'écart entre les deux (le spread). Son principal risque est l'**inventaire** : s'il accumule une position, une variation de prix peut effacer ses gains.

Ce projet compare, sur des milliers de simulations, une stratégie de cotation naïve et la stratégie d'**Avellaneda-Stoikov (2008)**, qui ajuste ses prix en fonction de son inventaire pour maîtriser ce risque.

## État d'avancement

- [x] **Carnet d'ordres** : ordres limites et au marché, priorité prix/temps, exécutions partielles, annulation (12 tests)
- [ ] Marché simulé : prix stochastique, arrivée des ordres par processus de Poisson
- [ ] Market maker naïf : cotation symétrique, suivi de l'inventaire et du PnL
- [ ] Stratégie Avellaneda-Stoikov
- [ ] Backtest et analyse : PnL, Sharpe, drawdown, distribution de l'inventaire
- [ ] Calibration sur données de marché réelles

## Structure

```
src/mmsim/
└── orderbook.py      # carnet d'ordres et moteur d'appariement
tests/
└── test_orderbook.py # tests unitaires (pytest)
```

## Installation

```bash
git clone https://github.com/TON-PSEUDO/market-making-sim.git
cd market-making-sim
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -v
```

## Exemple

```python
from mmsim.orderbook import OrderBook

ob = OrderBook()
ob.add_limit_order(1, "sell", 10010, 2)   # vend 2 à 100,10
ob.add_limit_order(2, "sell", 10020, 2)   # vend 2 à 100,20
trades = ob.add_market_order(3, "buy", 3) # achète 3 au marché

for t in trades:
    print(t.price, t.quantity)  # 10010 2 puis 10020 1
print(ob.best_ask())            # 10020
```

Les prix sont exprimés en **ticks** (entiers) pour éviter les erreurs d'arrondi des nombres flottants, comme sur les vraies places de marché.

## Auteur

Matthias Deniau, élève ingénieur à CentraleSupélec.