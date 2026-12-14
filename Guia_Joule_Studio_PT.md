# Guia Completo em Português — Trilha "Developing with Joule Studio" e Certificação SAP Joule Studio Developer

> Material de estudo do zero, em português, baseado no conteúdo real da trilha oficial da SAP.
> Trilha original (em inglês): https://learning.sap.com/learning-journeys/developing-with-joule-studio
> Certificação: SAP Certified - Joule Studio Developer (código **C_JSD_2610**)

---

## PARTE 0 — As respostas às suas duas perguntas

**1) A trilha e o curso estão em português?**
Não. A trilha "Developing with Joule Studio" e o curso que a compõe (*Introducing Joule Studio*, código AIJ200) estão **só em inglês**.

**2) Dá para fazer a prova em português?**
Não. A certificação **não é prova de múltipla escolha**. É uma **avaliação baseada em cenário (scenario-based)**: você conversa por voz com um avatar de IA (roleplay), mostra os agentes que você construiu e responde perguntas sobre eles.
- Idiomas do roleplay com IA: inglês, espanhol, italiano, francês, japonês e mais alguns. **Português NÃO está na lista.**
- Alternativa (gravar um vídeo em vez do roleplay): **só em inglês.**

**O que isso significa para você, que só fala português:**
Você vai ter que estudar em inglês e fazer a avaliação em inglês ou espanhol, **falando**. Como é falado, não basta entender: você precisa conseguir descrever em voz alta o que seus agentes fazem e por quê. Este guia traduz e explica todo o conteúdo para você entender 100% em português, e inclui no fim um roteiro de frases em inglês para você treinar a parte falada.

---

## PARTE 1 — Vocabulário básico (leia isto ANTES de tudo)

Você disse que não tem noção nenhuma do assunto. Então vamos começar pelos termos. Guarde estes:

| Termo (em inglês) | O que é, em português simples |
|---|---|
| **IA / AI** | Inteligência Artificial. Software que "raciocina" sobre linguagem e dados. |
| **IA Generativa** | Tipo de IA que gera texto, respostas, código. É o que está por trás do ChatGPT e do Joule. |
| **LLM (Large Language Model)** | "Modelo de linguagem grande". É o motor de IA que entende e gera texto (ex.: Claude, GPT). O Joule Studio deixa você escolher qual usar. |
| **Agente de IA (AI Agent)** | Um programa de IA que recebe um objetivo, **planeja** passos, **age** (chama sistemas), observa o resultado e decide o próximo passo. Faz tarefas complexas de vários passos. |
| **Joule** | O assistente de IA (copiloto) da SAP. É com ele que o usuário final conversa. |
| **Joule Work** | O lugar onde o usuário final usa os agentes/habilidades no dia a dia. |
| **Joule Studio** | A **ferramenta de desenvolvimento** onde VOCÊ cria agentes, habilidades e workflows para o Joule. É o foco da trilha. |
| **Joule Skill (Habilidade)** | Uma tarefa simples, de um passo só, baseada em regras (ex.: buscar um dado, executar uma transação). |
| **Workflow / n8n** | Um "fluxo de trabalho" automatizado: uma sequência de passos que conecta sistemas. n8n é a ferramenta visual (arrasta e conecta caixinhas) usada no Joule Studio. |
| **SAP BTP / SAP Build** | A plataforma de nuvem da SAP onde tudo isso roda. SAP Build é onde o Joule Studio vive. |
| **Clean-core** | Princípio de "não mexer no núcleo". Você estende/customiza sem alterar o código padrão da SAP. |
| **MCP (Model Context Protocol)** | Um "protocolo" (padrão de comunicação) que permite ao agente conectar e usar ferramentas externas. |
| **SAP Knowledge Graph** | Um mapa dos dados e relações do negócio na SAP, que dá "contexto" para o agente raciocinar corretamente. |
| **Grounding / Business Context** | "Aterrar" a IA nos dados reais do seu negócio, para ela não inventar e responder com base na realidade da empresa. |
| **Deploy (implantar)** | Publicar a solução para que ela fique disponível para uso. |
| **Governance (governança)** | Controles de segurança, identidade e conformidade para usar IA com segurança na empresa. |

---

## PARTE 2 — Visão geral da estrutura da trilha

A trilha é **curta em conteúdo, mas densa em prática**:

