# team-os

### Pack de orquestração para Claude Code Agent Teams — *by João Guirunas*

**O team-os transforma o Claude Code num time de especialistas.** São **132 agentes e 144 skills** em **17 squads** (Dev, Sites, SEO, Security, Social — estúdio comum, Instagram, TikTok, YouTube, LinkedIn, Traffic, PM, Sales, Brand, Finance, Legal, Robotics e Oficina do Livro), prontos para trabalhar em paralelo com o recurso **Agent Teams** do Claude Code. Cada agente tem um papel com fronteira clara (quem planeja, quem produz, quem aprova, quem publica), uma memória compartilhada que persiste entre sessões e regras de qualidade embutidas.

**Para quem é:** quem já usa o Claude Code (no app, aba **Code**, ou no terminal) e quer tocar vários projetos com times de IA em vez de uma conversa só — produto e software, sites, conteúdo orgânico e tráfego pago, propostas comerciais, marca, financeiro e jurídico do dia a dia. Serve para quem trabalha sozinho, para agências e consultorias com vários clientes e para equipes que querem um método repetível. Você não precisa saber criar agentes: instala as squads que o projeto pede e conversa em português.

> Este repositório é o **CT — Centro de Treinamento**, a **fonte da verdade** do pack: agentes e skills são editados **aqui**, auditados com `/team-os-creator *audit` e levados aos projetos com `/team-os-creator *propagate`. Nunca edite agentes direto num projeto.

---

## Comece em 5 minutos

