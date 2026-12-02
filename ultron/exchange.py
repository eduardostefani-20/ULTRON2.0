"""Conexão com a corretora: simulada (paper) ou Binance real/testnet via ccxt."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Protocol

import requests

from .config import Config

# vela = [timestamp_ms, abertura, máxima, mínima, fechamento, volume]
Vela = list


class Corretora(Protocol):
    def velas(self, par: str, timeframe: str, limite: int = 200) -> list[Vela]: ...
    def preco(self, par: str) -> float: ...
    def saldo(self, moeda: str) -> float: ...
    def comprar(self, par: str, quantidade: float) -> dict: ...
    def vender(self, par: str, quantidade: float) -> dict: ...


def _simbolo_binance(par: str) -> str:
    return par.replace("/", "")


def buscar_velas_publicas(par: str, timeframe: str, limite: int = 200) -> list[Vela]:
    """Dados públicos da Binance (não precisa de chave)."""
    r = requests.get(
        "https://api.binance.com/api/v3/klines",
        params={"symbol": _simbolo_binance(par), "interval": timeframe, "limit": limite},
        timeout=10,
    )
    r.raise_for_status()
    return [[int(k[0]), float(k[1]), float(k[2]), float(k[3]), float(k[4]), float(k[5])] for k in r.json()]


def velas_sinteticas(n: int = 500, preco_inicial: float = 500_000.0, semente: int = 42) -> list[Vela]:
    """Série de preços aleatória (passeio aleatório com tendências) para testes offline."""
    rnd = random.Random(semente)
    velas, preco, ts = [], preco_inicial, 0
    for i in range(n):
        tendencia = 0.0015 * math.sin(i / 40)
        abertura = preco
        preco = max(1.0, preco * (1 + tendencia + rnd.gauss(0, 0.006)))
        maxima = max(abertura, preco) * (1 + abs(rnd.gauss(0, 0.002)))
        minima = min(abertura, preco) * (1 - abs(rnd.gauss(0, 0.002)))
        velas.append([ts, abertura, maxima, minima, preco, rnd.uniform(1, 10)])
        ts += 15 * 60 * 1000
    return velas


@dataclass
class CorretoraSimulada:
    """Simula a Binance: preços reais (ou fornecidos), dinheiro de mentira."""

    cfg: Config
    saldos: dict = field(default_factory=dict)
    fonte_velas: list[Vela] | None = None  # se definido, usa estas velas (backtest/offline)
    _preco_atual: float | None = None

    def __post_init__(self) -> None:
        base, cotacao = self.cfg.par.split("/")
        self.saldos.setdefault(cotacao, self.cfg.orcamento_brl)
        self.saldos.setdefault(base, 0.0)

    def velas(self, par: str, timeframe: str, limite: int = 200) -> list[Vela]:
        dados = self.fonte_velas[-limite:] if self.fonte_velas else buscar_velas_publicas(par, timeframe, limite)
        self._preco_atual = dados[-1][4]
        return dados

    def preco(self, par: str) -> float:
        if self._preco_atual is None:
            self.velas(par, self.cfg.timeframe, 2)
        return self._preco_atual

    def saldo(self, moeda: str) -> float:
        return self.saldos.get(moeda, 0.0)

    def comprar(self, par: str, quantidade: float) -> dict:
        base, cotacao = par.split("/")
        preco = self.preco(par)
        custo = preco * quantidade
        if custo > self.saldos[cotacao] + 1e-9:
            raise ValueError("Saldo insuficiente na simulação")
        self.saldos[cotacao] -= custo
        self.saldos[base] += quantidade * (1 - self.cfg.taxa)
        return {"lado": "compra", "preco": preco, "quantidade": quantidade * (1 - self.cfg.taxa), "custo": custo}

    def vender(self, par: str, quantidade: float) -> dict:
        base, cotacao = par.split("/")
        quantidade = min(quantidade, self.saldos[base])
        preco = self.preco(par)
        receita = preco * quantidade * (1 - self.cfg.taxa)
        self.saldos[base] -= quantidade
        self.saldos[cotacao] += receita
        return {"lado": "venda", "preco": preco, "quantidade": quantidade, "receita": receita}


class CorretoraBinance:
    """Binance de verdade (live) ou Spot Testnet, via ccxt."""

    def __init__(self, cfg: Config) -> None:
        import ccxt  # import tardio: paper/backtest não precisam do ccxt

        self.cfg = cfg
        self.ex = ccxt.binance({
            "apiKey": cfg.api_key,
            "secret": cfg.api_secret,
            "enableRateLimit": True,
            "options": {"defaultType": "spot"},
        })
        if cfg.modo == "testnet":
            self.ex.set_sandbox_mode(True)
        self.ex.load_markets()

    def velas(self, par: str, timeframe: str, limite: int = 200) -> list[Vela]:
        return self.ex.fetch_ohlcv(par, timeframe, limit=limite)

    def preco(self, par: str) -> float:
        return float(self.ex.fetch_ticker(par)["last"])

    def saldo(self, moeda: str) -> float:
        return float(self.ex.fetch_balance().get("free", {}).get(moeda, 0.0) or 0.0)

    def comprar(self, par: str, quantidade: float) -> dict:
        q = float(self.ex.amount_to_precision(par, quantidade))
        o = self.ex.create_market_buy_order(par, q)
        return {"lado": "compra", "preco": o.get("average") or self.preco(par), "quantidade": o.get("filled") or q, "id": o.get("id")}

    def vender(self, par: str, quantidade: float) -> dict:
        q = float(self.ex.amount_to_precision(par, quantidade))
        o = self.ex.create_market_sell_order(par, q)
        return {"lado": "venda", "preco": o.get("average") or self.preco(par), "quantidade": o.get("filled") or q, "id": o.get("id")}


def criar_corretora(cfg: Config) -> Corretora:
    if cfg.modo == "paper":
        return CorretoraSimulada(cfg)
    return CorretoraBinance(cfg)
