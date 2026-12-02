"""Chefe da Mesa: coordena a equipe a cada vela e toma a decisão final."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field

from ..config import Config
from ..exchange import Corretora
from .analista import Analista
from .executor import Executor
from .gestor_risco import GestorDeRisco, Posicao


@dataclass
class ChefeDaMesa:
    cfg: Config
    corretora: Corretora
    analista: Analista
    risco: GestorDeRisco
    executor: Executor
    posicao: Posicao | None = None
    trades: list = field(default_factory=list)
    log: list = field(default_factory=list)
    nome: str = "Chefe da Mesa"

    @property
    def base(self) -> str:
        return self.cfg.par.split("/")[0]

    @property
    def cotacao(self) -> str:
        return self.cfg.par.split("/")[1]

    def capital(self, preco: float) -> float:
        return self.corretora.saldo(self.cotacao) + self.corretora.saldo(self.base) * preco

    def falar(self, quem: str, msg: str) -> None:
        self.log.append(f"[{quem}] {msg}")

    def rodada(self, velas: list[list]) -> None:
        preco = velas[-1][4]
        dia = dt.datetime.fromtimestamp(velas[-1][0] / 1000, dt.timezone.utc).date().isoformat()
        capital = self.capital(preco)
        self.risco.novo_dia(dia, capital)

        # 1) posição aberta: o gestor de risco manda
        if self.posicao:
            motivo = self.risco.deve_sair(self.posicao, preco)
            if motivo:
                self._fechar(preco, motivo)
                return

        # 2) limites de perda
        if not self.risco.verificar_limites(capital):
            if self.posicao:
                self._fechar(preco, self.risco.motivo_bloqueio)
            self.falar(self.risco.nome, f"BLOQUEADO: {self.risco.motivo_bloqueio}")
            return

        # 3) opinião do analista
        sinal = self.analista.analisar(velas)
        if sinal.acao == "COMPRAR" and not self.posicao:
            qtd = self.risco.tamanho_posicao(capital, self.corretora.saldo(self.cotacao), preco)
            if qtd <= 0:
                self.falar(self.risco.nome, "veto: valor abaixo da ordem mínima")
                return
            r = self.executor.comprar(qtd, sinal.motivo)
            self.posicao = self.risco.abrir(r["quantidade"], r["preco"])
            self.falar(self.executor.nome, f"COMPROU {r['quantidade']:.8f} {self.base} a {r['preco']:.2f} — {sinal.motivo}")
        elif sinal.acao == "VENDER" and self.posicao:
            self._fechar(preco, sinal.motivo)

    def _fechar(self, preco: float, motivo: str) -> None:
        pos = self.posicao
        r = self.executor.vender(pos.quantidade, motivo)
        resultado = (r["preco"] * (1 - self.cfg.taxa) - pos.preco_entrada) * pos.quantidade
        self.trades.append({"entrada": pos.preco_entrada, "saida": r["preco"], "resultado": resultado, "motivo": motivo})
        self.falar(self.executor.nome, f"VENDEU a {r['preco']:.2f} ({motivo}) resultado R$ {resultado:+.2f}")
        self.posicao = None
