# Oracao_Baileys — envio da oração via WhatsApp sem navegador

Envia o cartão de oração do dia para um grupo do WhatsApp usando a biblioteca
**Baileys** (fala o protocolo do WhatsApp direto, **sem abrir navegador**).

Isso resolve os problemas do caminho via WhatsApp Web (Playwright):
sem "reloginho" girando, sem QR repetido, sem janela visível, e **roda em
segundo plano** mesmo com a tela bloqueada.

> ⚠️ Baileys é um cliente **não-oficial**. Para uso leve (3 envios/dia num
> grupo seu) o risco de banimento é baixo, mas **não é zero**. Use um número
> que não seja crítico.

## Como funciona (duas peças)

1. **Python prepara as imagens** (projeto `C:\Projetos\Oracao`):
   ```
   python enviar_oracao.py --preparar
   ```
   Gera os 3 cartões do dia em `C:\Projetos\Oracao\prontas\`.

2. **Este projeto (Node) envia** a imagem pronta no horário:
   ```
   node enviar.js manha   (ou tarde / noite)
   ```

## Instalação (uma vez)

```
cd C:\Projetos\Oracao_Baileys
npm install
```

## Login (uma vez)

```
node enviar.js --login
```
Escaneie o QR Code que aparece no terminal com o WhatsApp do celular
(Aparelhos conectados → Conectar um aparelho). A sessão fica salva em `./auth`
e não pede QR de novo.

## Descobrir o ID do grupo (recomendado)

```
node enviar.js --descobrir
```
Lista seus grupos e os IDs (formato `...@g.us`). Copie o ID do grupo desejado
e cole em `GRUPO_ID` no topo de `enviar.js`. Assim o envio não depende de casar
pelo nome (mais confiável). Se preferir, deixe `GRUPO_ID` vazio e mantenha
`NOME_GRUPO` com o nome exato do grupo.

## Envio

```
node enviar.js manha
node enviar.js tarde
node enviar.js noite
```

## Agendamento no Windows (Agendador de Tarefas)

- **Preparação** (1x, de madrugada): executa o Python com `--preparar`.
- **Envios** (06:00 / 12:00 / 18:00): executam
  `node C:\Projetos\Oracao_Baileys\enviar.js <periodo>`
  com diretório de trabalho `C:\Projetos\Oracao_Baileys`.

Dica: use prioridade normal nas tarefas (como já ajustado no projeto Python).

## Configuração (topo de `enviar.js`)

- `NOME_GRUPO`   — nome exato do grupo (fallback se `GRUPO_ID` estiver vazio).
- `GRUPO_ID`     — ID do grupo `...@g.us` (preferível; use `--descobrir`).
- `PASTA_PRONTAS`— pasta onde o Python salva os cartões.
