# ULTRON 2.0 — Prédio de agentes de IA

O ULTRON é um **prédio virtual**: cada andar é um departamento de agentes.
No **último andar** fica a **Mesa de Trading**, onde uma equipe opera na **Binance**.

```
 ____________________________________________________
|                 PRÉDIO ULTRON 2.0                  |
|====================================================|
| 2º andar — MESA DE TRADING (PAPER) — BTC/BRL       |
|    • Chefe da Mesa                                 |
|    • Analista                                      |
|    • Gestor de Risco                               |
|    • Executor                                      |
|----------------------------------------------------|
| 1º andar — Dados de Mercado                        |
| Térreo — Recepção                                  |
```

## A equipe do último andar

| Agente | Função |
|---|---|
| **Analista** | Lê o gráfico (EMA 9 x 21, filtro EMA 50 e RSI) e diz COMPRAR / VENDER / AGUARDAR |
| **Gestor de Risco** | Define o tamanho da posição, stop loss, take profit e stop móvel. **Tem poder de veto** e desliga a mesa quando bate o limite de perda |
| **Executor** | Único agente que envia ordens à corretora. Registra tudo em `logs/operacoes.jsonl` |
| **Chefe da Mesa** | Coordena a equipe a cada vela e toma a decisão final |

## Orçamento: R$ 100

- Opera o par **BTC/BRL** direto em reais, sem conversão para dólar.
- Ordem mínima na Binance em pares BRL: cerca de **R$ 10**.
- Taxa de **0,1%** por ordem, já incluída nos cálculos.
- Limites padrão: stop de **1,5%** por operação, para no dia se perder **5%** e desliga tudo se o capital cair **20%** (R$ 80).

> ⚠️ **Aviso:** trading automatizado tem alto risco. A maioria dos robôs simples **perde dinheiro**.
> Use apenas dinheiro que você pode perder. Isto não é recomendação de investimento.

## Como usar

```bash
pip install -r requirements.txt
cp .env.example .env          # ajuste se quiser
python -m ultron predio       # mostra o prédio
python -m ultron backtest     # testa a estratégia com dados reais (ou --offline)
python -m ultron rodar        # coloca a equipe para operar
python -m pytest              # testes
```

### Os 3 modos (`ULTRON_MODO` no `.env`)

1. **`paper`** (padrão): preços reais e dinheiro de mentira. Comece aqui e deixe rodando por **algumas semanas**.
2. **`testnet`**: [Binance Spot Testnet](https://testnet.binance.vision), com ordens de verdade e saldo fictício.
3. **`live`**: dinheiro real. Exige digitar `CONFIRMO` ao iniciar.

### Segurança da chave da API
- Crie a chave **sem permissão de saque** e, se possível, restrinja ao IP do servidor.
- Nunca faça commit do `.env` (ele já está no `.gitignore`).
- Use uma subconta ou uma conta só com os R$ 100. O robô calcula o capital a partir do saldo de BRL + BTC da conta.

## Rodando 24h

O robô precisa ficar ligado o tempo todo: num PC que não desliga, num Raspberry Pi ou numa VPS barata.
Exemplo com `nohup`:

```bash
nohup python -m ultron rodar > logs/ultron.out 2>&1 &
```

## Próximos andares (ideias)

- Andar de **Notícias/Sentimento**: um agente LLM que lê notícias e pode vetar operações.
- **Painel web** na recepção, com capital, trades e gráfico.
- Notificações no Telegram.
