# ULTRON 2.0

Base integrada para combinar três projetos open source em uma plataforma pessoal de agentes de IA.

## Componentes

| Projeto | Função no ULTRON |
|---|---|
| Agent Zero | Núcleo de agentes, memória, pesquisa e ferramentas |
| OpenHands Agent Canvas | Sessões de execução, projetos e automações |
| Open Interpreter | Executor de comandos e arquivos via MCP/ACP |
| Dashboard ULTRON | Painel central e verificação de saúde |

Os três códigos-fonte completos estão dentro de `vendor/` como diretórios normais do repositório, sem depender de submódulos ou downloads externos em tempo de build. Os commits upstream e respectivas licenças estão registrados em `UPSTREAMS.md`.

## Arquitetura local

O `docker-compose.yml` inicia Agent Zero, OpenHands Agent Canvas, o build do Open Interpreter e o dashboard. O volume Docker compartilhado entre os agentes existe somente no modo local.

```bash
cp .env.example .env
./scripts/start.sh
```

Endereços locais padrão: dashboard `http://localhost:3000`, Agent Zero `http://localhost:5080`, OpenHands `http://localhost:8000/canvas`.

## Arquitetura Render

O `render.yaml` descreve três serviços independentes:

1. `ultron-agent-zero`, com disco persistente próprio e autenticação por usuário/senha.
2. `ultron-agent-canvas`, com disco persistente próprio e chave de sessão não embutida no HTML.
3. `ultron-dashboard`, com verificações pela rede privada e links públicos para as interfaces dos dois agentes.

O Open Interpreter é compilado a partir de `vendor/openinterpreter/` e embutido nas duas imagens dos agentes. Depois do primeiro deploy, a conexão final ainda exige configuração no painel de cada produto:

- Agent Zero: incorpore `integrations/agent-zero-mcp.json` em Settings → MCP/A2A → External MCP Servers.
- Agent Canvas: Settings → Agent → ACP → Custom; comando `/opt/ultron/bin/interpreter acp`.

**Limite da versão cloud:** cada agente possui seu próprio disco. O Render não compartilha um Persistent Disk entre serviços, então o workspace local comum não é reproduzido automaticamente na nuvem. Para intercâmbio de arquivos entre agentes, será necessário acrescentar um armazenamento externo compartilhado ou um serviço de workspace.

## Segurança

- Não comite `.env` nem credenciais de provedores de IA.
- Agent Zero usa `AUTH_LOGIN=admin` e senha gerada pelo Render.
- OpenHands usa `LOCAL_BACKEND_API_KEY` e `OH_SECRET_KEY` geradas pelo Render; mantenha ambas privadas.
- `AGENT_CANVAS_ALLOW_LAN_SESSION_KEY=false`: a chave de sessão não é injetada no HTML público.
- Configure provedores/modelos de IA dentro das respectivas interfaces após o primeiro acesso.

## Publicação no GitHub

A integração conectada nesta sessão está recusando operações de escrita no GitHub. Para publicar do seu computador com Git instalado, extraia o pacote e execute:

```bash
chmod +x scripts/publish-github.sh
./scripts/publish-github.sh
```

O script cria a branch `agent-stack-cloud` em `eduardostefani-20/ULTRON2.0`, adiciona os arquivos completos do pacote sem tocar na branch `main` e envia o commit pelo seu login normal do Git. Veja `PUBLISH-GITHUB.md` para os passos.

## Implantação

Depois do push, crie um Blueprint no Render apontando para a branch `agent-stack-cloud` e o arquivo `render.yaml`. Revise os planos e custos antes de aplicar. Os dois serviços de agentes usam plano pago `1c-2g` e discos persistentes próprios de 10 GB; o dashboard usa o plano `free` e pode suspender após inatividade.
