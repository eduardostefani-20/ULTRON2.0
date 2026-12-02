import pytest

from ultron.__main__ import backtest
from ultron.config import Config
from ultron.equipe.analista import Analista, ema, rsi
from ultron.equipe.gestor_risco import GestorDeRisco
from ultron.exchange import CorretoraSimulada, velas_sinteticas
from ultron.predio import montar_predio


def test_equipe_esta_no_ultimo_andar():
    cfg = Config()
    predio, chefe = montar_predio(cfg, CorretoraSimulada(cfg, fonte_velas=velas_sinteticas(10)))
    assert chefe in predio.ultimo_andar.equipe
    assert len(predio.ultimo_andar.equipe) == 4


def test_indicadores():
    assert ema([1, 1, 1], 3) == [1, 1, 1]
    assert rsi(list(range(1, 30))) == 100.0


def test_tamanho_respeita_caixa_e_minimo():
    g = GestorDeRisco(Config())
    assert g.tamanho_posicao(100, 100, 500_000) * 500_000 <= 98.0 + 1e-9
    assert g.tamanho_posicao(100, 5, 500_000) == 0.0  # abaixo de R$ 10


def test_stop_loss_dispara():
    g = GestorDeRisco(Config())
    pos = g.abrir(0.001, 100.0)
    assert g.deve_sair(pos, 98.0) == "stop loss"
    assert g.deve_sair(pos, 104.0) == "take profit"


def test_bloqueio_perda_total():
    g = GestorDeRisco(Config())
    assert g.verificar_limites(79.0) is False
    assert "total" in g.motivo_bloqueio


def test_backtest_offline_nao_perde_mais_que_o_limite():
    cfg = Config()
    r = backtest(cfg, velas_sinteticas(800))
    assert r["trades"] > 0
    assert r["capital_final"] > cfg.orcamento_brl * (1 - cfg.perda_total_max) - 5


def test_live_sem_chave_falha():
    with pytest.raises(ValueError):
        Config(modo="live").validar()


def test_analista_aguarda_sem_dados():
    assert Analista().analisar(velas_sinteticas(10)).acao == "AGUARDAR"