- **1 curso teórico:** *Introducing Joule Studio* (AIJ200), ~1h16 de vídeo/leitura, dividido em 4 unidades.
- **1 exercício prático:** *Hands-on Practice for Joule Studio Developer* (ambiente real para você construir agentes de verdade).
- **A certificação** usa os agentes que você construiu na prática: você vai mostrá-los no exame.

As 4 unidades do curso:
1. The Big Picture: SAP Business AI Platform (~2 min) — contexto.
2. Joule Studio (2 lições, ~25 min) — o que é a ferramenta.
3. AI Agents in Joule Studio (3 lições, ~45 min) — **a parte mais importante**: como criar agentes.
4. n8n Workflows in Joule Studio (1 lição, ~4 min) — automações.

E há, dentro do mesmo material, as lições sobre **extensão de agentes** (Instructions, Tools, Hooks), que caem bastante no exame.

Dados oficiais da certificação:
- Código: **C_JSD_2610**
- Duração: **2 horas**
- Nota de corte: **60%**
- Tipo: **baseada em cenário (1 atividade)**
- Validade: 12 meses (renovável por mais 12)
- Possível **tentativa gratuita** pela campanha de lançamento (verificar elegibilidade; prazo divulgado para concluir: 31/01/2027)

---

## PARTE 3 — Conteúdo detalhado, lição por lição (tudo em português)

### UNIDADE 1 — O panorama: SAP Business AI Platform

A SAP tem uma visão chamada **Autonomous Enterprise** (empresa autônoma), em que processos de negócio são apoiados por IA. A plataforma que sustenta isso tem **três pilares**:

1. **Build (Construir)** — onde você cria soluções de IA. O **SAP Build** (e dentro dele o Joule Studio) está aqui.
2. **Contextualize & Reason (Contextualizar e Raciocinar)** — onde a IA ganha contexto do negócio (via SAP Knowledge Graph, dados da empresa) para raciocinar corretamente.
3. **Govern (Governar)** — segurança, identidade, conformidade e controle de todo o ciclo de vida.

**O que você precisa saber explicar:** que o Joule Studio fica no pilar **Build** e serve para estender os processos de negócio com IA.

---

### UNIDADE 2 — O que é o Joule Studio

**Definição:** o Joule Studio é o ambiente de desenvolvimento "AI-first" (IA em primeiro lugar) da SAP, dentro do SAP Build. Serve para construir **agentes de IA, Joule Skills, aplicações e workflows** customizados. No fundo, ele permite **expandir as capacidades do Joule** (o copiloto da SAP) para as necessidades específicas da sua empresa.

**Por que ele existe — "o gap da inovação":**
Toda empresa roda com software padrão + processos específicos que a tornam competitiva. O software padrão sozinho quase nunca cobre essas áreas específicas. Sobra uma lacuna entre "o que vem pronto da SAP" e "o que o negócio realmente precisa". O Joule Studio existe para **fechar essa lacuna**, conectando-se a dados reais do negócio (SAP Knowledge Graph, SAP Business Data Cloud, SAP Integration Suite) sem perder governança.

**Os três pilares do Joule Studio** (decore estes — caem no exame):
1. **Intent-Based Development (Desenvolvimento baseado em intenção):** você descreve o resultado desejado em **linguagem natural** (português/inglês comum) e o Joule Studio transforma isso em uma solução funcionando.
2. **Business Context (Contexto de negócio):** cada solução é ancorada em como a empresa realmente funciona (SAP Knowledge Graph, SAP Domain Models, dados reais).
3. **Trusted Governance (Governança confiável):** você escala com segurança via SAP AI Agent Hub, controles embutidos e um runtime gerenciado pela SAP (sem você ter que administrar infraestrutura).

**O que você pode construir (tipos de projeto).** Ao abrir o Joule Studio, a primeira escolha é o tipo de projeto (cada um é um espaço de trabalho independente):
- **Agent (Agente):** criar, configurar e testar agentes de IA e Joule Skills. **É o foco principal.**
- **n8n Workflow:** automações de vários passos entre sistemas SAP e não-SAP.
- **Application (Aplicação):** apps de negócio usando SAP Build Apps.
- **Extension (Extensão):** adicionar lógica customizada a aplicações/processos SAP existentes.

