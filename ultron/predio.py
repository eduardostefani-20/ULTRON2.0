"""O Prédio ULTRON: cada andar é um departamento de agentes.

A mesa de trading fica no último andar (cobertura), onde a equipe trabalha junta.
Novos andares/departamentos podem ser adicionados com `Predio.adicionar_andar`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .config import Config
from .equipe.analista import Analista
from .equipe.chefe_mesa import ChefeDaMesa
from .equipe.executor import Executor
from .equipe.gestor_risco import GestorDeRisco
from .exchange import Corretora, criar_corretora


@dataclass
class Andar:
    numero: int
    nome: str
    equipe: list = field(default_factory=list)
    descricao: str = ""


@dataclass
class Predio:
    nome: str = "ULTRON 2.0"
    andares: list[Andar] = field(default_factory=list)

    def adicionar_andar(self, nome: str, equipe: list | None = None, descricao: str = "") -> Andar:
        andar = Andar(len(self.andares), nome, equipe or [], descricao)
        self.andares.append(andar)
        return andar

    @property
    def ultimo_andar(self) -> Andar:
        return self.andares[-1]

    def planta(self) -> str:
        largura = 52
        linhas = [" " + "_" * largura, f"|{('PRÉDIO ' + self.nome).center(largura)}|", "|" + "=" * largura + "|"]
        for a in reversed(self.andares):
            titulo = f" {a.numero}º andar — {a.nome}" if a.numero else f" Térreo — {a.nome}"
            linhas.append(f"|{titulo.ljust(largura)}|")
            for m in a.equipe:
                linhas.append(f"|{('    • ' + getattr(m, 'nome', str(m))).ljust(largura)}|")
            linhas.append("|" + "-" * largura + "|")
        return "\n".join(linhas)


def montar_predio(cfg: Config, corretora: Corretora | None = None, diario: Path | None = None) -> tuple[Predio, ChefeDaMesa]:
    corretora = corretora or criar_corretora(cfg)
    analista = Analista()
    risco = GestorDeRisco(cfg)
    executor = Executor(corretora, cfg.par, diario)
    chefe = ChefeDaMesa(cfg, corretora, analista, risco, executor)

    predio = Predio()
    predio.adicionar_andar("Recepção", descricao="entrada / painel")
    predio.adicionar_andar("Dados de Mercado", descricao="coleta de preços")
    predio.adicionar_andar(
        f"MESA DE TRADING ({cfg.modo.upper()}) — {cfg.par}",
        [chefe, analista, risco, executor],
        "equipe de trading da Binance",
    )
    return predio, chefe
