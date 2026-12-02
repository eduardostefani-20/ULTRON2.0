"""Uso:
    python -m ultron predio                 # mostra o prédio e a equipe
    python -m ultron backtest [--offline]   # testa a estratégia no histórico
    python -m ultron rodar                  # coloca a equipe para operar (modo do .env)
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .config import Config
from .exchange import CorretoraSimulada, buscar_velas_publicas, velas_sinteticas
from .predio import montar_predio

SEGUNDOS = {"1m": 60, "5m": 300, "15m": 900, "30m": 1800, "1h": 3600, "4h": 14400}


def cmd_predio(cfg: Config) -> None:
    predio, _ = montar_predio(cfg, CorretoraSimulada(cfg, fonte_velas=velas_sinteticas(10)))
    print(predio.planta())


def backtest(cfg: Config, velas: list[list], janela: int = 100) -> dict:
    corretora = CorretoraSimulada(cfg, fonte_velas=[])
    _, chefe = montar_predio(cfg, corretora)
    for i in range(janela, len(velas) + 1):
        corretora.fonte_velas = velas[:i]
        corretora.velas(cfg.par, cfg.timeframe, janela)
        chefe.rodada(velas[i - janela:i])
    if chefe.posicao:
        chefe._fechar(velas[-1][4], "fim do backtest")
    final = chefe.capital(velas[-1][4])
    ganhos = [t for t in chefe.trades if t["resultado"] > 0]
    return {
        "capital_inicial": cfg.orcamento_brl,
        "capital_final": final,
        "retorno_%": (final / cfg.orcamento_brl - 1) * 100,
        "trades": len(chefe.trades),
        "acerto_%": (len(ganhos) / len(chefe.trades) * 100) if chefe.trades else 0.0,
        "comprar_e_segurar_%": (velas[-1][4] / velas[janela - 1][4] - 1) * 100,
        "log": chefe.log,
    }


def cmd_backtest(cfg: Config, offline: bool, velas_qtd: int) -> None:
    if offline:
        velas = velas_sinteticas(velas_qtd)
        print("Usando dados SINTÉTICOS (offline).")
    else:
        velas = buscar_velas_publicas(cfg.par, cfg.timeframe, min(velas_qtd, 1000))
        print(f"Usando {len(velas)} velas reais de {cfg.par} ({cfg.timeframe}).")
    r = backtest(cfg, velas)
    for linha in r.pop("log")[-15:]:
        print("  " + linha)
    print("\nResultado:")
    for k, v in r.items():
        print(f"  {k:22s} {v:,.2f}" if isinstance(v, float) else f"  {k:22s} {v}")


def cmd_rodar(cfg: Config) -> None:
    if cfg.modo == "live":
        print("ATENÇÃO: modo LIVE usa dinheiro real. Digite CONFIRMO para continuar: ", end="")
        if input().strip() != "CONFIRMO":
            sys.exit("Cancelado.")
    predio, chefe = montar_predio(cfg, diario=Path("logs/operacoes.jsonl"))
    print(predio.planta())
    espera = SEGUNDOS.get(cfg.timeframe, 900)
    print(f"\nEquipe operando {cfg.par} em modo {cfg.modo}. Ctrl+C para parar.\n")
    vistos = 0
    try:
        while True:
            try:
                velas = chefe.corretora.velas(cfg.par, cfg.timeframe, 200)
                fechadas = velas[:-1]  # decide só com velas fechadas
                chefe.rodada(fechadas)
                preco = velas[-1][4]
                for linha in chefe.log[vistos:]:
                    print(time.strftime("%H:%M:%S"), linha)
                vistos = len(chefe.log)
                print(time.strftime("%H:%M:%S"), f"preço {preco:,.2f} | capital R$ {chefe.capital(preco):.2f}"
                      f" | posição {'ABERTA' if chefe.posicao else 'nenhuma'}")
            except Exception as e:  # rede caiu etc.: não derruba o robô
                print("erro na rodada:", e)
            time.sleep(espera)
    except KeyboardInterrupt:
        print("\nParado. Posição aberta continua na conta" if chefe.posicao else "\nParado.")


def main() -> None:
    p = argparse.ArgumentParser(prog="ultron")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("predio")
    b = sub.add_parser("backtest")
    b.add_argument("--offline", action="store_true", help="usa dados sintéticos, sem internet")
    b.add_argument("--velas", type=int, default=1000)
    sub.add_parser("rodar")
    a = p.parse_args()
    cfg = Config.do_ambiente()
    {"predio": lambda: cmd_predio(cfg),
     "backtest": lambda: cmd_backtest(cfg, a.offline, a.velas),
     "rodar": lambda: cmd_rodar(cfg)}[a.cmd]()


if __name__ == "__main__":
    main()