**Os dois tipos de saída principais — Agents vs Skills** (diferença muito cobrada):
- **AI Agents:** para cenários **complexos**, com objetivo, que exigem **planejamento dinâmico e vários passos de raciocínio**. Ex.: apoio a recrutamento, coordenação de manutenção preditiva, detecção de fraude. Agentes coordenam entre si, pedem decisões ao usuário em pontos-chave e integram sistemas SAP e não-SAP.
- **Joule Skills:** **baseadas em regras e determinísticas** (sempre o mesmo resultado). Para tarefas **simples, de um passo, repetitivas e frequentes**. Ex.: buscar um dado, executar uma transação, ajudar na navegação. São reutilizáveis e conectam sistemas via **SAP Build Actions**.
- **Regra de ouro para decorar:** *Skills são as ferramentas que os Agents usam.* Agent = cérebro que planeja; Skill = ação simples e previsível.

---

### UNIDADE 3 — Como criar um Agente no Joule Studio (A PARTE MAIS IMPORTANTE)

Aqui está o conceito central do exame: **Intent-Based Development** e seu ciclo de vida de **6 fases**.

**O que é Intent-Based Development:** em vez do ciclo tradicional lento (negócio descreve → alguém interpreta → passa para técnico → implementa), você começa com uma **descrição em linguagem natural** do resultado de negócio desejado, e o Joule Studio automatiza boa parte dos passos. A IA preserva a intenção original do início ao fim.

**As 6 fases (do intento ao deploy) — cada fase gera um "artefato" (documento/resultado):**

1. **Intent Analysis (Análise de intenção)**
   O Joule Studio interpreta o que você descreveu, enriquece com o contexto de negócio e gera o **Intent document**, que captura: o problema de negócio, o contexto, os objetivos e os critérios de sucesso. É o entendimento compartilhado do que a solução deve alcançar.

2. **PRD (Product Requirements Document — Documento de Requisitos de Produto)**
   Traduz a intenção em requisitos estruturados: valor de negócio, resultados esperados, capacidades funcionais e métricas de sucesso. Serve de referência comum entre negócio e TI. Revisar o PRD garante que a solução bate com o resultado pretendido **antes** de começar a construir.

3. **Specification (Especificação)**
   Depois do PRD aprovado, vira uma especificação técnica detalhada: arquitetura da solução, detalhes de implementação, componentes necessários, artefatos gerados, restrições técnicas e comportamento esperado. É o "projeto executável" (blueprint) para a construção.

4. **Solution (Solução)**
   Com base na especificação aprovada, o Joule Studio **gera a implementação completa**: estrutura do projeto, código-fonte, configuração, arquivos de apoio e testes automatizados. **Importante:** o código gerado é **totalmente editável** — desenvolvedores podem revisar, estender e manter com suas ferramentas preferidas.

5. **Testing (Testes)**
   Antes do deploy, a implementação é validada automaticamente contra os requisitos. A tela de testes mostra: testes executados, aprovados/reprovados, status de validação e uma **nota geral de qualidade**.

6. **Deployment (Implantação)**
   Após validar, a solução é implantada. O Joule Studio empacota os artefatos e implanta o agente num **runtime gerenciado** — você não configura infraestrutura manualmente. Uma página mostra o progresso até o agente ficar disponível.

**Como você constrói na prática:** existe a experiência **Quick Create**, e o processo é guiado pelo **Idea Board** (quadro de ideias) que conduz você pelas fases acima.

**Para decorar, as 6 fases em ordem:** Intent → PRD → Specification → Solution → Testing → Deployment.

---

### UNIDADE 4 — Workflows n8n no Joule Studio

**O que é:** o **n8n** é uma ferramenta **low-code** (pouca programação) de automação de workflows, integrada ao Joule Studio. Você monta sequências que conectam sistemas diferentes, processam dados e disparam ações conforme a lógica de negócio.

**Como criar (mesma lógica de ciclo de vida, guiada pelo Idea Board):**
1. Na tela inicial, escolha **Create** no bloco **n8n Workflow**.
2. Preencha a configuração:
   - **Solution:** escolher/criar uma "solução" para agrupar ativos relacionados.
   - **Name:** um nome descritivo (ex.: "First Workflow").
   - **Intent Statement:** descreva em linguagem natural o que o workflow deve fazer (ex.: conectar ao SAP S/4HANA Private Cloud para puxar novos pedidos de compra e enviá-los ao SAP Task Center para aprovação).
3. O **Idea Board** gera: **Intent** → **Requirement (PRD)** → **Specification** → **Solution**.
4. Na fase **Solution**, você configura:
   - **System Prompt:** define o papel e o comportamento do agente de IA (ex.: "assistente de pedidos de compra").
   - **LLM Configuration:** escolhe o modelo de IA (ex.: Claude 3.5 Sonnet) e ajusta parâmetros como **temperature** (criatividade).
