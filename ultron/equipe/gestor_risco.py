"""Gestor de Risco: tem poder de veto. Decide QUANTO arriscar e quando parar tudo."""
from __future__ import annotations

from dataclasses import dataclass, field

from ..config import Config


@dataclass
class Posicao:
    quantidade: float
    preco_entrada: float
    stop: float
    alvo: float


@dataclass
class GestorDeRisco:
    cfg: Config
    capital_inicial: float = 0.0
    capital_inicio_dia: float = 0.0
    dia_atual: str = ""
    bloqueado: bool = False
    motivo_bloqueio: str = ""
    historico: list = field(default_factory=list)
    nome: str = "Gestor de Risco"

    def __post_init__(self) -> None:
        self.capital_inicial = self.capital_inicial or self.cfg.orcamento_brl
        self.capital_inicio_dia = self.capital_inicio_dia or self.capital_inicial

    def novo_dia(self, dia: str, capital: float) -> None:
        if dia != self.dia_atual:
            self.dia_atual = dia
            self.capital_inicio_dia = capital
            if self.bloqueado and self.motivo_bloqueio.startswith("perda diária"):
                self.bloqueado, self.motivo_bloqueio = False, ""

    def verificar_limites(self, capital: float) -> bool:
        """Retorna True se pode continuar operando."""
        if capital <= self.capital_inicial * (1 - self.cfg.perda_total_max):
            self.bloqueado, self.motivo_bloqueio = True, f"perda total máxima atingida (capital R$ {capital:.2f})"
        elif capital <= self.capital_inicio_dia * (1 - self.cfg.perda_diaria_max):
            self.bloqueado, self.motivo_bloqueio = True, f"perda diária máxima atingida (capital R$ {capital:.2f})"
        return not self.bloqueado

    def tamanho_posicao(self, capital: float, caixa: float, preco: float) -> float:
        """Quantidade a comprar, de forma que bater o stop custe no máx. risco_por_trade do capital."""
        risco_brl = capital * self.cfg.risco_por_trade
        valor = risco_brl / self.cfg.stop_loss          # ex.: 2 / 0.015 = R$ 133 -> limitado pelo caixa
        valor = min(valor, caixa * 0.98)                 # nunca usa 100% (folga p/ taxa)
        if valor < self.cfg.ordem_minima_brl:
            return 0.0
        return valor / preco

    def abrir(self, quantidade: float, preco: float) -> Posicao:
        return Posicao(quantidade, preco, preco * (1 - self.cfg.stop_loss), preco * (1 + self.cfg.take_profit))

    def deve_sair(self, pos: Posicao, preco: float) -> str | None:
        if preco <= pos.stop:
            return "stop loss"
        if preco >= pos.alvo:
            return "take profit"
        # stop móvel: depois de andar metade do alvo, protege a entrada
        if preco >= pos.preco_entrada * (1 + self.cfg.take_profit / 2):
            pos.stop = max(pos.stop, pos.preco_entrada * (1 + self.cfg.taxa * 2))
        return None
