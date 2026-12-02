# Códigos upstream e licenças

Os três projetos originais estão incluídos integralmente como diretórios normais sob `vendor/`, de modo que o repositório ULTRON2.0 contenha os arquivos-fonte e não dependa de submódulos. As versões foram extraídas dos commits listados abaixo.

| Componente | Pasta | Repositório | Commit de origem | Licença |
|---|---|---|---|---|
| Agent Zero | `vendor/agent-zero/` | https://github.com/agent0ai/agent-zero | `a6e41ca5330af21371f15fc62798f09f0393eedb` | MIT |
| OpenHands Agent Canvas | `vendor/openhands-agent-canvas/` | https://github.com/OpenHands/OpenHands | `76708acdf8c82cb78c7311b11ee727dee92e4ac2` | MIT |
| Open Interpreter | `vendor/openinterpreter/` | https://github.com/openinterpreter/openinterpreter | `42b0a374059242bf24f4902fcc27c89871e7acbb` | Apache-2.0 |

Não atualize esses snapshots sem revisão, pois a integração e os Dockerfiles foram preparados contra essas versões. Os arquivos de licença originais também estão resumidos/copiados em `LICENSES/`; os diretórios `vendor/` mantêm os avisos e licenças originais dos respectivos projetos.

## Responsabilidade dos componentes

- Agent Zero: agentes, memória, ferramentas e interface principal.
- OpenHands Agent Canvas: sessões de execução, interface e automações.
- Open Interpreter: executor de comandos e arquivos, compilado para binário e conectado por MCP e ACP.

O ULTRON mantém os runtimes isolados e faz a ligação por interfaces; não tenta fundir os ambientes Python, Node e Rust em um único processo.
