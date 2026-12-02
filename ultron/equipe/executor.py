"""Executor: o único que encosta na corretora. Envia ordens e registra tudo."""
from __future__ import annotations

import json
import time
from pathlib import Path

from ..exchange import Corretora


class Executor:
    nome = "Executor"

    def __init__(self, corretora: Corretora, par: str, diario: Path | None = None):
        self.corretora, self.par = corretora, par
        self.diario = diario

    def _registrar(self, evento: dict) -> None:
        if self.diario:
            self.diario.parent.mkdir(parents=True, exist_ok=True)
            with self.diario.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": time.time(), **evento}, ensure_ascii=False) + "\n")

    def comprar(self, quantidade: float, motivo: str) -> dict:
        r = self.corretora.comprar(self.par, quantidade)
        self._registrar({**r, "motivo": motivo})
        return r

    def vender(self, quantidade: float, motivo: str) -> dict:
        r = self.corretora.vender(self.par, quantidade)
        self._registrar({**r, "motivo": motivo})
        return r