5. **O canvas do n8n (a tela de montagem):** é onde você conecta visualmente os **nodes (nós)**. Cada nó é uma ação: um **gatilho (webhook trigger)**, um passo de classificação por IA, uma transformação de dados, ou uma integração com sistemas SAP (ex.: SAP Task Center). Permite lógica com ramificações, tratamento de erros e orquestração de várias ferramentas.
   - **Conceito-chave do n8n:** todo workflow **começa com um trigger node (nó de gatilho)**. Nada roda até o gatilho disparar.
6. **Testing:** o Joule Studio roda testes automáticos (estrutura, disponibilidade do servidor, lógica do agente) e mostra resultados e cobertura.
7. **Deployment:** escolha o ambiente (ex.: Development) e implante.

---

### MÓDULO ESPECIAL — Estendendo agentes entregues pela SAP (cai muito no exame)

A SAP já entrega **agentes prontos** em áreas como finanças, cadeia de suprimentos, RH, compras e experiência do cliente. Mas sua empresa pode ter necessidades além do padrão. Em vez de criar um agente novo do zero, você **estende** um existente.

**Princípio clean-core:** a extensão é um **artefato separado** que acrescenta configuração/instruções, **sem alterar o código do agente padrão da SAP** (o código original nem fica exposto para você). Quando atualizarem o agente padrão, você pode precisar revisar suas extensões para garantir compatibilidade.

**Os três pontos de extensão (DECORE — os três nomes caem no exame):**

1. **Instructions (Instruções)**
   Adicionam contexto específico do cenário, regras de negócio e **guardrails** (limites de segurança) ao agente. Ex.: dar a um agente de compras as diretrizes de negociação e políticas internas da sua empresa.

2. **Tools (Ferramentas)**
   Permitem ao agente interagir com **sistemas e serviços adicionais** via **MCP (Model Context Protocol)**. Conectando ferramentas externas, você amplia o que o agente consegue fazer além do padrão (acessar informações ou serviços adicionais).

3. **Hooks (Ganchos)**
   Permitem inserir **lógica customizada antes ou depois** de o agente executar. Ex.: usar automação de workflow para **notificar uma equipe** quando uma fatura de contas a pagar for sinalizada.

**Depois de estender:** a extensão, depois de implantada (deployed), fica disponível quando o agente padrão é chamado via **Joule Work**. Você pode **testar e monitorar** as extensões para melhorá-las. O **runtime gerenciado** do Joule Studio cuida de identidade, segurança, ciclo de vida, monitoramento e escala. Administradores podem gerenciar o status de deploy e, se preciso, **remover (undeploy)** extensões.

**Observação importante:** nem todo agente suporta todos os pontos de extensão. Ao escolher um agente para estender, o Joule Studio mostra as capacidades e os pontos de extensão suportados — **revise isso antes** de definir os requisitos da extensão.

---

## PARTE 4 — Exercício prático (OBRIGATÓRIO — não pule)

Ambiente: **Hands-on Practice for Joule Studio Developer**.

> A própria SAP diz que o motivo nº 1 de reprovação é pular as instruções e os exercícios práticos. **Faça todos.** No exame você vai **mostrar os agentes que construiu aqui**.

**Como aproveitar cada exercício (trate como mini-projeto):** para cada agente que construir, anote:
- **Para que serve** o agente.
- **Qual caso de negócio** ele resolve.
- **Qual resultado** ele entrega.
- **Por que** você escolheu aquela capacidade/ferramenta/workflow para aquele problema.

Guarde prints e anotações de cada passo, porque você vai precisar **explicar suas decisões de design** no exame.

Tutoriais oficiais gratuitos de prática (em inglês, bons para treinar):
- Estender o agente de faturas (AP Invoice): https://developers.sap.com/tutorials/joule-studio-agent-extension
- Criar extensão para um agente padrão (Journal Entry Agent): https://developers.sap.com/tutorials/create-agent-extension
- Criar agente de triagem de incidentes de TI com n8n: https://developers.sap.com/tutorials/joule-studio-n8n-workflow-create/

---

## PARTE 5 — Cronograma de 6 semanas

