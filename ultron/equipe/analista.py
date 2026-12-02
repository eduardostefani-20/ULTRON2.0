"""Analista: lê o gráfico e dá a opinião (COMPRAR / VENDER / AGUARDAR).

Estratégia: tendência com cruzamento de médias móveis exponenciais (EMA 9 x EMA 21),
filtrada pelo RSI (evita comprar sobrecomprado) e por uma EMA 50 de tendência maior.
"""
from __future__ import annotations

from dataclasses import dataclass


def ema(valores: list[float], periodo: int) -> list[float]:
    k = 2 / (periodo + 1)
    saida = [valores[0]]
    for v in valores[1:]:
        saida.append(v * k + saida[-1] * (1 - k))
    return saida


def rsi(valores: list[float], periodo: int = 14) -> float:
    if len(valores) <= periodo:
        return 50.0
    ganhos = perdas = 0.0
    for a, b in zip(valores[-periodo - 1:-1], valores[-periodo:]):
        delta = b - a
        ganhos += max(delta, 0)
        perdas += max(-delta, 0)
    if perdas == 0:
        return 100.0
    rs = ganhos / perdas
    return 100 - 100 / (1 + rs)


@dataclass
class Sinal:
    acao: str           # "COMPRAR" | "VENDER" | "AGUARDAR"
    preco: float
    motivo: str
    confianca: float = 0.0


class Analista:
    nome = "Analista"

    def __init__(self, rapida: int = 9, lenta: int = 21, tendencia: int = 50, rsi_max: float = 70, rsi_min: float = 30):
        self.rapida, self.lenta, self.tendencia = rapida, lenta, tendencia
        self.rsi_max, self.rsi_min = rsi_max, rsi_min

    def analisar(self, velas: list[list]) -> Sinal:
        fech = [v[4] for v in velas]
        preco = fech[-1]
        if len(fech) < self.tendencia + 2:
            return Sinal("AGUARDAR", preco, "dados insuficientes")

        r, l, t = ema(fech, self.rapida), ema(fech, self.lenta), ema(fech, self.tendencia)
        valor_rsi = rsi(fech)
        cruzou_cima = r[-2] <= l[-2] and r[-1] > l[-1]
        cruzou_baixo = r[-2] >= l[-2] and r[-1] < l[-1]

        if cruzou_cima and preco > t[-1] and valor_rsi < self.rsi_max:
            conf = min(1.0, (r[-1] - l[-1]) / l[-1] * 200 + 0.5)
            return Sinal("COMPRAR", preco, f"EMA{self.rapida} cruzou acima da EMA{self.lenta}, acima da EMA{self.tendencia}, RSI {valor_rsi:.0f}", conf)
        if cruzou_baixo or valor_rsi > 80:
            return Sinal("VENDER", preco, f"tendência virou (RSI {valor_rsi:.0f})", 0.6)
        return Sinal("AGUARDAR", preco, f"sem sinal claro (RSI {valor_rsi:.0f})")