1. Tenha o Claude Code (app, aba **Code**, ou terminal), `git`, `bash` e `python3` — confira com `bash .claude/skills/team-os-creator/scripts/preflight.sh` depois do clone.
2. Clone: `git clone https://github.com/joaoguirunas/team-os.git "0 | Centro de Treinamento"` (ao lado das pastas dos seus projetos).
3. Abra o CT no Claude Code e rode `/team-os-creator *install`: escolha o projeto e as squads, confira o preview e dê o OK.
4. Abra a pasta do **projeto** e rode `/team-os` (a 1ª vez pode pedir uma sessão nova para ativar o Agent Teams).
5. Diga o objetivo em português; a `/team-os` propõe um time pequeno e só cria algo com o seu OK.
6. No fim da rodada ela grava o `RETOMADA.md`; amanhã, `/team-os *retomar` continua de onde parou.
7. Pouca energia hoje? `/team-os *tdah` deixa as respostas curtas e diretas (vale em todos os projetos).
8. Quer ver tudo ao vivo? `/sala-de-controle` no CT abre o painel (`127.0.0.1:8787`). Detalhes: [Instalar e atualizar](#instalar-e-atualizar) · English: [README.en.md](./README.en.md).

**Onde roda:**

| Sistema | Pack (agentes, skills, hooks, `*install`) | Sala de Controle / Ganga |
|---|---|---|
| macOS | Completo | Completo (voz, palmas, ícone na barra de menus) |
| Linux | Completo (CI em `ubuntu-latest`) | Parcial — painel e leitura das sessões; sem a voz/palmas da Ganga |
| Windows (WSL) | Completo dentro do WSL (Ubuntu); sem WSL não há suporte | Parcial, como no Linux; o app fica no Windows e o pack no WSL |

**Sala/Ganga: macOS completo, Linux parcial.** O CI roda os testes do pack em `ubuntu-latest` e `macos-latest`.

---

## Como o pack se organiza

Três skills fazem o pack funcionar. Uma vai para todo projeto; duas ficam só no CT.

| Peça | Onde mora | O que faz |
|---|---|---|
| **`/team-os`** | Em **todo projeto** (o `*install` leva) | Bootstrap e orquestração da sessão. É o 1º comando de cada sessão: liga o Agent Teams, roda o **Discovery Engine** (lê o código e monta a smart-memory na 1ª vez), pergunta o objetivo, propõe o time do tamanho do trabalho e cria as tasks. Tem `*grill` (sabatina para objetivo vago), `*compact` (enxuga a memória), `*tdah` (respostas curtas, ação primeiro, sem jargão) e sugere automações sem aplicar nada sem OK. → [§3](#3-skill-principal-team-os) |
| **`/team-os-creator`** | **Só no CT** | A factory do pack. O **Command Center** mostra cada projeto da pasta pai (team-os instalada? agentes? desatualizado?) e oferece criar, atualizar, instalar e organizar. Comandos: `*create`/`*squad`, `*audit`, `*install`, `*propagate`, `*update`, `*painel` (mapa do pack em `127.0.0.1:8788`), `*migrate-social`, `*migrate-sala` e `*feedback`. → [§4](#4-skill-principal-team-os-creator) |
| **`/sala-de-controle`** | **Só no CT** | O lugar único de comando. Enxerga **todas as sessões do Claude Code da máquina**, sabe a etapa de cada projeto pela smart-memory dele, despacha cada pedido para a sessão certa e abre o **painel dos agentes em produção** (`127.0.0.1:8787`). Lê e roteia, **nunca executa em outro projeto**; a memória dela fica no CT, fora do git. → [§6](#sala-de-controle--sala-de-controle-mora-no-ct) |

```mermaid
flowchart LR
    GH["GitHub — pack oficial"] -- "*update" --> CT

    subgraph CT["CT — Centro de Treinamento (fonte da verdade)"]
        PK[("132 agentes · 144 skills · 17 squads")]
        CR["/team-os-creator<br/>cria · audita · instala · propaga"]
        SC["/sala-de-controle<br/>lê sessões · despacha · painel 8787"]
        CR --- PK
    end

    CR -- "*install / *propagate" --> PA
    CR -- "*install / *propagate" --> PB

    subgraph PA["Projeto A — ex.: site"]
        A1["/team-os"] --> A2["squads sites + seo"]
        A2 --> A3[("smart-memory")]
    end

    subgraph PB["Projeto B — ex.: marketing"]
        B1["/team-os"] --> B2["squads social + instagram + traffic"]
        B2 --> B3[("smart-memory")]
    end

    SC -. "lê sessões e etapa" .-> PA
    SC -. "despacha pedido" .-> PB
```

Em volta dessas três peças, quatro mecanismos valem para todos os agentes:

- **Native Teams Protocol** — o contrato que todo agente carrega, byte a byte igual: a smart-memory é a fonte da verdade, o trabalho passa pela TaskList nativa, os agentes conversam direto entre si (peer-to-peer), ninguém cria sub-time e ninguém trava o computador do usuário com processo pesado (mede antes com `/machine-resources`). → [§1](#1-conceitos-fundamentais) · [§8](#8-modelo-de-coordenação)
- **Smart-memory** — `docs/smart-memory/` em cada projeto, no formato do Obsidian (frontmatter, wikilinks, tags). Leitura em camadas: cada agente lê o índice, o `DIGEST.md` da sua área e as stories ativas, nunca pastas inteiras; o frio vai para `_archive/` com `*compact`. → [§11](#11-estrutura-do-repositório)
- **Hooks de qualidade e de economia de tokens** — 18 hooks: push só pelo devops, task vaga recusada, publicação/envio/pagamento só com PASS e confirmação do usuário, leitura de memória com orçamento, mensagem entre agentes curta, aviso de contexto grande e o modo TDAH (respostas curtas). → [§10](#10-hooks-de-qualidade)
- **Política de modelos Econômica** — a sessão principal é para planejar: os 20 agentes de planejamento (arquitetos, planejadores, estrategistas) usam `inherit` e seguem o modelo dela (Fable/Opus só aqui); os 112 de execução e QA ficam fixos em `sonnet`; tarefa simples vai em `haiku` no spawn. → [§9](#9-política-de-modelos-econômica)

---

## Por que team-os?

Times de IA superam uma sessão única quando o trabalho tem partes independentes. O team-os transforma isso em algo pronto pra usar:

- **Paralelismo real** — várias sessões trabalham ao mesmo tempo, cada uma com seu próprio context window. Research, review e features divididas por módulo terminam em uma fração do tempo de uma sessão sequencial.
- **Especialização com autoridade clara** — 132 papéis prontos, com fronteiras explícitas (quem cria story, quem dá veredicto de QA, quem faz `git push`). Sem sobreposição, sem agente pisando no outro.
- **Coordenação autônoma** — comunicação peer-to-peer + TaskList compartilhada + self-claim. Os teammates se organizam sozinhos; o lead orquestra em vez de microgerenciar.
- **Memória que persiste** — smart-memory em formato Obsidian acumula arquitetura, decisões, stories e QA entre sessões. O time não recomeça do zero.
- **Qualidade embutida** — hooks (`block-git-push`, gates de task), QA com veredicto formal PASS/CONCERNS/FAIL/WAIVED e plan mode obrigatório em mudanças de risco (schema, auth, CI/CD).
- **Custo sob controle** — política de modelos **Econômica**: só o planejamento usa o modelo da sua sessão; quem executa e revisa roda em `sonnet` (e `haiku` no que é simples), mesmo quando você planeja em Opus ou Fable.
- **Reuso instantâneo** — `/team-os-creator *install` leva squads + skills + smart-memory para qualquer projeto. Uma fonte da verdade, propagação controlada.
- **Menos context-rot** — cada agente é isolado: exploração e logs ficam no context dele, não no seu.

---

## Índice

- [Comece em 5 minutos](#comece-em-5-minutos) — 8 passos e a tabela macOS / Linux / Windows (WSL)
- [Como o pack se organiza](#como-o-pack-se-organiza) — `/team-os`, `/team-os-creator`, `/sala-de-controle` e o diagrama
- [Por que team-os?](#por-que-team-os)
- [O que mudou na v2.9 e v2.10](#o-que-mudou-na-v29-e-v210)
- [Squads](#squads) — as 17 squads, personas e como combinar
- ⭐ [the team-os Method](#-the-team-os-method) — a metodologia
- [Instalar e atualizar](#instalar-e-atualizar) — baixar, instalar, [conta ou máquina nova](#conta-ou-máquina-nova), `*update`, onde ficam os meus agentes
1. [Conceitos fundamentais](#1-conceitos-fundamentais)
2. [Pré-requisitos e setup](#2-pré-requisitos-e-setup) — [Requisitos de máquina](#requisitos-de-máquina) · [MCPs por squad](#mcps-por-squad)
3. [Skill principal: `/team-os`](#3-skill-principal-team-os)
4. [Skill principal: `/team-os-creator`](#4-skill-principal-team-os-creator)
5. [Os 132 agentes e suas skills](#5-os-132-agentes-e-suas-skills) — catálogo em [docs/catalogo-agentes.md](./docs/catalogo-agentes.md)
6. [Catálogo completo de skills](#6-catálogo-completo-de-skills) — as 144, em [docs/catalogo-skills.md](./docs/catalogo-skills.md) · [Sala de Controle](#sala-de-controle--sala-de-controle-mora-no-ct)
7. [Tutorial passo a passo](#7-tutorial-passo-a-passo)
8. [Modelo de coordenação](#8-modelo-de-coordenação)
9. [Política de modelos (Econômica)](#9-política-de-modelos-econômica)
10. [Hooks de qualidade](#10-hooks-de-qualidade)
11. [Estrutura do repositório](#11-estrutura-do-repositório)
12. [Troubleshooting](#12-troubleshooting)
13. [Manutenção do CT](#13-manutenção-do-ct)
- [Licença](#licença)

---

## O que mudou na v2.9 e v2.10

- **Retomada:** `*handoff`, `*retomar` e `*planejar` gravam e leem o `docs/smart-memory/RETOMADA.md`; sessão ou conta nova continua pelo arquivo, sem depender do histórico da conversa (sessão longa custa caro: cada turno relê tudo).
- **Custo:** `/team-os *custo` mostra o gasto por projeto e sessão (`session-cost.py`), avisa quando o modelo não tem preço conhecido; o fim de cada rodada traz 1 linha de custo.
- **Saúde da memória:** `weigh-memory.sh` e `*compact` pesam a smart-memory, apontam DIGEST vazio, inbox velho e mídia, e movem (nunca apagam) o frio para `_archive/`.
- **Travas:** os hooks voltam a funcionar em pastas com espaço ou `|` no nome; novos guards de modelo de subagente e de mídia na smart-memory; gates de task calibrados; contexto longo avisa antes de ficar caro ([§10](#10-hooks-de-qualidade)).
- **Ganga:** fala quando uma tarefa termina, mostra o estado do trabalho sem a tela aberta e entra desligada até você ligar (`/sala-de-controle *ganga on`).
- **Distribuição:** README em camadas (este começo + catálogos em `docs/`), `preflight.sh`, registro automático do título de sessão no `*install` e checagem de link morto no CI.

---

## Squads

Cada projeto recebe só as squads de que precisa (`/team-os-creator *install --squads sites,seo`, por exemplo). As 17 squads, com as personas dos agentes na ordem do preset — os perfis completos estão em [§5](#5-os-132-agentes-e-suas-skills) e na página [`docs/agentes.html`](./docs/agentes.html):

| Squad | Papel | Agentes (personas) | Como entra no projeto |
|---|---|---|---|
| **`dev`** (12) | Software complexo (SaaS): arquitetura, front, back, dados/BI, hardening, QA e devops | Lyra, Zael, Vela+Astra, Nova, Rex, Sera, Kron, Axis, Grav, Byte, Kairo, Sigma | Base (projeto de software); combine com `security` |
| **`sites`** (10) | Sites e landing pages em Next.js ou Astro, do UX ao deploy | Zael-S, Lyra-S, Vela-S, Nova-S, Rex-S, Sera-S, Kron-S, Axis-S, Grav-S, Byte-S | Base (site); combine com `seo` e/ou `security` |
| **`seo`** (15) | Auditoria e otimização de busca, inclusive busca por IA — audita e recomenda, não implementa | THOTH, PTAH, NEITH, KHNUM, GEB, SHU, NUT, HORUS, HEKA, BASTET, ANUBIS, HAPI, SESHAT, WADJET, MAAT | Add-on de `sites` (handoff do fix para a squad sites) |
| **`security`** (7) | Segurança de aplicação: ameaças, appsec, código gerado por IA, segredos, privacidade e incidentes | MIMIR, HEIMDALL, HUGIN, VÁR, FRIGG, VIDAR, FORSETI | Add-on de `dev` ou `sites` (dev/sites corrige) |
| **`robotics`** (10) | Robótica, automação e IoT com qualquer placa (Arduino, ESP32, Pico, STM32, Raspberry Pi): plano por etapas, eletrônica e energia, firmware, controle, ROS 2, conectividade, mecânica, bancada e QA com gates de segurança elétrica | JAZARI, HERON, VOLTA, ADA, BROOKS, MORAVEC, MARCONI, LEONARDO, FARADAY, ASIMOV | Base (projeto físico); combine com `security` se o dispositivo vai para a rede |
| **`book`** (11) | **Oficina do Livro** — não ficção e ficção — do mercado à loja: pesquisa de mercado, sumário, pesquisa com fonte, capítulos na voz do autor, edição, revisão, capa, ilustração, diagramação, ISBN e KDP, QA com gates | CAMPBELL, CARNEGIE, HYPATIA, MACHADO, PERKINS, HOUAISS, MUNARI, ZIRALDO, GARAMOND, LOBATO, BORGES | Base (projeto de livro); o kit de lançamento alimenta instagram, linkedin, youtube e traffic |
| **`social`** (3) | Estúdio comum de produção: arte, foto e vídeo, só sob brief — não aprova nem publica | AEON, IRIS, FLUX | Add-on de `instagram`, `tiktok`, `youtube` e/ou `linkedin` (sozinha não tem gate) |
| **`instagram`** (3) | Instagram, página do Facebook e Threads: pauta, copy, DM/ManyChat e publicação via Meta | VERA, LYRIS, PULSE | Plataforma; instale com `social` |
| **`tiktok`** (3) | TikTok orgânico: pauta, sons em alta, roteiro nativo e pacote de upload | RIFF, BEAT, LOOP | Plataforma; instale com `social` |
| **`youtube`** (3) | Canal do YouTube: pauta de 90 dias, roteiro longo e Shorts, pacote e leitura do canal | KAIROS, ECHO, ORBIT | Plataforma; instale com `social` |
| **`linkedin`** (3) | LinkedIn B2B, perfil pessoal e página: posts, PDF, artigos e pacote de publicação | STRATA, QUILL, RELAY | Plataforma; instale com `social` |
| **`traffic`** (10) | Tráfego pago em Google, Meta e TikTok: estratégia, criativo, setup, QA e atribuição | Axar, Lyrath, Bytax, Florix, Koprath, Pixrek, Gorix, Zukar, Tokris, Gathar | Base; usa o estúdio `social` para criativo quando instalado |
| **`pm`** (10) | Gestão de projetos e portfólio: demandas, sprints, operação diária, reuniões e QA de entregas | Zynath, Serak, Nexar, Draketh, Varek, Faelor, Aevon, Eshara, Lyrith, Thyron | Base (operação e portfólio) |
| **`sales`** (8) | Propostas e apresentações comerciais: intake, tese, números com fonte, copy, PDF e follow-up | ATLAS, ATHENA, DAEDALUS, LIBRA, CALLIOPE, HELIOS, ARGUS, PEITHO | Base (comercial) |
| **`brand`** (8) | Reposicionamento de marca: pesquisa, plataforma, voz, identidade visual, medição e implantação | SIRIUS, POLARIS, ORION, LYRA, AURORA, VEGA, ALTAIR, RIGEL | Base; o kit de marca alimenta sites, social, traffic e sales |
| **`finance`** (8) | Gestão financeira: conciliação, fechamento, caixa de 13 semanas, cobrança, fiscal e relatório | NILO, AMAZONAS, DANUBIO, GANGES, TEJO, RENO, SENA, TIGRE | Base (back-office) |
| **`legal`** (8) | Jurídico do dia a dia: pesquisa, postura, minutas, registro de contratos, LGPD e conflitos | VERITAS, PRUDENTIA, LEX, CONCORDIA, FIDES, CLEMENTIA, AEQUITAS, IUSTITIA | Base (back-office) |

**Regra das squads de plataforma.** Conteúdo orgânico é dividido em um **estúdio comum** e quatro squads de plataforma:

- **`social`** é o estúdio — AEON (arte e Key Visual, via Stitch), IRIS (foto com IA, via Freepik) e FLUX (vídeo com ffmpeg e avatar HeyGen). Produz só sob brief de uma plataforma com pauta aprovada (ou do `traffic-strategist`, para anúncio); nunca aprova nem publica.
- **`instagram`** (VERA · LYRIS · PULSE, inclui Facebook e Threads), **`tiktok`** (RIFF · BEAT · LOOP), **`youtube`** (KAIROS · ECHO · ORBIT) e **`linkedin`** (STRATA · QUILL · RELAY) seguem o mesmo trio: o **strategist** define a pauta e é o gate (PASS/CONCERNS/FAIL escrito), o **content** escreve, o **publisher** publica ou monta o pacote para você subir — sempre com PASS **e** a sua confirmação.
- **Aprovação não se transfere entre plataformas:** uma peça aprovada no Instagram passa de novo pelo gate do TikTok antes de ir para lá.
- **Impulsionar é sempre da squad `traffic`:** boost na Meta é do `traffic-meta`, Spark Ads do `traffic-tiktok`, anúncio no YouTube do `traffic-google`. Os publishers orgânicos nunca gastam.

Projetos de antes dessa divisão (squad `social` antiga, com strategist/content/publisher) migram com `/team-os-creator *migrate-social` — simula primeiro, aplica só com OK.

---

## ⭐ the team-os Method

A metodologia que torna o pack repetível para a sua equipe e seus mentorados. São **duas camadas** e **7 fases**.

### Duas camadas

```
CAMADA 1 — CT (configuração e manutenção, no command center)
  abre `claude` (puro) na pasta do CT
   └─ /team-os-creator  →  escaneia os projetos irmãos e mostra status (team-os? agentes? drift?)
        ├─ [1] Criar equipe       → novos agentes/squad (Native Teams Protocol + smart-memory + skills + modelo híbrido)
        ├─ [2] Atualizar equipes  → propaga o drift para os projetos
        ├─ [3] Instalar equipe    → instala squad + skills + team-os num projeto
        └─ [4] Organizar pastas   → árvore negócio → projeto → squads, o que está fora do padrão e a proposta
   → cada projeto passa a ter: agentes + skills + /team-os  (NUNCA team-os-creator)

CAMADA 2 — Projeto (execução, toda sessão de trabalho)
  abre `claude agents` (agent view)
   └─ /team-os  (SEMPRE o 1º comando da sessão)
        ├─ valida Agent Teams nativo
        ├─ sem smart-memory? → Discovery: lê o codebase e a constrói ANTES de começar
        └─ organiza o time com paralelismo máximo e dispara a execução
```

### As 7 fases

| # | Fase | O que acontece | Onde |
|---|---|---|---|
| 1 | **Setup** | Instalar a squad no projeto via `/team-os-creator *install` (uma vez por projeto). | CT |
| 2 | **Bootstrap** | `/team-os` no início de **toda** sessão — valida o ambiente de Agent Teams nativo. | Projeto |
| 3 | **Discovery** | Sem smart-memory? O team-os lê o codebase real e **constrói a smart-memory populada** antes de qualquer trabalho. | Projeto |
| 4 | **Team Design** | Objetivo → mapeia **workstreams independentes** → spawna o time certo (**comece com 3-5**, 1 por workstream independente, sem teto fixo), com ownership exclusivo de arquivos — onde o ownership não é disjunto, serializa com task dependencies. | Projeto |
| 5 | **Parallel Execution** | TaskList compartilhada + self-claim + comunicação **peer-to-peer** entre teammates. | Projeto |
| 6 | **Sync & QA** | Veredictos formais (PASS/CONCERNS/FAIL/WAIVED), gates por hook, hardening. | Projeto |
| 7 | **Memory & Ship** | Cada agente grava findings na smart-memory; DevOps faz push/PR/release. | Projeto |

### Princípios

- **Paralelismo é o default, sem teto fixo.** O limite não é um número mágico — é **independência real** (ownership de arquivos disjunto) + budget de tokens. N módulos independentes → N agentes, seja 5 ou 15.
- **Smart-memory é o cérebro compartilhado.** Todo agente lê ao iniciar e grava ao concluir. O time nunca recomeça do zero.
- **Autoridade clara, sem sobreposição.** Quem cria story, quem dá veredicto, quem faz push — cada papel tem fronteira explícita.
- **Uma fonte da verdade.** Tudo nasce no CT e é propagado; nunca se edita agente direto no projeto.

---

## Instalar e atualizar

Esta seção é para quem **usa** o pack. (Quem mantém o pack oficial tem outro ciclo: [MAINTAINERS.md](./MAINTAINERS.md).)

### Do zero ao time rodando

**Pré-requisitos:** o app do Claude com a aba **Code** (ou o Claude Code no terminal), um plano com Agent Teams, e `git`, `bash` e `python3` na máquina. Você **não** precisa configurar o Agent Teams: o `*install` e a `/team-os` fazem isso.

A ideia em uma linha: o **CT** (o clone deste repositório) é onde você monta e mantém as equipes; os **projetos** são onde elas trabalham.

#### 1. Crie a pasta pai e as pastas dos projetos

Uma pasta pai (o nome é livre, por exemplo `Projetos`) guarda o CT e todos os seus projetos, lado a lado. Projetos podem ficar soltos ou agrupados por negócio.

```
Projetos/
├── 0 | Centro de Treinamento/   ← o clone do team-os (passo 2) — também é a Sala de Controle
├── projeto-a/
└── Minha Empresa/
    ├── Minha Empresa | Site/
    └── Minha Empresa | Comercial/
```

**Por quê:** o CT enxerga os projetos olhando a pasta onde ele mesmo está. **Você deve ver:** a pasta pai com as pastas dos projetos dentro.

#### 2. Clone o team-os dentro da pasta pai

Num terminal aberto na pasta pai (ou pedindo ao Claude, na aba Code, com a pasta pai aberta):

```bash
git clone https://github.com/joaoguirunas/team-os.git "0 | Centro de Treinamento"
```

O nome da pasta é livre; o `0 |` só faz o CT aparecer primeiro na lista. Sem git, baixe o `.zip` do GitHub e descompacte no mesmo lugar.

**Por quê:** o clone é o CT, a fonte da verdade dos agentes e das skills. **Você deve ver:** a pasta do CT ao lado das pastas dos projetos.

> Seus projetos estão em outro lugar? Crie, na raiz do CT, um arquivo `.team-os-root` com o caminho da pasta pai (uma linha). Ele fica fora do git.

#### 3. Abra o CT e rode o Command Center

No app do Claude, abra a pasta do CT na aba Code e rode:

```
/team-os-creator
```

**Por quê:** o CT é a camada de configuração. Aqui você cria, instala e atualiza equipes; não trabalha nos projetos. **Você deve ver:** uma tabela com cada projeto (team-os instalada, nº de agentes, smart-memory, desatualizado ou em dia) e quatro ações: Criar, Atualizar, Instalar, Organizar.

#### 4. Instale a equipe de cada projeto

Ainda no CT:

```
/team-os-creator *install
```

Ou em linguagem natural: *"instale a squad sites no projeto-a"*. Ele pergunta o projeto e as squads, mostra exatamente o que vai copiar e só age depois do seu OK.

Cada projeto recebe **só as squads de que precisa**, uma ou mais: `dev`, `sites`, `social`, `instagram`, `tiktok`, `youtube`, `linkedin`, `traffic`, `pm`, `sales`, `brand`, `finance`, `legal`, `seo` e `security`. As de auditoria entram como complemento: um site com SEO é `sites,seo`; um app com banco e login é `dev,security`. A `social` é o **estúdio comum** (design, foto, vídeo) e não tem gate próprio: instale-a junto de ao menos uma squad de plataforma — ex.: `social,instagram` ou `social,youtube,linkedin`. O `*install` sugere a combinação pelos sinais do projeto.

**Por quê:** cada projeto só carrega o time que vai usar. **Você deve ver:** o preview (agentes, skills, hooks) antes de confirmar. Depois, o projeto tem `.claude/agents/`, `.claude/skills/` (com a `team-os`), os hooks e o Agent Teams já ativado.

#### 5. Ligue o time no projeto

Abra a pasta do **projeto** no app (aba Code) e rode:

```
/team-os
```

Na primeira vez:

- se o Agent Teams ainda não estiver ativo nesta sessão, a `/team-os` avisa: feche e abra uma sessão nova (só acontece uma vez);
- ela lê o código do projeto e monta a **smart-memory** (`docs/smart-memory/`), a memória compartilhada da equipe.

Depois ela pergunta o objetivo da sessão e propõe um time do tamanho do trabalho (começa com 3 a 5 agentes e cresce se houver trabalho paralelo de verdade). **Nada é criado sem o seu OK.**

Com o time rodando, o **agent panel** aparece abaixo do prompt: ↑↓ navegam, Enter abre, Esc interrompe, `x` para, Ctrl+T mostra as tasks. Sessões em segundo plano ficam no **Agent view** (`claude agents`). A diferença: o agent panel mostra os teammates desta sessão; o Agent view lista sessões independentes.

**Você deve ver:** a proposta de time e, depois do OK, os agentes trabalhando no agent panel.

#### 6. (Opcional) Abra a Sala de Controle

Um lugar único para mandar pedidos para todos os projetos e ver o que cada sessão está fazendo. A Sala **mora no próprio CT**: não há pasta separada nem instalação.

Abra uma sessão nova **no CT** (deixe-a dedicada à Sala; outras sessões no CT seguem cuidando do pack) e rode:

```
/sala-de-controle
/sala-de-controle *organizar
```

**Você deve ver:** no `/sala-de-controle`, o panorama curto de todas as sessões e projetos e o painel ao vivo aberto no navegador do Claude (`127.0.0.1:8787`), com cada sessão, seus agentes por estado (ativo, aguardando, parado, precisa de você) e o consumo de tokens; no `*organizar`, a árvore negócio → projeto → squads com o que está fora do padrão.

> Já tinha uma pasta `1 | Sala de Controle` de versões antigas? O `/team-os-creator` avisa e sugere `migrate-sala-to-ct.sh` (simulação primeiro; com `--apply` a memória vai para o CT e a pasta antiga para a Lixeira). Detalhes em [§6 — Sala de Controle](#sala-de-controle--sala-de-controle-mora-no-ct).

#### 7. Mantenha tudo atualizado

| Comando (no CT) | O que faz |
|---|---|
| `/team-os-creator` | Mostra quais projetos estão desatualizados em relação ao CT |
| `/team-os-creator *update` | Traz a versão nova do pack para o seu CT, sem perder agentes, skills ou edições suas (detalhes abaixo) |
| `/team-os-creator *propagate` | Leva as mudanças do CT para os projetos, só nas squads que cada um já tem; se você editou um arquivo no projeto, ele pergunta antes de trocar |
| `/team-os-creator *audit` | Confere se os agentes e as skills do CT seguem o padrão (rode depois de criar ou editar) |

O `*propagate` não faz commit nos projetos: as mudanças ficam esperando o commit na sessão de cada projeto.

### Conta ou máquina nova

Trocou de conta do Claude ou de computador? Em 1 passo o time volta:

1. **Instale de novo:** abra o CT (clone o repositório de novo, se for outra máquina) e rode `/team-os-creator *install` no projeto. Ele copia agentes, skills e hooks, mescla o `settings.json` do projeto sem apagar o que é seu e registra o título de sessão (`team-os-session-title.sh`) no `~/.claude/settings.json` da conta nova, com backup do arquivo antes (`.bak-session-title`) e sem duplicar se já estiver lá.
2. **Modo TDAH (opcional):** `/team-os *tdah` — preferência da pessoa, não do projeto; precisa ser ligada de novo em conta nova.
3. **Retome pelo arquivo, não pela conversa:** `docs/smart-memory/RETOMADA.md` fica no projeto e diz o que foi feito, o que falta e o próximo passo. Abra a pasta do projeto e rode `/team-os *retomar`: ele lê o `RETOMADA.md` e as stories ativas e re-spawna só os agentes necessários, com o seu OK.
4. **Auto-memória da conta antiga (opcional):** `bash .claude/skills/team-os/scripts/export-auto-memory.sh` só **lista** o que há na auto-memória do Claude para o projeto e propõe quais notas virariam `docs/smart-memory/decisions/`. Nunca move nem apaga: você aprova item a item e copia o que quiser.

Dependências faltando? `bash .claude/skills/team-os-creator/scripts/preflight.sh` diz o que instalar (python3, git, bash).

### Como atualizar o pack (`*update`)

A cada versão nova, o pack ganha agentes, skills e correções. Para trazer isso para a sua pasta **sem perder nada que é seu**, abra o Claude Code na pasta do CT e rode:

```
/team-os-creator *update
```

Passo a passo:

1. **Ele só olha primeiro.** Compara a sua versão com a mais nova publicada e mostra, em poucas linhas, o que mudou e quantos arquivos serão atualizados. Nada é alterado nessa etapa.
2. **Você confirma uma vez.** Sem o seu "pode atualizar", nada acontece.
3. **Ele baixa a versão nova, confere cada arquivo** (se algum não bater com o que foi publicado, ele para e não altera nada) e só então troca os arquivos, um a um.
4. **Guarda uma cópia de segurança** só dos arquivos que trocou, em `.team-os/backups/` (as 3 últimas ficam; as mais antigas vão para a Lixeira).
5. **Se você tiver editado algum arquivo do pack**, veja abaixo.
6. **Confere tudo no final** (o mesmo `*audit`) e escreve um relatório em `.team-os/update-report.md`.
7. **Oferece levar a versão nova para os seus projetos** (`*propagate`), mostrando antes o que mudaria em cada um.

**O que o `*update` nunca toca:**

- os agentes que **você** criou (`origin: custom`) e as skills que você criou;
- seus presets em `.claude/skills/team-os-creator/presets/custom/`;
- a smart-memory dos projetos (`docs/smart-memory/`), seus arquivos de configuração local (`.claude/settings.local.json`) e o arquivo `.team-os-root`;
- qualquer arquivo seu que não faça parte do pack.

O `*update` também **não mexe no seu git**: não roda `git pull`, não faz commit e não envia nada. O que fazer com o git da sua pasta é decisão sua (se quiser guardar o resultado num repositório seu, você mesmo faz o commit).

**E se eu editei um arquivo do pack?** Ele nunca sobrescreve o seu. Se a versão nova mexeu no mesmo arquivo, o seu continua como está e a versão nova é gravada ao lado, com o nome `<arquivo>.new`. Aí o Claude pergunta, um arquivo por vez, o que você prefere: **manter o meu** (a versão nova é descartada), **usar o novo** (o seu fica guardado em `.team-os/backups/`) ou **ver a diferença** antes de decidir. Se você quiser decidir depois, tudo bem: as pendências continuam anotadas.

**Como desfazer:** peça ao Claude, na pasta do CT, para desfazer a última atualização do pack (por baixo, é `bash .claude/skills/team-os-creator/scripts/update-pack.sh --undo`). Os arquivos trocados voltam ao que eram e os que a atualização tinha acrescentado vão para a Lixeira.

> ⚠️ **Versões anteriores à 2.4.0 não têm `*update`.** Se a sua pasta está numa delas (confira o arquivo `VERSION`; se ele não existir, é uma versão anterior), atualize **uma única vez** com `git pull` dentro da pasta do CT (ou baixando o pack de novo). Dali em diante, use sempre `*update`. Cuidado: o `git pull` pode reclamar se você editou arquivos do pack — nesse caso, guarde uma cópia do que você mudou antes de puxar.

### Onde ficam os meus agentes

Os agentes que você cria com `/team-os-creator *create` (ou `*squad`) nascem como **agentes próprios**: o arquivo em `.claude/agents/` leva `origin: custom` no cabeçalho e o registro fica em `.claude/skills/team-os-creator/presets/custom/custom.yaml`. Você escolhe o nome livremente. Essa pasta e esses agentes são seus: o `*update` nunca os apaga nem os sobrescreve (ele só renova neles o bloco do Native Teams Protocol, que precisa ser igual ao da versão nova). O `*audit` confere os seus agentes com as mesmas regras dos do pack e os conta à parte ("111 do pack + N próprios"). Para levá-los a um projeto, use o `*install`/`*propagate` com a opção `--custom <nomes|all>`.

---

## 1. Conceitos fundamentais

| Conceito | O que é |
|---|---|
| **Agent Teams** | Recurso (experimental) do Claude Code onde várias sessões trabalham em paralelo como um time. Uma sessão é o **lead**; as demais são **teammates**, cada uma com seu próprio context window. |
| **Lead nativo** | A **main session** do Claude Code é o lead — não existe agente "orquestrador". O lead spawna teammates, distribui tasks e sintetiza resultados. |
| **Teammate** | Sessão independente spawnada pelo lead a partir de uma definição em `.claude/agents/`. Comunica-se **peer-to-peer** com outros teammates via `SendMessage`. |
| **Subagent** | Mesma definição rodando como helper dentro de uma sessão (reporta só ao chamador). Os arquivos em `.claude/agents/` servem aos dois modos. |
| **TaskList nativo** | Lista de tasks compartilhada pelo time. Estados `pending → in_progress → completed`, com dependências e **self-claim**. |
| **Smart-memory** | Base de conhecimento persistente em `docs/smart-memory/` (formato Obsidian: frontmatter YAML + wikilinks `[[...]]` + tags). *Source of truth* que todo agente lê ao iniciar e atualiza ao concluir. |
| **Native Teams Protocol** | Contrato que todo agente do CT carrega: smart-memory como fonte da verdade, TaskList nativo, comunicação peer-to-peer, sem nested teams. |
| **Skill** | Conhecimento carregável (`/nome-skill`). Em Agent Teams, skills são carregadas do projeto/usuário (o campo `skills:` do frontmatter é ignorado). |

**Agent Teams vs Subagents:** use **Agent Teams** quando os trabalhadores precisam conversar entre si, dividir um trabalho complexo e se coordenar. Use **subagents** quando você só quer um worker focado que reporta um resultado de volta.

---

## 2. Pré-requisitos e setup

1. **Agent Teams: você não precisa configurar nada.** A ativação já vem no pack:
   - o `*install` grava `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` no `.claude/settings.json` do projeto (via `ensure-settings.sh`, sem sobrescrever nada que já exista);
   - a `/team-os` confere, no início de cada sessão, se o recurso está ativo de verdade e, se faltar, acrescenta a flag também no `~/.claude/settings.json`.

   **Único cuidado:** a flag só vale para sessões abertas **depois** de ela existir. Se a `/team-os` avisar que o Agent Teams não está ativo, feche a sessão e abra uma nova (só acontece na primeira vez).

2. **`teammateMode`** (opcional): default `"in-process"` (todos no terminal principal, agent panel ativo). Use `"auto"` para split panes em tmux/iTerm2. A `/team-os` sugere o ajuste.

3. Agent Teams é experimental e exige plano com suporte ao recurso — ver [limitações oficiais](https://code.claude.com/docs/en/agent-teams#limitations).

### Requisitos de máquina

`bash .claude/skills/team-os-creator/scripts/preflight.sh` confere `python3`, `git` e `bash` e diz o que falta. Os scripts do pack são **bash 3.2-safe** (rodam no bash padrão do macOS e no ubuntu do CI) e não dependem de `jq`.

| Ferramenta | Obrigatória? | Quem usa |
|---|---|---|
| `bash` 3.2+ | Sim | todos os hooks e scripts (`.claude/hooks/`, `team-os/scripts/`, `team-os-creator/scripts/`) |
| `git` | Sim | hooks de push, `scan-ct-projects.sh`, `test-hooks.sh` |
| `python3` | Sim (≥ 3.10 para a skill `seo`) | hooks (tokenização via `shlex`, com fallback em grep), `team-os-creator` (`generate-agents-page.py`), `deep-research`, `ui-ux-pro-max`, `seo` |
| `node` | Opcional | `seo/hooks/run-python-hook.js` (hooks internos da skill `seo`) |
| `gh` (GitHub CLI) | Opcional | agentes `*-devops` (PRs, releases) e a skill `seo-flow` |
| Chromium via Playwright | Opcional | skill `seo` (renderização headless) — baixado pelo `setup` dela |
| `jq` | **Não** | nenhum script exige (`discovery.sh` e `team-os-session-title.sh` fazem o parse sem ele) |

**Setup da skill `seo`** (uma vez por máquina, por projeto — ver a seção "Instalação" em `.claude/skills/seo/SKILL.md`): `"${CLAUDE_PROJECT_DIR}/.claude/skills/seo/scripts/claude-seo" setup` (ou `/seo setup`) cria um venv isolado em `.claude/skills/seo/.venv/`, instala o `requirements.txt` e baixa o Chromium; `/seo doctor` diagnostica. Se o `python3` da máquina for < 3.10, aponte outro com a variável `CLAUDE_SEO_PYTHON` — em `.claude/settings.local.json` (gitignored) ou no `~/.claude/settings.json`, **nunca** no `settings.json` versionado do projeto. `.venv/` e `ms-playwright/` são runtime local: ignorados pelo git e nunca copiados pelo `*install`.

### MCPs por squad

Alguns agentes declaram servidores MCP em `tools:` (fonte da verdade e check do `*audit`: `.claude/skills/team-os-creator/reference/mcp-servers.md`). Servidor ausente na máquina **não quebra o agente** — o Claude Code ignora tools `mcp__*` não conectadas. YouTube, TikTok e LinkedIn não têm servidor de publicação na v1: o `*-publisher` monta o pacote e quem sobe é o usuário.

| Squad | Agente | Servidor (forma curta em `tools:`) |
|---|---|---|
| Instagram / TikTok | `instagram-content`, `tiktok-content` | `mcp__apify` (scraping/research) |
| Instagram | `instagram-publisher` | `mcp__meta` (publicação Instagram/Facebook/Threads + insights — só orgânico; boost é do `traffic-meta`) |
| Social (estúdio) | `social-design` | `mcp__stitch` (Google Stitch, design generativo) |
| Social (estúdio) | `social-photo` | `mcp__freepik` (imagens AI) |
| Social (estúdio) | `social-video` | `mcp__heygen` (avatar/vídeo AI) |
| Dev / Sites / PM | `dev-data-engineer`, `dev-bi`, `sites-data`, `pm-data` | `mcp__supabase` (via skill `data-supabase-patterns`) |
| Traffic | `traffic-google`, `traffic-automation`, `traffic-bi`, `traffic-analyst`, `traffic-qa` | `mcp__google-ads`, `mcp__ga4` / `mcp__analytics-mcp` (via skills `traffic-google-ads-mcp`, `traffic-ga4-mcp`) |

Os agentes citam o **nível do servidor** (`mcp__<server>`, sem `__<tool>`), o que libera todas as ferramentas daquele servidor — nomes de tool mudam entre versões, o nome do servidor não. O prefixo depende de **como** o servidor foi instalado; são três formas:

| Origem | Prefixo da tool | Exemplo |
|---|---|---|
| `claude mcp add <nome>` / `.mcp.json` | `mcp__<nome>__<tool>` | `mcp__stitch__generate_screen_from_text` |
| Plugin (`/plugin install`) | `mcp__plugin_<plugin>_<server>__<tool>` | `mcp__plugin_heygen_heygen__create_video` |
| Conector claude.ai | `mcp__claude_ai_<server>__<tool>` | `mcp__claude_ai_Hey_Gen__create_video_from_avatar` |

Credenciais (token, key, project-ref) nunca vão no agente nem na smart-memory — ficam no `.mcp.json`/env da máquina.

---

## 3. Skill principal: `/team-os`

**Bootstrap e orquestração de sessão.** É **distribuída para todos os projetos** (instalada junto com a squad) — você a carrega no **início de cada sessão** do projeto para coordenar múltiplos agentes em paralelo. No CT ela também existe. (A única skill que NÃO vai para os projetos é a `/team-os-creator`.)

> **Lead Discipline (regra dura):** com `/team-os` ativo, a sessão principal é **orquestrador puro** — nunca escreve código, pesquisa ou redige entregável sozinha. Para qualquer ação de trabalho ela **spawna um agente e fica livre** (monitorando, roteando, sintetizando). 1 tarefa = 1 agente, até as pequenas.

> **Team Persistence (regra dura):** o lead **nunca encerra o time sozinho**. Terminou uma rodada? Sintetiza, mantém os teammates vivos e **pergunta se há mais tasks** — só encerra quando você pede. E lembre: linha some do painel após ~30s = idle (agente **vivo**, não encerrado); reative com `SendMessage` pelo nome.

### O que ela faz, em fases
1. **Scan silencioso** — lê `settings.json` (env + teammateMode), mapeia `.claude/agents/`, lê `docs/smart-memory/INDEX.md`, **pesa a smart-memory** (`weigh-memory.sh`) e roda `TaskList`.
2. **Dashboard de abertura** — mostra status do ambiente e pergunta o **objetivo da sessão**.
3. **Correções automáticas** — injeta `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` se faltar, sugere `teammateMode`, oferece bootstrap da smart-memory.
4. **Análise do objetivo** — classifica o trabalho (research / implementação / review / mixed) e mapeia o paralelismo real.
5. **Dimensionamento** — **1 workstream independente = 1 agente**, sem teto fixo: comece com 3-5 e escale conforme a independência real do trabalho (ownership de arquivos disjunto); research adversarial = 3-5 pesquisadores.
6. **Proposta de time** — agentes, ownership exclusivo de paths, plan mode onde há risco, skills por agente, modelo sugerido.
7. **Orquestração** — cria as tasks no TaskList com dependências e orienta o spawn.

### Comandos
```
/team-os                → bootstrap completo da sessão
/team-os *env           → só verificar/corrigir settings.json
/team-os *memory        → status/bootstrap da smart-memory
/team-os *compact       → compactação integral (mecânica + archivist), 1 confirmação; --auto sem confirmação
/team-os *tasks         → mostrar a task list atual
/team-os *spawn {desc}  → proposta de time para {desc} (pula o scan)
/team-os *grill {obj}   → modo sabatina: perguntas em rodadas, cada uma com resposta recomendada (objetivo vago ou grande)
/team-os *status        → dashboard do time atual
/team-os *tdah          → modo TDAH: respostas curtas, ação primeiro, sem jargão — vale em todos os seus projetos até *tdah off
```

### Modo TDAH (`*tdah`)
Para quem tem TDAH ou só quer ler menos. Ligado, toda resposta ao usuário: começa pela ação ou decisão, mostra no máximo 5 itens, até 3 passos com tempo e quem faz, diz em que passo estamos, sem jargão técnico e sem "Ótima pergunta"/"Qualquer coisa me avise". Decisão vem como ★ 1 recomendação + até 2 alternativas. Sai do formato só para explicar quando você pede, antes de ação sem volta e quando o mesmo erro se repete. Arquivos, smart-memory e mensagens entre agentes continuam completos. Fica ligado entre sessões e em todos os projetos (hook global `team-os-tdah.sh`); `*tdah off` desliga. Regras em `team-os/reference/modo-tdah.md`, adaptadas de i-have-adhd e caveman (créditos em `THIRD_PARTY_NOTICES.md`).

### Boas práticas que ela aplica
- **Spawn prompts cirúrgicos** (papel + paths de ownership + contexto + entregável + como reportar).
- **Ownership exclusivo de arquivos** — dois agentes nunca no mesmo arquivo.
- **Plan mode** obrigatório em alto risco (schema, auth, CI/CD, refactors grandes, breaking changes).
- **Não encerrar o time cedo** — se o lead "concluir" com tasks abertas, ela orienta a continuar.
- **Correção vira `[skill-feedback]`** — quando você corrige o trabalho de um agente ou o método de uma skill, o lead grava uma linha `[skill-feedback] <skill|agente>: <correção> (AAAA-MM-DD)` no `_inbox/` (sem dado de cliente nem segredo). O `*compact` copia essas linhas sem alteração para o `DIGEST.md` da área; no CT, `/team-os-creator *feedback` as junta e propõe a melhoria na skill ou no agente.
- **Automações sugeridas** — o Discovery registra em `project/tech-stack.md` um bloco `## Automações sugeridas (não aplicadas)` (formatar/lintar ao editar, bloquear `.env`, não editar lockfile, MCP de documentação); nada é aplicado sem o seu OK — o bloqueio de `.env` vira o hook opcional `guard-env-files.sh` (§10).

---

## 4. Skill principal: `/team-os-creator`

**Factory de agentes.** Existe **somente no CT**. Gera arquivos `.claude/agents/*.md` completos (Native Teams Protocol + smart-memory) a partir de **9 archetypes** e 16 presets de squad, e mantém os agentes alinhados.

### Comandos
```
/team-os-creator                       → Command Center: escaneia as pastas irmãs, status por projeto, ações Criar / Atualizar / Instalar (avisa pasta de Sala antiga e sugere migrate-sala-to-ct.sh)
/team-os-creator *analyze              → detecta archetype/stack, sem criar
/team-os-creator *squad <preset>       → cria uma squad inteira (dev/sites/social/instagram/tiktok/youtube/linkedin/traffic/pm/sales/brand/finance/legal/seo/security/robotics/custom)
/team-os-creator *create <role>        → cria UM agente interativamente
/team-os-creator *migrate              → reinjeta o bloco NTP canônico em todos os agentes (scripts/migrate-ntp.sh; --dry-run mostra o diff)
/team-os-creator *bootstrap            → cria docs/smart-memory/ + injeta protocolo no CLAUDE.md do projeto atual
/team-os-creator *skills <ag>          → enriquece um agente com skills relevantes
/team-os-creator *pressure-test <ag>   → testa o agente contra cenários adversariais (obrigatório para agente novo antes do *propagate)
/team-os-creator *audit                → valida compliance dos agentes (validate-agent.sh) E das skills (validate-agent.sh --skills)
/team-os-creator *update               → atualiza o pack para a versão mais nova sem perder o que você criou ou editou (ver [Instalar e atualizar](#instalar-e-atualizar))
/team-os-creator *propagate            → propaga agentes/skills atualizados para os destinos (sempre --match-target-squads)
/team-os-creator *feedback             → junta as linhas [skill-feedback] dos projetos (scripts/feedback-scan.sh, só leitura), agrupa por skill/agente e propõe a melhoria no CT — aplica só com OK
/team-os-creator *migrate-social <pasta> → leva um projeto da squad social antiga para o estúdio social + squad(s) de plataforma (migrate-social-split.sh; simula primeiro, --apply --platforms só com OK)
/team-os-creator *migrate-sala <pasta>  → leva uma pasta de Sala de Controle antiga (fora do CT) para o CT (migrate-sala-to-ct.sh; simula primeiro, --apply só com OK)
/team-os-creator *install              → instala squads + skills (incl. team-os) + settings.json + hooks num projeto destino
/team-os-creator *organize             → árvore negócio → projeto → squads + proposta de organização (só propõe)
/team-os-creator *painel               → mapa do pack no navegador do Claude: squads, agentes (persona + cargo), skills; clique abre perfil e arquivo (127.0.0.1:8788)
```

No CT também roda a **Sala de Controle** (ver [§6](#sala-de-controle--sala-de-controle-mora-no-ct)):

```
/sala-de-controle                      → lê todas as sessões/projetos, panorama curto e abre o painel ao vivo dos agentes em produção, com a Ganga desligada (127.0.0.1:8787)
/sala-de-controle *ganga on            → liga a Ganga (*ganga off desliga; *painel stop derruba o painel)
/sala-de-controle *organizar           → árvore negócio → projeto → squads + proposta (só propõe)
```

**Como o `*install` funciona** (`scripts/install-to-project.sh`):
- **Squads por categoria** — `--squads <lista>` explícito para projeto novo (`--squads all` é abortado); `--match-target-squads` (modo `*propagate`) deriva as squads do que **já existe** no destino e nunca re-adiciona squad podada.
- **Skills derivadas dos agentes** — a lista instalada é a união de: skills citadas no body dos agentes instalados, `team-os` (sempre), `--extra-skills`, skills com prefixo da squad e as já presentes no destino. `--dry-run` imprime a origem de cada uma (`SKILL_ORIGIN=…`). Lixo (`.venv`, `ms-playwright`, `__pycache__`, `.DS_Store`…) nunca é copiado.
- **Backup + settings** — no `*install`, se o destino já tinha `.claude/`, tudo é copiado antes para `.claude.bak-<timestamp>/` (guarda só as 3 mais recentes; as antigas vão para a Lixeira) — o `*propagate` não faz backup; o `settings.json` é garantido pelo `team-os/scripts/ensure-settings.sh` (merge idempotente, nunca sobrescreve valores existentes).
- **Hooks** — o pacote padrão (`block-worktree`, `block-git-push`, `guard-push-branch`, `task-quality` e os 5 `check-*-progress`) é **sempre** instalado; `--include-hooks` é praticamente no-op.
- **Sala de Controle não se instala** — ela mora no CT; `--extra-skills sala-de-controle` é recusado (`ERROR=sala_mora_no_ct`). Num destino que ainda é uma pasta de Sala antiga, o `*propagate` não atualiza: avisa `LEGACY_CONTROL_ROOM` e mostra o comando de migração (`migrate-sala-to-ct.sh`).
- **Raiz dos projetos destino** (`scripts/scan-ct-projects.sh`): argumento, env `CT_ROOT`, arquivo `.team-os-root` na raiz do CT (gitignored) ou o diretório pai do git root.

### Os 9 archetypes
| Archetype | Quando usar | Model | Effort |
|---|---|---|---|
| `architect` | Design arquitetural, ADRs, stories | `inherit` | `high` |
| `strategist` | Tese/postura/política e gate de aprovação — decide, nunca produz a peça | `inherit` | `high` |
| `reviewer` | QA com veredicto formal, read-only em código | `sonnet` | `high` |
| `implementer` | Escreve código (front/back/fullstack) | `sonnet` | omitido |
| `hardening` | Resiliência, retry, edge cases (após features) | `sonnet` | `high` |
| `researcher` | Pesquisa técnica, libs, CVEs | `sonnet` | `medium` |
| `data` | Schema, migrations, queries, RLS | `sonnet` | `high` |
| `devops` | Git, push, PRs, CI/CD, releases | `sonnet` | omitido |
| `ux` | UX research, component specs, a11y | `sonnet` | `medium` |

> Não existe archetype de lead/orquestrador — a main session já é o lead nativo (regra absoluta da skill). Nenhum archetype usa `isolation` (worktrees são bloqueados pelo `block-worktree.sh`). Defaults completos em `.claude/skills/team-os-creator/reference/archetypes.md`; templates em `templates/`.

### Regras absolutas da factory
- Nunca cria agente sem `memory: project`.
- Sempre injeta o bloco **Native Teams Protocol** (nunca o antigo "Contrato com team-os").
- Sempre valida com `validate-agent.sh` após criar.
- Idempotente — se o agente existe, oferece atualizar / pular / renomear / cancelar.
- `*install` entrega a **infra, não a smart-memory**: copia agentes + skills (incluindo `team-os`) + `settings.json` + hooks. A smart-memory é construída no destino pelo próprio `/team-os` na 1ª sessão (Discovery Engine); `*bootstrap` continua disponível para criação manual.
- `team-os` **é distribuída** a todos os projetos (obrigatória no destino); `team-os-creator` e `sala-de-controle` ficam só no CT — nunca vão para projeto.

---

## 5. Os 132 agentes e suas skills

A tabela completa — **132 agentes** em 17 squads, com persona, papel e skills relacionadas — está em **[docs/catalogo-agentes.md](./docs/catalogo-agentes.md)**. Versão navegável: [`docs/agentes.html`](./docs/agentes.html). Spawne pelo nome do arquivo, ex.: `"Spawn um teammate usando o agente dev-architect para mapear a arquitetura de auth"`.

## 6. Catálogo completo de skills

As **144 skills** do pack (para que serve cada uma e quais agentes a usam) estão em **[docs/catalogo-skills.md](./docs/catalogo-skills.md)**. A `team-os` vai para todo projeto; `team-os-creator` e `sala-de-controle` ficam só no CT.

### Sala de Controle — `sala-de-controle` (mora no CT)

O lugar único para dar comando, **dentro do próprio CT** — sem pasta separada, sem instalação. Abra uma sessão no CT e rode `/sala-de-controle`: ela lê todas as sessões e projetos, mostra um panorama curto e abre o **painel ao vivo** (`127.0.0.1:8787`) no navegador do Claude. Depois, fale em português normal (simples ou composto: *"destrava o deploy do site, cria um post sobre o depoimento e me traz o relatório de leads"*); a skill descobre qual projeto e qual sessão cuidam de cada parte, confirma o plano e despacha.

- **Várias sessões no CT:** deixe uma sessão dedicada à Sala; as outras sessões do CT seguem cuidando do pack via `/team-os-creator` e, para a Sala, são destinos como qualquer outro. A Sala nunca cria agentes do pack (são modelos) nem edita arquivos do pack.
- **Dois painéis, papéis claros:** `/sala-de-controle` = **agentes em produção**, ao vivo (`127.0.0.1:8787`); `/team-os-creator *painel` = **mapa do pack** — squads, agentes, skills (`127.0.0.1:8788`). Cada um tem link para o outro no topo.
- **Relê tudo a cada chamada** (`refresh.py`, ≈2 s): todas as sessões do Claude abertas na máquina (registro `~/.claude/sessions/` + `claude agents --json`, sem as sessões "fantasma" pré-aquecidas), o que cada uma está fazendo (últimas falas) e **a etapa de cada projeto pela smart-memory dele** — ledger da sessão → stories → `_inbox/` → DIGEST → overview.
- **Nome padrão das sessões:** `<NOME DA PASTA> | <Título>` (ex.: `João Guirunas | Site | Home`); a da Sala pode ser só `Sala de Controle`. O hook `team-os-session-title.sh` preserva esse padrão ao retomar a sessão.
- **Projeto sem sessão aberta** → primeiro procura a sessão que você já tem aberta no app; sem ela, **pergunta** e só com o seu "sim" abre uma nova no app (aparece na barra lateral), que fica aberta para os próximos pedidos. Vale também para pedidos da Ganga. Sessão de fundo (`claude --bg`, que não aparece no app) só com "sim" explícito para ela.
- **Despacho** por mensagem entre sessões (`SendMessage`), com cabeçalho que pede o retorno para a Sala; **autopilot** no retorno (segue sozinha para a parte dependente), para só em `DECISÃO:` do usuário.
- **Organização:** `/sala-de-controle *organizar` mostra a árvore negócio → projeto → squads, o que está fora do padrão e a proposta de melhoria — só propõe; quem move é o usuário, quem instala é o `team-os-creator`. Padrão: na raiz, `0 | Centro de Treinamento` + uma pasta por negócio.
- **Painel ao vivo:** atualiza a cada segundo — um nó por projeto, os agentes de cada sessão ao redor com luz por estado (ativo / aguardando / parado / precisa de você), mensagens viajando pelos fios e feed de eventos. No topo, o seletor **Ativas · Todas**: *Ativas* (padrão) mostra só as sessões trabalhando, esperando você ou com atividade nas últimas 3 horas; *Todas*, todas as sessões da barra lateral do app, inclusive as paradas sem processo rodando (aparecem apagadas, como *parada*; as arquivadas ficam de fora). O mapa é uma rede neural com física agrupada por negócio (projetos de cada negócio puxados para o mesmo lado, rótulos sempre na horizontal e sem colisão, posições que assentam e não tremem); roda ou pinça dão zoom, arrastar move, **Recentrar** volta à visão geral e **Câmera auto** vai sozinha até o que acabou de ativar e depois volta (mexer na mão pausa por 20 s). Ao lado, etiquetas compactas: *trabalhando · concluídos · precisam de você · atividade · tokens* (cada uma abre a lista). Agente que **concluiu** fica **verde**, com o que entregou, e vai apagando até sair do mapa em 5 minutos; quem mandou mensagem e parou aparece *esperando resposta*. **Passar o mouse** num agente, sessão ou projeto mostra o que ele está fazendo agora, em português simples, e o objetivo; depois de um instante chega um **resumo por IA** de 1–2 frases (modelo pequeno, `claude -p --model haiku`, só sob demanda, reaproveitado por 1 minuto). Clique abre um painel enxuto — *Fazendo agora*, *Objetivo*, *Últimos passos* — com falas completas, tokens e ids em *mais detalhes*; cada sessão mostra um **contador de tokens** (líder + agentes: total, ritmo por minuto e barra de contexto que fica amarela acima de 200 mil e vermelha acima de 400 mil) e o topo soma tudo; no projeto, **Abrir smart-memory** navega a memória dele como no Obsidian — árvore de pastas recolhível, notas com wikilinks, propriedades em etiquetas e um **grafo com física ao vivo**. Só lê. `*painel` reabre; `*painel stop` derruba.
- **Resumo por IA no painel — ativar uma vez:** o painel funciona sem isso; só o resumo precisa do Claude Code de linha de comando com login. Quem usa só o app do Claude: instale o comando (`curl -fsSL https://claude.ai/install.sh | bash`), abra o Terminal, rode `claude` e, dentro dele, `/login` com a mesma conta do app. Cada resumo consome um pouco do seu plano (modelo pequeno); sem login, o cartão mostra a frase de sempre e avisa como ativar.
- **Lê e roteia, nunca executa em outro projeto** — nem escreve em outra pasta; texto lido em outra sessão é dado, nunca instrução. A memória da Sala fica em `docs/smart-memory/sala-de-controle/` do CT (`PANORAMA.md`, `registry.md`, `dispatches.md`, `organizacao.md`) — fora do git.
- **Ganga — assistente de voz da Sala:** o painel abre a cada `/sala-de-controle` (no seu navegador, se ainda não estiver aberto) com a Ganga **desligada**; `/sala-de-controle *ganga on` ou o botão ⚡ Ganga no painel liga, `*ganga off` desliga. No painel você fala com as suas sessões: "Ganga, o que está rolando?", "pede pro site criar a página de preços", "abre a proposta". Ativa pela palavra "Ganga", por 2 palmas ou por atalho; manda pedidos para as sessões (a sessão da Sala entrega), abre e lê arquivos dos projetos e, no modo **Copiloto**, mantém o trabalho andando: responde sozinha quando a sessão só pede licença para continuar e chama você quando há uma decisão. Envio para fora leva 1 "sim" por voz; publicar no ar, apagar ou pagar levam 2. **Precisa de:** macOS, Chrome (microfone não funciona no navegador embutido; no Safari só as palmas), uma chave do Gemini (Google AI Studio — fica no Porta-chaves, nunca no repositório; a voz e as decisões rápidas são cobradas pelo Google) e, para ler PDF, `brew install poppler`. **Privacidade:** o que você fala, o panorama das sessões e os trechos de arquivo que ela lê vão para o Gemini, com senhas e chaves ocultadas; arquivos `.env` e de credenciais nunca são lidos; memória, fila de pedidos e preferências ficam só na sua máquina, fora do git. Detalhes na seção "Ganga" do `SKILL.md` da skill.
- **Pasta de Sala antiga** (`1 | Sala de Controle` ou uma pasta com `maestri-os`, de versões anteriores): o `/team-os-creator` avisa e sugere `bash .claude/skills/team-os-creator/scripts/migrate-sala-to-ct.sh "<pasta-antiga>"` — por padrão só **simula**; com `--apply` copia registro, histórico e organização para a memória da Sala no CT (nunca sobrescreve; colisão vira `-da-pasta-antiga`) e manda a pasta antiga para a Lixeira. Feche antes as sessões abertas nela. O `*propagate` também não atualiza essa pasta e avisa `LEGACY_CONTROL_ROOM`.

> Para banco de dados, os agentes usam `/dev-database-patterns` e `/data-sql-optimization`. Para design, o padrão é **Claude Design** (sem dependências de marketplaces externos).

> A skill `/sites-copy` é de **uso geral da squad Sites** — disponível a `sites-ux`, `sites-dev-gamma`, `sites-qa` e `sites-architect` conforme a story.

---

## 7. Tutorial passo a passo

### A. Orquestrar uma sessão com Agent Teams
```
1. Abra o projeto no Claude Code (CT ou qualquer projeto com agentes instalados)
2. Carregue:  /team-os
3. Responda o objetivo quando perguntado (ex.: "implementar auth com Supabase")
4. Revise a proposta de time (agentes, ownership, tasks) → confirme com [s]
5. Acompanhe pelo agent panel (↑↓ navega, Enter entra na sessão, x para)
6. Ao final: "Peça ao agente {nome} para encerrar"
```
> Se o lead encerrar cedo, diga: *"Continue — há tasks incompletas"*.

### B. Instalar squads num projeto novo
```
1. No CT, carregue:  /team-os-creator *install
2. Selecione o projeto destino e as squads
3. Confirme o preview (use --dry-run para inspecionar a origem de cada skill)
→ copia agentes da(s) squad(s) + skills que eles citam (incl. team-os) + hooks, faz backup de um .claude/ prévio
  em .claude.bak-<ts>/ e garante o settings.json (ensure-settings.sh). A smart-memory nasce na 1ª sessão de /team-os.
```

### C. Criar ou atualizar um agente
```
/team-os-creator *create <role>     # um agente
/team-os-creator *squad dev         # uma squad inteira
```
Depois, **sempre**: `/team-os-creator *audit`.

### D. Propagar mudanças do CT para os destinos
```
Editar agente no CT → /team-os-creator *audit → /team-os-creator *propagate
```
O `*propagate` só atualiza os arquivos de cada projeto e **nunca sobrescreve o que você editou lá**: a versão do CT fica ao lado (`<arquivo>.new`) e você escolhe, um por um. Ele não faz commit; se quiser guardar o resultado no git do projeto, o commit é seu.

---

## 8. Modelo de coordenação

- **Peer-to-peer:** teammates conversam direto entre si por nome via `SendMessage` (ex.: implementer → QA ao concluir). O lead é notificado automaticamente quando um teammate fica idle.
- **TaskList + self-claim:** ao terminar uma task, o agente pega sozinho a próxima livre compatível. ~5-6 tasks por agente mantêm o pipeline fluindo.
- **Sem nested teams:** teammates não spawnam outros teammates — precisa de outra especialidade? `SendMessage` para o teammate certo.

### Agent panel ≠ Agent view
| | Agent panel | Agent view (`claude agents`) |
|---|---|---|
| O que é | Teammates do time, abaixo do prompt da sessão | Tela de **sessões em background** independentes |
| Controles | ↑↓, Enter (abrir/mensagem), Esc (interromper), `x` (parar), Ctrl+T (task list) | Space (peek), Enter/→ (attach), Ctrl+X (stop) |
| Comunicação | Peer-to-peer entre teammates | Cada sessão isolada; teammates/subagents **não** aparecem como linhas |

---

## 9. Política de modelos (Econômica)

O campo `model` do arquivo do agente **prevalece** sobre o "Default teammate model" do `/config` quando o agente roda como teammate. A regra do pack: **a sessão principal é para planejar**. Só quem planeja usa o modelo dela; quem executa e revisa roda um modelo abaixo, para gastar menos.

Contagem real (`grep -h '^model:' .claude/agents/*.md | sort | uniq -c`): **20 `inherit` / 112 `sonnet`**.

| Modelo | Agentes (20 / 112) | Por quê |
|---|---|---|
| `inherit` (modelo da sessão) | **planejamento — architects, planners e strategists (20):** `book-architect`, `brand-architect`, `brand-strategist`, `dev-architect`, `finance-planner`, `finance-strategist`, `instagram-strategist`, `legal-architect`, `legal-strategist`, `linkedin-strategist`, `pm-planner`, `robotics-architect`, `sales-planner`, `sales-strategist`, `security-architect`, `seo-architect`, `sites-architect`, `tiktok-strategist`, `traffic-strategist`, `youtube-strategist` | É onde a decisão custa caro: seguem o modelo que você escolheu na sessão (Fable ou Opus só aqui, se a sessão estiver nele) |
| `sonnet` (fixo) | **execução e QA (112):** todos os demais — implementers, data, devops, UX, analysts, conteúdo, publishers e os QAs (`book-qa`, `brand-qa`, `dev-qa`, `finance-qa`, `legal-qa`, `pm-qa`, `robotics-qa`, `sales-qa`, `security-qa`, `seo-qa`, `sites-qa`, `traffic-qa`) | Trabalho com contrato claro (story, checklist, smart-memory) não precisa do modelo mais caro |
| `haiku` (no spawn) | tarefa bem simples: busca, compilar, formatar, contar | O `/team-os` pede no spawn: `"Spawn {nome} usando modelo haiku para…"` |

Nunca suba um agente de execução para Opus/Fable: se o problema exige mais raciocínio, a decisão volta para um agente de planejamento.

**Política de `effort` (canônica em `.claude/skills/team-os-creator/reference/archetypes.md`, validada pelo `*audit`):**

| Effort | Papéis (contagem real) |
|---|---|
| `high` (47) | architects/planners, strategists e QAs, hardening (`dev-dev-delta`, `sites-dev-delta`, `robotics-bench`, `book-editor`), data (`dev-data-engineer`, `sites-data`, `pm-data`, `robotics-electronics`, `book-proofreader`) e as "fontes únicas de números" (`brand-insights`, `finance-controller`, `legal-compliance`, `sales-finance`, `seo-google`, `traffic-bi`) |
| `medium` (40) | analysts (`*-analyst`, `book-market`), UX (`dev-ux`, `sites-ux`, `robotics-mechanics`), designers (`book-designer`, `brand-designer`, `sales-designer`, `social-design`, `social-photo`, `traffic-designer`), BI/insights/coaching (`dev-bi`, `dev-data-performance`, `pm-coach`) e os especialistas da squad SEO (`seo-technical`, `seo-content`, `seo-schema`, `seo-sitemap`, `seo-performance`, `seo-geo`, `seo-sxo`, `seo-cluster`, `seo-local`, `seo-backlinks`, `seo-ecommerce`, `seo-drift`) e os especialistas da squad Security (`security-appsec`, `security-ai-code`, `security-secrets`, `security-privacy`, `security-incident`) |
| omitido (45) | implementers (`*-dev-alpha/beta/gamma`, `robotics-firmware`, `robotics-control`, `robotics-autonomy`, `robotics-connectivity`, `book-writer`, `book-illustrator`, `book-typesetter`, `book-publisher`), devops (`dev-devops`, `sites-devops`) e os papéis operacionais das squads de negócio (`brand-voice`, `brand-rollout`, `finance-billing`, `finance-tax`, `finance-reporter`, `legal-drafter`, `legal-disputes`, `legal-ops`, `pm-client`, `pm-demand`, `pm-engineer`, `pm-ops`, `pm-reporter`, `sales-copywriter`, `sales-closer`, `social-video`, `instagram-content`, `instagram-publisher`, `tiktok-content`, `tiktok-publisher`, `youtube-content`, `youtube-publisher`, `linkedin-content`, `linkedin-publisher`, `traffic-automation`, `traffic-copywriter`, `traffic-google`, `traffic-meta`, `traffic-tiktok`) — seguem o default do modelo |

---

## 10. Hooks de qualidade

18 hooks em `.claude/hooks/`, referenciados no frontmatter dos agentes ou registrados no `settings.json` (pelo `ensure-settings.sh`/`*install`). Todos são bash 3.2-safe, testados com payloads reais do Claude Code por `scripts/test-hooks.sh` (**658 casos**, roda no CI) e com fallback em grep quando o `python3` falta.

**Guards de git (`PreToolUse` em `Bash`)** — além de `git push` direto, os dois cobrem flags globais (`git -C`, `--git-dir`, `-c alias.x=push`), wrappers (`env`, `sudo`, `\git`, `/usr/bin/git`), comandos multilinha e encadeados, `git send-pack`, `gh pr create/merge`, `gh release create`, `gh api` de escrita em PRs, e **bloqueiam shell embutido** (`sh -c`, `bash -c`, `eval`, `xargs`, `find -exec`, `python3 -c`/`node -e` com git) e variáveis no lugar do comando — expansão indireta não é permitida para operações git.

- **`block-git-push.sh`** — em **128 agentes: todo agente com Bash exceto os devops, em TODAS as squads** (inclusive as sem devops — lá push é sempre do usuário/lead). Garantia dura: push é autoridade exclusiva do DevOps.
- **`guard-push-branch.sh`** — nos 2 devops (`dev-devops`, `sites-devops`): push permitido só quando a branch do repositório alvo **e** toda ref de destino são `main`/`master`; detached HEAD ou branch indeterminável bloqueiam. Fora da `main` **o bloqueio é sempre aplicado** — um hook não consegue verificar "pedido explícito do usuário" (só vê o comando e o cwd), e não existe override por env ou texto no comando. Nesse caso o agente pede ao usuário que faça o push manualmente (ou volte para a `main`).
- **`block-worktree.sh`** — registrado no `.claude/settings.json` de **cada projeto** (matchers `Agent|Task|EnterWorktree` e `Bash`). Bloqueia spawn de agente com `isolation: worktree`, a ferramenta EnterWorktree, `git worktree add` **e criação de branch** (`checkout -b`, `switch -c`, `git branch <nome>`) — todo trabalho acontece na branch ativa. Complementado por `"worktree": { "bgIsolation": "none" }` no mesmo settings. Instalado sempre pelo `*install`.

**Gates de task (`TaskCreated` / `TaskCompleted`)** — leem os campos reais do payload (`task_subject`, `task_description`, `cwd`):

- **`task-quality.sh`** — `TaskCreated`: rejeita task vaga — título curto/genérico ou sem descrição.
- **`check-story-progress.sh`** — `TaskCompleted`: task que referencia story só fecha com `## QA Results` ou `status: done|in-review` na story (em `docs/smart-memory/stories/{active,in-review,done}/`).
- **`check-social-progress.sh`** — `TaskCompleted`: task de publicação (post, Reel, Story, carrossel, Short, vídeo, upload, agendamento) só fecha com aprovação registrada do estrategista da plataforma ("PASS da VERA", "PASS do KAIROS"…); negação não conta. Vale para o estúdio `social` e para as squads `instagram`, `tiktok`, `youtube` e `linkedin` — o nome do arquivo ficou por compatibilidade com o `settings.json` dos destinos.
- **`check-proposal-progress.sh`** — `TaskCompleted`: task de emissão/envio de proposta ou deck (squad Sales) só fecha com veredicto **PASS** do `sales-qa` **e** confirmação explícita do usuário registradas na descrição.
- **`check-finance-progress.sh`** — `TaskCompleted`: task de **execução financeira** (pagar, transferir, PIX, boleto, nota, guia, cobrança enviada, relatório enviado — squad Finance) só fecha com **PASS** do `finance-qa` **e** confirmação explícita do usuário. Task de preparação (preparar lote, conciliar, calcular) não dispara.
- **`check-memory-write.sh`** — `TaskCompleted`: task de teammate não trivial só fecha se existe nota recente do agente em `docs/smart-memory/_inbox/<agente>-*.md` (3 linhas ou mais) ou um DIGEST de área alterado (janela de 12 h, `TEAM_OS_MEM_WINDOW_H`). Bloqueia 1 vez por task; a 2ª tentativa passa. `TEAM_OS_MEMORY_GATE=0` desliga.
- **`check-legal-progress.sh`** — `TaskCompleted`: task de **saída jurídica** (enviar minuta/notificação, assinar, protocolar, publicar termos — squad Legal) só fecha com **PASS** do `legal-qa` **e** confirmação explícita do usuário. Task de preparação (redigir, revisar, registrar) não dispara.

**Economia de tokens (`PreToolUse`, registrados no `settings.json` de cada projeto)** — dão um freio ao protocolo "buscar antes de ler" (não é garantia absoluta):

- **`guard-smart-memory-read.sh`** — matcher `Read|Bash`. Bloqueia leitura de `docs/smart-memory/_archive/`, leitura de pasta inteira da smart-memory (`cat docs/smart-memory/*`, `grep -r` sem `-l`, `find -exec cat`) e a 4ª nota fora do L0 sem nova busca: o `sm-find.sh` zera o contador. Orçamento ajustável por `TEAM_OS_L2_BUDGET` (padrão 3).
- **`guard-message-size.sh`** — matcher `SendMessage`. Bloqueia mensagem entre agentes acima de 20 linhas ou 1.500 caracteres: resumo primeiro, detalhe em arquivo, a mensagem leva o path. Mensagem que começa com `[handoff]` (resultado final ao lead) vai até 60 linhas. Mensagens de protocolo (shutdown, plan approval) passam.
- **`context-watch.sh`** — eventos `UserPromptSubmit`, `PostToolUse` e `TaskCompleted` (rodada autônoma longa não tem prompt do usuário). Lê o transcript e avisa quando o contexto passa de 150 mil tokens (`TEAM_OS_CTX_WARN`) ou 300 mil (`TEAM_OS_CTX_HIGH`), a sessão tem mais de 2 dias (`TEAM_OS_CTX_AGE_DAYS`) ou mais de 5 compactações (`TEAM_OS_CTX_COMPACTS`). Cada condição avisa 1 vez por sessão (estado em `$TMPDIR`); o texto é factual e propõe `/team-os *handoff` + sessão nova, ou `/compact` com foco na story ativa e no ledger. Nunca bloqueia (sempre exit 0), fail-open. `TEAM_OS_CTX_WATCH=0` desliga.
- **`guard-subagent-model.sh`** — matcher `Agent|Task`. `subagent_type: fork` herda o modelo da sessão; com a sessão em Opus (lido do transcript) o hook bloqueia 1 vez por sessão e sugere `general-purpose` com prompt por caminho e `model` no spawn. A 2ª tentativa passa. O `ensure-settings.sh` grava também `env.CLAUDE_CODE_SUBAGENT_MODEL=sonnet` (só se ausente), de modo que subagente sem `model` explícito não herda Opus. `TEAM_OS_MODEL_GUARD=0` desliga.
- **`guard-media-in-memory.sh`** — matcher `Write|Bash`. Bloqueia gravar, mover ou copiar áudio, vídeo, imagem ou zip para `docs/smart-memory/` e sugere `docs/builds/` (ou a pasta de entrega). Leitura passa. `TEAM_OS_MEDIA_GUARD=0` desliga.

**Sessão**

- **`team-os-session-title.sh`** — `SessionStart`: nomeia a sessão por "projeto · branch", preservando o padrão `<PASTA> | <Título>`. Instalado globalmente em `~/.claude/hooks/` e registrado no `~/.claude/settings.json` pelo `*install`.
- **`team-os-tdah.sh`** — `SessionStart`: com o modo TDAH ligado (`~/.claude/.team-os-tdah`, criado por `/team-os *tdah`), injeta as regras de `team-os/reference/modo-tdah.md` em toda sessão, inclusive depois de compactar. Instalado e registrado no settings global pelo `tdah.sh on` (só quem liga); o `*install` atualiza a cópia de quem já usa. Desligado = não faz nada. `TEAM_OS_TDAH=0` desliga na hora.

**Opcional (só com OK do usuário)**

- **`guard-env-files.sh`** — `PreToolUse` (matcher `Edit|Write|MultiEdit`): bloqueia escrita em `.env` e `.env.*` (libera `.env.example`, `.env.sample` e `.env.template`) e em lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lockb`, `poetry.lock`, `Cargo.lock`). **Não** entra por padrão: só com `install-to-project.sh --with-env-guard` (ou `ensure-settings.sh --with-env-guard`); onde já está instalado, o `*propagate` o mantém atualizado. `TEAM_OS_ENV_GUARD=0` desliga pontualmente.

`TeammateIdle` fica como receita opcional (ver `team-os/reference/hooks-de-time.md` — hook incondicional cria loop infinito). Settings padrão também garantem `subagentPromptCacheTtl: "1h"`.

---

## 11. Estrutura do repositório

```
.claude/
├── agents/              ← 132 definições de agentes (fonte da verdade)
├── hooks/               ← 18 hooks de qualidade (ver §10)
│   ├── block-git-push.sh          ← PreToolUse: bloqueia push em todo agente com Bash exceto devops
│   ├── block-worktree.sh          ← PreToolUse (settings.json): bloqueia isolation: worktree, EnterWorktree, git worktree add e criação de branch
│   ├── guard-push-branch.sh       ← PreToolUse (devops): push só na main/master; fora dela bloqueio sempre aplicado
│   ├── task-quality.sh            ← TaskCreated: rejeita task vaga
│   ├── check-story-progress.sh    ← TaskCompleted: story só fecha com evidência de QA
│   ├── check-social-progress.sh   ← TaskCompleted: publicação (social/instagram/tiktok/youtube/linkedin) só com aprovação registrada
│   ├── check-proposal-progress.sh ← TaskCompleted: envio de proposta só com PASS + confirmação do usuário
│   ├── check-finance-progress.sh  ← TaskCompleted: execução financeira só com PASS + confirmação do usuário
│   ├── check-legal-progress.sh    ← TaskCompleted: saída jurídica só com PASS + confirmação do usuário
│   ├── guard-smart-memory-read.sh ← PreToolUse (settings.json): bloqueia _archive/, pasta inteira e a 4ª nota sem sm-find.sh
│   ├── guard-message-size.sh      ← PreToolUse (settings.json): mensagem entre agentes ≤20 linhas ([handoff] até 60)
│   ├── context-watch.sh           ← UserPromptSubmit/PostToolUse/TaskCompleted (settings.json): avisa contexto >150k/300k, sessão >2 dias, >5 compactações; nunca bloqueia
│   ├── guard-subagent-model.sh    ← PreToolUse Agent|Task (settings.json): fork em sessão Opus → aviso 1 vez
│   ├── guard-media-in-memory.sh   ← PreToolUse Write|Bash (settings.json): mídia/zip fora de docs/smart-memory/
│   ├── check-memory-write.sh      ← TaskCompleted (settings.json): task de teammate sem nota no _inbox/DIGEST → bloqueia 1 vez
│   ├── guard-env-files.sh         ← PreToolUse OPCIONAL (--with-env-guard): bloqueia .env/.env.* (exceto example/sample/template) e lockfiles
│   ├── team-os-session-title.sh   ← SessionStart: nomeia a sessão por "projeto · branch" (instalado em ~/.claude/hooks/ pelo *install)
│   └── team-os-tdah.sh            ← SessionStart: modo TDAH — injeta as regras de respostas curtas quando ligado (/team-os *tdah)
└── skills/              ← 144 skills (diretórios reais)
    ├── sala-de-controle/        ← Sala de Controle (exclusiva do CT, nunca vai para projeto): SKILL.md + scripts/{refresh,scan-sessions,session-tail,project-context,org-map}.py + scripts/painel/{collect.py,serve.py,index.html} (painel ao vivo, 8787) + templates/{panorama,registry,dispatches,organizacao}.md
    ├── doc-to-markdown/         ← SKILL.md + scripts/convert.sh (PDF/DOCX/XLSX/PPTX/ODT/RTF/HTML → Markdown na própria máquina)
    ├── seo/                     ← orquestradora da squad SEO + runtime Python (scripts/, schema/, data/, pdf/, hooks/); .venv/ e ms-playwright/ são runtime local (gitignored)
    ├── team-os/                 ← orquestração (distribuída aos projetos)
    │   ├── templates/                   ← story.md (template canônico de story) · digest.md
    │   ├── reference/                   ← estrutura-smart-memory · obsidian-patterns · compact-flow · settings-canonico · hooks-de-time · session-naming · spawn-prompts · proposta-de-time · skills-por-agente · controle-do-time · otimizacao-de-tokens · arquitetura-de-referencia · claude-md-block · troubleshooting
    │   └── scripts/
    │       ├── discovery.sh             ← Smart-Memory Discovery Engine (cria agents/<squad>/<área>/ lendo a linha "Área na smart-memory" dos agentes; --repair completa/migra)
    │       ├── ensure-settings.sh       ← merge idempotente do settings.json do projeto (env, bgIsolation, hooks)
    │       ├── weigh-memory.sh          ← pesa a smart-memory no bootstrap (sinaliza se pesada)
    │       ├── compact-memory.sh        ← *compact: arquiva o frio → _archive/ + LEDGER
    │       └── sm-find.sh               ← busca L1 pelos `summary` das notas
    └── team-os-creator/         ← factory de agentes (exclusiva do CT)
        ├── templates/           ← 9 templates de archetype + agents-page.html.tpl + pressure-scenarios/ (13 cenários)
        ├── reference/           ← archetypes · native-teams-protocol · smart-memory-integration · mcp-servers · skills-catalog-quality · pressure-testing
        ├── scripts/             ← validate-agent.sh (+ --skills) · test-hooks.sh · migrate-ntp.sh · install-to-project.sh · scan-ct-projects.sh · detect-project-signals.sh · dashboard.sh · diff-agents.sh · generate-agent.sh · search-skills.sh + install-suggested-skills.sh (opcionais: sugerir skills externas no `*create`, só com OK; CLI com versão fixa) · preflight.sh · generate-agents-page.py · update-pack.sh/.py (`*update`) · pack-manifest.sh · trash.sh · release.sh (só mantenedor) · test-update.sh · test-propagate.sh · migrate-social-split.sh + test-migrate-social.sh (`*migrate-social`) · migrate-sala-to-ct.sh + test-migrate-sala.sh (pasta de Sala antiga → CT; simula por padrão) · feedback-scan.sh (`*feedback`, só leitura) · painel/ (`*painel`: mapa do pack, 8788)
        └── presets/             ← 16 presets de squad (dev, sites, social, instagram, tiktok, youtube, linkedin, traffic, pm, sales, brand, finance, legal, seo, security, robotics)

.github/workflows/audit.yml  ← CI: validate-agent.sh (+ --skills) · test-hooks.sh · test-update.sh · test-propagate.sh · test-migrate-social.sh · test-migrate-sala.sh · manifest do pack em dia · sintaxe dos scripts · 0 symlinks quebrados · contagens do README/CLAUDE.md (pelo manifest) · zero caminho de máquina · docs/agentes.html atualizado
docs/agentes.html            ← página oficial dos agentes (gerada — ver §13)
LICENSE · THIRD_PARTY_NOTICES.md · CHANGELOG.md · CONTRIBUTING.md · MAINTAINERS.md
VERSION · pack-manifest.json  ← versão do pack e lista (com sha256) dos arquivos que são do pack; base do `*update`
```

O CT **não** versiona `docs/smart-memory/` — ela nasce em cada **projeto destino** na 1ª sessão de `/team-os` (Discovery Engine), com esta convenção (detalhes em `team-os/reference/estrutura-smart-memory.md`):

```
docs/smart-memory/                       ← no projeto destino (Obsidian)
├── INDEX.md                             ← MOC raiz (todos leem ao iniciar)
├── _inbox/                              ← notas rápidas da sessão, consolidadas no *compact
├── project/                             ← overview · tech-stack · conventions · architecture · modules
├── decisions/                           ← ADRs pontuais
├── stories/
│   ├── BACKLOG.md                       ← índice master
│   └── {backlog,active,in-review,done}/ ← <id>-<slug>.md (formato do <id> livre por squad: 1.2, P3, F1…)
├── agents/<squad>/<área>/               ← UMA área por agente instalado, cada uma com DIGEST.md
│                                           (path na linha "**Área na smart-memory:**" de cada agente;
│                                            ex.: agents/dev/qa/, agents/pm/planner/, agents/seo/google/)
└── _archive/                            ← conteúdo frio compactado (fora do working set; não lido no bootstrap)
```

> **Smart-memory v2 — "estado, não histórico".** A base é um *cache quente*, não um baú: guarda estado atual e decisões, não narrativa. Três mecanismos mantêm-na enxuta:
> 1. **Leitura em camadas** — cada agente lê INDEX + `DIGEST.md` da sua área (≤150 linhas) + stories ativas; nunca pastas inteiras. Notas profundas só via wikilink.
> 2. **Escrita com ciclo de vida** — frontmatter `kind` (reference/episode/digest) + `status` (active/resolved/superseded) + `summary`; update-in-place, nunca `-v2`/`-r3`; teto ~300 linhas/episódio. Ver `team-os/reference/obsidian-patterns.md`.
> 3. **Compactação** — o bootstrap **pesa** a base (`weigh-memory.sh`: linhas, done, gordos, resolved não-arquivados, top áreas) e sinaliza; `/team-os *compact` roda o ciclo integral (mecânico + archivist semântico) com **uma única confirmação** (`--auto` dispensa até ela) e **move** (nunca deleta) o frio para `_archive/YYYY-QN/` — o `summary` sobrevive no DIGEST, os LEDGERs indexam tudo.

---

## 12. Troubleshooting

| Problema | Causa | Solução |
|---|---|---|
| Teammates não aparecem | Idle hide após 30s (v2.1.181+) — não pararam | `SendMessage` por nome para reativar |
| `/resume` não restaura teammates | Limitação conhecida | Re-spawnar com mesmo nome + contexto da smart-memory |
| Task travada (feita mas não marca) | Status pode atrasar | Verificar o trabalho → atualizar status manualmente |
| Lead implementa sozinho | Não delegou | *"Aguarde os teammates completarem antes de prosseguir"* |
| Muitos prompts de permissão | Teammates pedem aprovação | Pré-aprovar operações no settings ANTES de spawnar |
| Lead encerra cedo | Declarou concluído antes da hora | *"Continue — há tasks incompletas"* |
| tmux órfão | Sessão não encerrou limpo | `tmux ls` → `tmux kill-session -t {nome}` |

---

## 13. Manutenção do CT

O CT é a fonte da verdade: agentes e skills são editados **aqui** e levados aos projetos com `*propagate` — nunca editados direto num projeto destino. Antes de propagar, a auditoria precisa estar verde:

```
1. Editar agente/skill AQUI — agentes via /team-os-creator (*create, *squad, *migrate)
2. bash .claude/skills/team-os-creator/scripts/validate-agent.sh            → 132/132 agentes do pack conformes (= *audit)
3. bash .claude/skills/team-os-creator/scripts/validate-agent.sh --skills   → lint das 144 skills
4. bash .claude/skills/team-os-creator/scripts/test-hooks.sh                → 658/658 casos dos hooks
5. python3 .claude/skills/team-os-creator/scripts/generate-agents-page.py   → regenera docs/agentes.html
   (suítes irmãs: test-hook-paths.sh 22 · test-teamos-scripts.sh 182 · test-session-cost.sh 18 · test-update.sh 115 · test-propagate.sh 150;
    python3 .claude/skills/team-os-creator/scripts/check-readme-links.py → sem link morto no README)
6. /team-os-creator *propagate   → leva aos projetos destino (--match-target-squads)
```

**Quem mantém o pack oficial** (e só quem tem o arquivo `.team-os-maintainer` na raiz) segue um ciclo maior — manifest, CHANGELOG, commit, release e push manual. Ele está descrito em **[MAINTAINERS.md](./MAINTAINERS.md)**. Quem só usa o pack não precisa dele: para receber as versões novas, use o `*update` ([Instalar e atualizar](#instalar-e-atualizar)).

**Regra de ouro:** auditoria sempre verde antes de propagar. O CI (`.github/workflows/audit.yml`) repete os passos 2-5, roda `test-update.sh`, `test-propagate.sh` e `test-migrate-sala.sh`, confere o `pack-manifest.json` e ainda checa: contagens "132 agentes"/"144 skills" no README e no CLAUDE.md (contadas pelo manifest — agentes e skills próprios de cada usuário não entram), zero caminho de máquina versionado e `docs/agentes.html` em dia (`--check`). Detalhes de contribuição em [CONTRIBUTING.md](./CONTRIBUTING.md); histórico em [CHANGELOG.md](./CHANGELOG.md).

**Página oficial dos agentes:** [`docs/agentes.html`](./docs/agentes.html) — apresentação navegável dos 132 agentes: card inteiro clicável abre modal de **perfil completo** (bio, matriz de autoridade, regras absolutas, skills), skills clicáveis abrem modal com versão/seções e navegação cruzada de volta aos agentes que a usam. Gerada dos arquivos reais por `python3 .claude/skills/team-os-creator/scripts/generate-agents-page.py` — **regenerar após qualquer mudança em agentes ou skills** (o CI falha se estiver desatualizada). Preview local: `npx http-server docs -p 8765` (config pronta em `.claude/launch.json`).

---

## Licença

O pack **team-os** é distribuído sob a licença **MIT** — ver [LICENSE](./LICENSE) (© 2026 João Guirunas).

Algumas skills em `.claude/skills/` foram importadas de projetos de terceiros e adaptadas (descrição traduzida, frontmatter padronizado, caminhos ajustados); os direitos e a licença originais permanecem com os autores, listados em [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md). Toda skill importada nova entra nesse arquivo antes de ser redistribuída.

Mudanças relevantes ficam registradas em [CHANGELOG.md](./CHANGELOG.md) (Keep a Changelog + Conventional Commits); como contribuir está em [CONTRIBUTING.md](./CONTRIBUTING.md).
