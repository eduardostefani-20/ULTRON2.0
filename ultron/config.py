"""Configuração do ULTRON, lida de variáveis de ambiente / arquivo .env."""
from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # python-dotenv é opcional
    pass

MODOS_VALIDOS = ("paper", "testnet", "live")


def _f(nome: str, padrao: float) -> float:
    valor = os.getenv(nome)
    return float(valor.split("#")[0].strip()) if valor else padrao


@dataclass
class Config:
    modo: str = "paper"
    par: str = "BTC/BRL"
    timeframe: str = "15m"
    orcamento_brl: float = 100.0
    risco_por_trade: float = 0.02
    stop_loss: float = 0.015
    take_profit: float = 0.03
    perda_diaria_max: float = 0.05
    perda_total_max: float = 0.20
    taxa: float = 0.001          # taxa spot padrão da Binance (0,1%)
    ordem_minima_brl: float = 10.0  # valor mínimo de ordem nos pares em BRL
    api_key: str = ""
    api_secret: str = ""

    @classmethod
    def do_ambiente(cls) -> "Config":
        cfg = cls(
            modo=os.getenv("ULTRON_MODO", "paper").strip().lower(),
            par=os.getenv("ULTRON_PAR", "BTC/BRL").strip(),
            timeframe=os.getenv("ULTRON_TIMEFRAME", "15m").strip(),
            orcamento_brl=_f("ULTRON_ORCAMENTO_BRL", 100.0),
            risco_por_trade=_f("ULTRON_RISCO_POR_TRADE", 0.02),
            stop_loss=_f("ULTRON_STOP_LOSS", 0.015),
            take_profit=_f("ULTRON_TAKE_PROFIT", 0.03),
            perda_diaria_max=_f("ULTRON_PERDA_DIARIA_MAX", 0.05),
            perda_total_max=_f("ULTRON_PERDA_TOTAL_MAX", 0.20),
            api_key=os.getenv("BINANCE_API_KEY", ""),
            api_secret=os.getenv("BINANCE_API_SECRET", ""),
        )
        cfg.validar()
        return cfg

    def validar(self) -> None:
        if self.modo not in MODOS_VALIDOS:
            raise ValueError(f"ULTRON_MODO inválido: {self.modo!r}. Use {MODOS_VALIDOS}.")
        if self.modo != "paper" and not (self.api_key and self.api_secret):
            raise ValueError("Modo testnet/live exige BINANCE_API_KEY e BINANCE_API_SECRET no .env.")
        if not 0 < self.stop_loss < self.take_profit:
            raise ValueError("Exige 0 < stop_loss < take_profit.")
        if not 0 < self.risco_por_trade <= 0.05:
            raise ValueError("risco_por_trade deve ficar entre 0 e 5%.")