| Semana | Foco | Entregável seu |
|---|---|---|
| 1 | Vocabulário (Parte 1) + Unidade 1 + diferença Joule/Joule Work/Joule Studio | Saber explicar os 3 pilares da plataforma |
| 2 | Unidade 2 (o que é Joule Studio) + diferença Agent vs Skill + governança | Saber explicar os 3 pilares do Joule Studio e Agent vs Skill |
| 3 | Unidade 3 (criar agentes) + decorar as 6 fases | Saber recitar Intent→PRD→Spec→Solution→Testing→Deployment |
| 4 | Extensões (Instructions/Tools/Hooks + MCP) + Unidade 4 (n8n) | Saber os 3 pontos de extensão e como monta um workflow |
| 5 | Exercícios práticos (todos) no ambiente hands-on | 2+ agentes construídos e documentados |
| 6 | Revisão + treinar a fala do exame (Parte 6) | Ensaiar a demonstração em voz alta |

---

## PARTE 6 — Preparação para o exame falado (crítico, porque é em inglês)

O exame é um **roleplay por voz com uma IA**: ela pede para você mostrar os agentes que construiu e responde perguntas. Como você só fala português, esta é a parte que exige mais treino. Duas opções:
- **Roleplay com IA** (inglês ou espanhol) — escolha o idioma em que você se sentir menos inseguro.
- **Vídeo gravado** (só inglês) — pode ser mais confortável, porque você prepara a fala antes.

**Como treinar mesmo sem falar inglês:**
1. Para cada agente que você construiu, escreva **em português** o que ele faz e por quê.
2. Traduza para inglês frases curtas e ensaie em voz alta. Modelo de frases úteis:
   - "This agent solves [business problem]." = "Este agente resolve [problema de negócio]."
   - "I started by describing the intent in natural language." = "Comecei descrevendo a intenção em linguagem natural."
   - "The six phases are Intent Analysis, PRD, Specification, Solution, Testing, and Deployment."
   - "I extended the SAP-delivered agent using Instructions, Tools, and Hooks."
   - "Tools connect to external systems through the Model Context Protocol (MCP)."
   - "I chose this skill because the task is simple and repeatable; the agent handles the multi-step reasoning."
3. Grave-se falando e repita até sair fluido. Você não precisa ser fluente em inglês — precisa **reconhecer a pergunta e explicar seu trabalho** com frases decoradas.

**Checklist técnico antes do exame:** teste microfone, internet e navegador conforme as exigências da SAP. Leia **todas** as instruções do exame antes de começar.

**Regras de retentativa:** até 4 tentativas em 12 meses, com 24h de intervalo entre elas. Se reprovar 4 vezes, espera 12 meses.

---

## PARTE 7 — Checklist de progresso

- [ ] Li e entendi o vocabulário (Parte 1)
- [ ] Unidade 1: sei explicar os 3 pilares da SAP Business AI Platform (Build / Contextualize & Reason / Govern)
- [ ] Unidade 2: sei o que é o Joule Studio e seus 3 pilares (Intent-Based / Business Context / Trusted Governance)
- [ ] Sei a diferença entre Agent e Skill ("Skills são as ferramentas que os Agents usam")
- [ ] Sei os 4 tipos de projeto (Agent / n8n Workflow / Application / Extension)
- [ ] Unidade 3: decorei as 6 fases (Intent Analysis → PRD → Specification → Solution → Testing → Deployment)
- [ ] Extensões: sei os 3 pontos (Instructions / Tools / Hooks) e que Tools usam MCP
- [ ] Unidade 4: sei como se monta um workflow n8n (Idea Board + canvas + trigger node)
- [ ] Fiz TODOS os exercícios práticos no ambiente hands-on
- [ ] Documentei cada agente (o que faz, caso de negócio, resultado, por quê)
- [ ] Treinei a explicação falada em inglês/espanhol
- [ ] Fiz o checklist técnico (microfone/internet/navegador)
- [ ] Verifiquei elegibilidade para a tentativa gratuita
- [ ] Agendei/fiz o exame

---

## Fontes (todas oficiais SAP, exceto onde indicado)
- Trilha: https://learning.sap.com/learning-journeys/developing-with-joule-studio
- Curso Introducing Joule Studio: https://learning.sap.com/courses/introducing-joule-studio
- Certificação: https://learning.sap.com/certifications/sap-certified-joule-studio-developer
- Lições (o que é Joule Studio, construir agente, n8n, extensões): learning.sap.com (links nas respectivas seções)
- FAQ tentativa gratuita: https://learning.sap.com/helpcenter/certification-support/free-joule-studio
- Guia de exame (fonte de terceiro, para referência): https://theexamquestions.com/blog/c-jsd-sap-exam-guide

> Nota: conteúdos reformulados em português a partir do material oficial em inglês, para fins de estudo.
