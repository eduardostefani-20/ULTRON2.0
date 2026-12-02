# Publicar ULTRON 2.0 no GitHub

O repositório de destino é `eduardostefani-20/ULTRON2.0`. O pacote publica em uma branch separada (`agent-stack-cloud`) para preservar a branch `main`.

## No Ubuntu / WSL2

1. Extraia o arquivo `ULTRON2.0-Render.zip` para uma pasta dentro do Ubuntu/WSL2.
2. Abra o terminal nessa pasta.
3. Configure sua identidade Git uma vez, caso ainda não esteja configurada:

   ```bash
   git config --global user.name "Seu nome"
   git config --global user.email "email da sua conta GitHub"
   ```

4. Execute:

   ```bash
   chmod +x scripts/publish-github.sh
   ./scripts/publish-github.sh
   ```

5. Quando o Git solicitar autenticação, conclua o login pelo gerenciador de credenciais do Git / navegador. Não cole token ou senha no chat.

O script clona `main`, cria `agent-stack-cloud`, copia todos os arquivos do pacote (incluindo as três pastas completas em `vendor/`), faz um commit e envia a branch para o GitHub. Não altera `main` e não envia `.env`.

## Depois do push

No Render, crie um Blueprint usando:

- Repositório: `eduardostefani-20/ULTRON2.0`
- Branch: `agent-stack-cloud`
- Arquivo: `render.yaml`

Revise o plano de recursos e os custos apresentados pelo Render antes de aplicar. A primeira configuração cria dois serviços pagos de agentes com discos persistentes e um dashboard gratuito. O serviço Render existente `predio-de-agentes` não faz parte deste Blueprint e não deve ser alterado.
