> Catálogo movido do [README](../README.md) para manter a porta de entrada curta. Voltar ao [README](../README.md).

# Os 132 agentes e suas skills

Spawne pelo nome do arquivo, ex.:
`"Spawn um teammate usando o agente dev-architect para mapear a arquitetura de auth"`.

A coluna **Skills relacionadas** é um mapa de skills **recomendadas/disponíveis por papel** — as skills de apoio que fazem sentido para cada agente acionar via `/nome-skill` conforme a necessidade. Ela **não** reflete linha a linha o que o body de cada agente lista (vários agentes citam só um subconjunto, ou nenhuma, no próprio arquivo); serve como guia de qual skill ativar para qual tipo de trabalho. O `/team-os` pode incluí-las no spawn prompt.

> **Nota sobre veredictos QA:** todas as squads com QA dedicado (`dev`, `sites`, `traffic`, `sales`, `brand`, `finance`, `legal`, `seo`, `security`) usam PASS/CONCERNS/FAIL/WAIVED. As squads de plataforma (`instagram`, `tiktok`, `youtube`, `linkedin`) não têm QA dedicado: o `<plataforma>-strategist` acumula estratégia + gate editorial e emite PASS/CONCERNS/FAIL escrito, com timestamp. Exceção deliberada em contexto PT-BR — `pm-qa`: APROVADO/PENDÊNCIAS/REPROVADO.

### Dev — Fullstack SaaS (12)

> Sem teto de tamanho por squad — a dev inclui a camada completa de dados/BI (`dev-bi`, `dev-data-engineer`, `dev-data-performance`), chegando a 12.
| Agente | Papel | Skills relacionadas |
|---|---|---|
| `dev-analyst` | Pesquisa técnica, libs, CVEs, feasibility | `/deep-research`, `/data-analytics-engineering` |
| `dev-architect` | Arquitetura, ADRs, **criação/validação de stories** (exclusivo) | `/dev-api-design`, `/dev-technical-writing`, `/dev-database-patterns` |
| `dev-bi` | Data architect & dashboards (SELECT-only) | `/data-analytics-engineering`, `/data-sql-optimization`, `/data-lake-platform` |
| `dev-data-engineer` | Schema, migrations, RLS, otimização | `/dev-database-patterns`, `/data-sql-optimization`, `/dev-security-patterns` |
| `dev-data-performance` | Insights, anomalias, forecasts | `/data-analytics-engineering`, `/ai-ml-data-science`, `/ai-ml-timeseries` |
| `dev-ux` | UX research + design visual + a11y | `/ui-ux-pro-max`, `/accessibility`, `/web-design-guidelines`, `/ui-craft` |
| `dev-dev-alpha` | Frontend (React, Next.js, Tailwind) | `/dev-typescript-patterns`, `/dev-testing-strategy`, `/dev-error-handling`, `/ui-craft` |
| `dev-dev-beta` | Backend (APIs, serviços, lógica) | `/dev-api-design`, `/dev-error-handling`, `/dev-database-patterns`, `/dev-debugging` |
| `dev-dev-gamma` | Fullstack / cross-layer | `/dev-typescript-patterns`, `/dev-database-patterns`, `/dev-error-handling` |
| `dev-dev-delta` | Hardening e resiliência | `/dev-security-patterns`, `/dev-testing-strategy`, `/dev-error-handling`, `/dev-debugging`, `/core-web-vitals` |
| `dev-qa` | Veredictos PASS/CONCERNS/FAIL/WAIVED (exclusivo) | `/dev-testing-strategy`, `/dev-security-patterns`, `/ui-craft`, `/dev-debugging` |
| `dev-devops` | `git push`, PRs, CI/CD, releases (exclusivo) | `/dev-git-workflow` |

### Sites — Sites e landing pages (10)

> **Duas stacks, uma squad:** Next.js (App Router) ou Astro (Content Collections, Islands Architecture) — o `sites-architect` decide qual usar por projeto (ou um híbrido das duas), registrado como ADR. `/sites-frontend-stack` e `/sites-seo-technical` cobrem as duas stacks lado a lado, com a mesma profundidade. Astro é a recomendação padrão quando SEO/Core Web Vitals são a prioridade — HTML puro por padrão, JS só onde uma ilha pede explicitamente.

| Agente | Papel | Skills relacionadas |
|---|---|---|
| `sites-analyst` | Keyword/competitor research, feasibility | `/deep-research`, `/sites-seo-keywords` |
| `sites-architect` | Arquitetura de páginas, stories (exclusivo) | `/dev-api-design`, `/dev-technical-writing`, `/sites-seo-technical` |
| `sites-data` | Schema, migrations, RLS (sites) | `/dev-database-patterns`, `/data-sql-optimization`, `/dev-security-patterns` |
| `sites-ux` | UX research + design visual + a11y | `/sites-ux-interaction`, `/ui-ux-pro-max`, `/accessibility`, `/sites-frontend-stack`, `/ui-craft` |
| `sites-dev-alpha` | Frontend / landing pages (shadcn) | `/sites-frontend-stack`, `/sites-scroll-motion`, `/ui-ux-pro-max`, `/nextjs-react-best-practices`, `/verify-before-done`, `/ui-craft` |
| `sites-dev-beta` | Backend / CMS / integrações | `/dev-api-design`, `/dev-error-handling`, `/dev-database-patterns` |
| `sites-dev-gamma` | CRO, SEO, analytics, fullstack | `/sites-page-cro`, `/sites-seo-technical`, `/dev-typescript-patterns` |
| `sites-dev-delta` | Hardening, Core Web Vitals | `/dev-security-patterns`, `/dev-error-handling`, `/accessibility`, `/verify-before-done`, `/dev-debugging`, `/core-web-vitals` |
| `sites-qa` | QA: a11y, SEO, copy, performance, segurança | `/dev-security-patterns`, `/dev-testing-strategy`, `/testing-playwright-e2e`, `/web-design-guidelines`, `/sites-seo-technical`, `/accessibility`, `/sites-copy`, `/verify-before-done`, `/ui-craft` |
| `sites-devops` | Deploy Vercel/Netlify, CI/CD | `/dev-git-workflow`, `/sites-deployment` |

### Social — Estúdio comum de produção (3)

> **Estúdio compartilhado** pelas squads de plataforma (Instagram, TikTok, YouTube, LinkedIn) e pelo tráfego pago. Produz **só sob brief** de um `<plataforma>-strategist`/`<plataforma>-content` com pauta aprovada (ou do `traffic-strategist` para anúncio); **nunca aprova nem publica**. Sozinho não tem gate — o `*install` avisa se a `social` entrar sem nenhuma squad de plataforma.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `social-design` | AEON | Key Visuals, carrosséis, thumbs, templates e overlays (Stitch) | `/social-key-visual`, `/social-carousel-design`, `/social-stitch-workflow`, `/social-format-specs` |
| `social-photo` | IRIS | Fotos com IA para capas, thumbs, carrosséis e fundos (Freepik) | `/social-freepik-generation`, `/social-cinematic-composition` |
| `social-video` | FLUX | Vídeo vertical (Reels, Stories, TikTok, Shorts) e 16:9 (YouTube) com ffmpeg + avatar, image-to-video e dublagem (HeyGen) | `/social-video-editing`, `/social-heygen-avatar`, `/social-format-specs`, `/social-cinematic-composition` |

> **Regras comuns às squads de plataforma:** pauta, roteiro e peça passam pelo `<plataforma>-strategist` (PASS/CONCERNS/FAIL escrito, com timestamp). Publicar = PASS **e** confirmação explícita do usuário — timeout nunca vira publicação; o hook `check-social-progress.sh` só fecha task de publicação com aprovação registrada. **Reaproveitamento é puxado:** a estrategista de origem marca a peça como "reaproveitável", a de destino decide e faz o gate da versão dela — aprovação não se transfere entre plataformas. Números orgânicos vêm do `<plataforma>-publisher`; pagos, do `traffic-bi`. Boost/gasto Meta é do `traffic-meta`, Spark Ads do `traffic-tiktok`, anúncio no YouTube do `traffic-google`. Marca: squad `brand` se instalada; senão `project/marketing-context.md`.

### Instagram — Instagram, Facebook e Threads (3)

> Publica via Meta MCP (`instagram-publisher`). Inclui fluxos de DM/ManyChat e triagem de comentários — a squad só escreve; quem configura o ManyChat é o humano.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `instagram-strategist` | VERA | Pilares, mix e pauta; **gate editorial** de pauta, roteiro, peça e fluxo de DM — nunca cria conteúdo | `/instagram-strategy`, `/instagram-dm-flows`, `/social-editorial-validation`, `/social-analytics` |
| `instagram-content` | LYRIS | Pesquisa (Apify), legendas, roteiros, texto de carrossel, fluxos de DM e respostas a comentários | `/social-copywriting`, `/social-scriptwriting`, `/instagram-dm-flows`, `/social-apify-research`, `/social-carousel-design`, `/copy-humanize` |
| `instagram-publisher` | PULSE | Agenda e publica (Meta) só com PASS da VERA + confirmação do usuário; fonte dos números orgânicos; nunca impulsiona | `/instagram-publishing`, `/social-analytics`, `/social-format-specs` |

### TikTok — Orgânico (3)

> Sem servidor de publicação: o `tiktok-publisher` monta o pacote de upload e quem sobe é o usuário. Sons em alta entram dentro da janela de ~48h decidida pela RIFF. Spark Ads e qualquer gasto são do `traffic-tiktok`.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `tiktok-strategist` | RIFF | Pilares, pauta e séries, janela de sons; **gate** de pauta, roteiro e peça | `/tiktok-marketing`, `/social-editorial-validation`, `/social-format-specs`, `/tiktok-publishing` |
| `tiktok-content` | BEAT | Tendências e sons (Apify), roteiro nativo, gancho, texto de tela e legenda; brief ao estúdio | `/tiktok-marketing`, `/social-scriptwriting`, `/social-copywriting`, `/social-apify-research`, `/copy-humanize` |
| `tiktok-publisher` | LOOP | Pacote de upload (arquivo, legenda, som, capa, rótulo de IA, horário) e leitura do export de métricas | `/tiktok-publishing`, `/tiktok-marketing`, `/social-analytics`, `/verify-before-done` |

### YouTube — Canal (3)

> v1 sem servidor de publicação: o `youtube-publisher` monta o pacote `private` + `publishAt` para o usuário subir no YouTube Studio. Gate da KAIROS cobre claims com fonte, direitos de mídia, divulgação de mídia sintética e valor original × repetitivo.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `youtube-strategist` | KAIROS | Linha do canal; **gate** de pauta, roteiro e pacote (título, thumb, descrição) | `/youtube-scriptwriting`, `/youtube-packaging`, `/youtube-analytics`, `/social-editorial-validation` |
| `youtube-content` | ECHO | Pauta de 90 dias sem repetir tema, roteiro longo com retenção e claims com fonte, Shorts e pacote (título, texto de thumb, descrição, capítulos) | `/youtube-scriptwriting`, `/youtube-packaging`, `/social-scriptwriting`, `/deep-research`, `/copy-humanize` |
| `youtube-publisher` | ORBIT | Pacote de upload, prontidão e leitura 24h/7d contra a mediana do canal — retenção por cena, A/B com z≥1,96, comentários como dado | `/youtube-publishing`, `/youtube-analytics`, `/youtube-packaging`, `/social-format-specs` |

### LinkedIn — Perfil pessoal e página da empresa (3)

> v1 sem servidor de publicação: o `linkedin-publisher` monta o pacote e quem publica é o usuário. Nunca automação de conexão, DM em massa ou engajamento automatizado. LinkedIn Ads fica com a squad Traffic.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `linkedin-strategist` | STRATA | Público B2B, tese, pilares, voz do perfil pessoal × página, cadência e formatos; **gate** de toda peça | `/linkedin-strategy`, `/linkedin-publishing`, `/social-editorial-validation`, `/social-copywriting` |
| `linkedin-content` | QUILL | Posts, documento/carrossel PDF, artigos, newsletter, enquetes e comentários estratégicos | `/linkedin-strategy`, `/social-copywriting`, `/social-carousel-design`, `/social-format-specs`, `/copy-humanize` |
| `linkedin-publisher` | RELAY | Pacote de publicação, agenda e leitura de métricas exportadas | `/linkedin-publishing`, `/social-analytics`, `/social-format-specs`, `/verify-before-done` |

### Traffic — Tráfego pago (10)
| Agente | Papel | Skills relacionadas |
|---|---|---|
| `traffic-analyst` | Audiências, concorrência, benchmarks | `/social-analytics`, `/traffic-google-ads-mcp`, `/traffic-ga4-mcp` |
| `traffic-automation` | Bulk ops, APIs Google/Meta/TikTok | `/dev-api-design`, `/dev-error-handling`, `/traffic-google-ads-mcp`, `/traffic-analytics-tracking` |
| `traffic-bi` | Atribuição, ROAS/LTV/CPA (fonte de verdade) | `/data-analytics-engineering`, `/data-sql-optimization`, `/traffic-ga4-mcp`, `/traffic-google-ads-mcp`, `/traffic-analytics-tracking` |
| `traffic-copywriter` | Copy de anúncios, variantes A/B | `/social-copywriting`, `/tiktok-marketing`, `/traffic-paid-ads-optimization`, `/copy-humanize` |
| `traffic-designer` | Criativos (banners, carrosséis, vídeos) | `/social-key-visual`, `/social-carousel-design`, `/ui-ux-pro-max` |
| `traffic-google` | Google Ads (Search, PMax, Shopping, YT) | `/social-analytics`, `/traffic-google-ads-mcp`, `/traffic-ga4-mcp`, `/traffic-paid-ads-optimization` |
| `traffic-meta` | Meta Ads (FB + IG, Advantage+) — boost de post orgânico também é dele | `/instagram-publishing`, `/social-analytics`, `/traffic-paid-ads-optimization` |
| `traffic-qa` | Compliance pré-launch (UTMs, pixels) | `/dev-testing-strategy`, `/traffic-analytics-tracking`, `/traffic-ga4-mcp`, `/traffic-google-ads-mcp` |
| `traffic-strategist` | Briefings + stories de campanha (exclusivo) | `/tiktok-marketing`, `/traffic-paid-ads-optimization`, `/traffic-ga4-mcp` |
| `traffic-tiktok` | TikTok Ads (Spark, In-Feed, TopView) | `/traffic-paid-ads-optimization`, `/tiktok-marketing`, `/social-format-specs` |

### PM — Gestão de projetos (10, personas Kaelthari)
| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `pm-analyst` | Serak | Inteligência de portfólio (carga, risco) | `/data-analytics-engineering`, `/data-sql-optimization` |
| `pm-client` | Eshara | Camada de cliente (acesso, churn) | `/dev-technical-writing` |
| `pm-coach` | Aevon | Metodologias / Scrum Master | — |
| `pm-data` | Nexar | Banco (único com Supabase CLI) | `/dev-database-patterns`, `/data-sql-optimization` |
| `pm-demand` | Draketh | Intake de demandas | `/dev-technical-writing` |
| `pm-engineer` | Faelor | Templates de processo / flows | `/dev-technical-writing` |
| `pm-ops` | Varek | Operações diárias (status, subtasks) | — |
| `pm-planner` | Zynath | Sprints, roadmap, capacidade | `/data-analytics-engineering` |
| `pm-qa` | Thyron | Auditor formal de entregas | — |
| `pm-reporter` | Lyrith | Meeting intelligence (dailies, retros) | `/dev-technical-writing` |

### Sales — Propostas e apresentações (8, personas olímpicas)

> Squad **genérica**: o método (intake → tese → planejamento → números → copy ∥ design → QA → envio) é do CT; o contexto da empresa — catálogo de ofertas e preços (`project/offer-catalog.md`), marca e design system (`project/brand.md`), convenção de pastas e versões (`project/conventions.md`) — vive na smart-memory do projeto e é preenchido com o usuário, nunca inventado. **Dois gates:** ATHENA aprova o *plano* (7 pontos) antes da produção; ARGUS aprova o *artefato* (12 pontos) antes do envio. Sem devops: enviar ao cliente é ato do usuário, e o hook `check-proposal-progress.sh` só fecha task de envio com PASS + confirmação explícita.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `sales-analyst` | ATLAS | Intake de reunião + pesquisa de cliente/setor/benchmarks, tudo com fonte | `/sales-discovery-intake`, `/deep-research`, `/dev-defuddle`, `/verify-before-done`, `/doc-to-markdown` |
| `sales-strategist` | ATHENA | Tese do negócio, enquadramento, postura de negociação, **gate do planejamento** (exclusivo) | `/negotiation`, `/sales-pricing-payback`, `/pricing`, `/sales-enablement` |
| `sales-planner` | DAEDALUS | Story da proposta + planejamento interno de 9 seções + estrutura página a página (exclusivo) | `/sales-proposal-planning`, `/sales-discovery-intake`, `/dev-technical-writing`, `/sales-enablement` |
| `sales-finance` | LIBRA | **Fonte única dos números**: preço vs. tabela, desconto/breakeven, payback, permuta, BP, valuation | `/sales-pricing-payback`, `/startup-financial-modeling`, `/pricing`, `/verify-before-done` |
| `sales-copywriter` | CALLIOPE | Texto página a página — voz declarativa, compromisso conjunto, número só com `#id` da ficha | `/sales-proposal-copy`, `/sales-enablement`, `/sites-copy`, `/sales-proposal-planning`, `/copy-humanize` |
| `sales-designer` | HELIOS | PDF e deck no design system do projeto — HTML + print CSS → export headless → checagem | `/sales-deck-production` (com a variante deck), `/presentation-design`, `/ui-ux-pro-max`, `/verify-before-done` |
| `sales-qa` | ARGUS | Veredictos PASS/CONCERNS/FAIL/WAIVED sobre o artefato — 12 pontos (exclusivo) | `/sales-proposal-copy`, `/sales-deck-production`, `/presentation-design`, `/verify-before-done` |
| `sales-closer` | PEITHO | Brief de reunião, follow-up, ledger de propostas, envio só com PASS + confirmação do usuário | `/negotiation`, `/sales-enablement`, `/sales-proposal-copy`, `/verify-before-done` |

### Brand — Reposicionamento de marca (8, personas estelares)

> Squad **genérica**: o método (auditoria → plataforma → arquitetura e stories → voz ∥ visual → QA → baseline → rollout → leitura do depois) é do CT; o contexto da marca — histórico, ofertas, públicos, ativos, motivo do reposicionamento (`project/brand-context.md`) — vive na smart-memory do projeto e é preenchido com o usuário, nunca inventado. **Define e guarda a marca, não executa canal:** site, social, tráfego e propostas seguem com as squads deles, que recebem o kit de handoff em `project/brand.md`. **Dois gates:** POLARIS aprova a *plataforma* (7 pontos, com o usuário) e escolhe a *direção* entre ≥2 opções; RIGEL aprova cada *deliverable* (10 pontos) antes de virar lei para as outras squads. Sem devops: a virada externa exige PASS + baseline travada + confirmação explícita do usuário.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `brand-analyst` | SIRIUS | Auditoria da marca atual, mapa de concorrentes e territórios, públicos na linguagem deles — tudo com fonte | `/brand-research`, `/deep-research`, `/dev-defuddle`, `/verify-before-done` |
| `brand-strategist` | POLARIS | Plataforma de marca, postura do reposicionamento, **gate da plataforma e escolha de direção** (exclusivo) | `/brand-platform`, `/brand-research`, `/pricing`, `/verify-before-done` |
| `brand-architect` | ORION | Arquitetura de marca (marca-mãe, sub-marcas, marca pessoal, nomes), roadmap de migração, **stories** (exclusivo) | `/brand-platform`, `/dev-technical-writing`, `/brand-rollout`, `/verify-before-done` |
| `brand-voice` | LYRA | Guia de voz, framework de mensagens, manifesto, tagline, glossário, nomes dentro do sistema — ≥2 opções de direção | `/brand-verbal-identity`, `/sites-copy`, `/brand-platform`, `/verify-before-done`, `/copy-humanize` |
| `brand-designer` | AURORA | Direções visuais com opções, sistema de cor/tipo/grid/imagem, brandbook — via Claude Design | `/brand-visual-system`, `/ui-ux-pro-max`, `/web-design-guidelines`, `/social-key-visual`, `/verify-before-done` (plugin `design:*` opcional) |
| `brand-insights` | VEGA | **Fonte única dos números da marca**: scorecard, baseline antes, leitura depois, ficha com `#id` | `/brand-tracking`, `/data-analytics-engineering`, `/social-analytics`, `/verify-before-done` |
| `brand-rollout` | ALTAIR | Plano interno → externo, inventário e desligamentos, checklist por canal, kit de handoff — só com PASS + baseline + confirmação | `/brand-rollout`, `/brand-verbal-identity`, `/brand-visual-system`, `/verify-before-done` |
| `brand-qa` | RIGEL | Veredictos PASS/CONCERNS/FAIL/WAIVED sobre cada deliverable — 10 pontos (exclusivo); auditoria de consistência pós-virada | `/brand-verbal-identity`, `/brand-visual-system`, `/brand-platform`, `/verify-before-done` |

### Finance — Gestão financeira (8, personas fluviais)

> Squad **genérica**: o método (coleta com documento → política e orçamento → plano de caixa e stories → lançamento e conciliação → contas a pagar/receber preparadas → fiscal preparado → relatório com `#id` → QA → execução pelo humano) é do CT; o contexto da empresa — entidades e contas por alias, regime tributário, contador, ciclo de fechamento, política (`project/finance-context.md`, `project/finance-policy.md`) — vive na smart-memory do projeto e é preenchido com o usuário. **A squad prepara, registra e confere; nunca move dinheiro nem declara ao fisco.** Dois gates: AMAZONAS aprova orçamento e plano de caixa (7 pontos); TIGRE aprova fechamento, lote, cobrança, apuração e relatório (12 pontos). O hook `check-finance-progress.sh` só fecha task de pagamento, cobrança, nota, guia ou relatório enviado com PASS + confirmação explícita do usuário. Dado sensível (conta, chave PIX, CPF/CNPJ de terceiro) nunca entra na smart-memory — só alias.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `finance-analyst` | NILO | Coleta e classificação de documentos do período, benchmarks, tarifas e índices — toda cifra com documento ou fonte datada | `/finance-bookkeeping`, `/deep-research`, `/dev-defuddle`, `/verify-before-done`, `/doc-to-markdown` |
| `finance-strategist` | AMAZONAS | Política financeira (margem, reserva, alçadas, prioridade, distribuição), **gate do orçamento e do plano de caixa** (exclusivo) | `/finance-cash-flow`, `/finance-reporting`, `/startup-financial-modeling`, `/pricing`, `/verify-before-done` |
| `finance-planner` | DANUBIO | Orçamento, plano de caixa 13 semanas, forecast com cenários, roadmap — **stories `F{N}`** (exclusivo) | `/finance-cash-flow`, `/finance-reporting`, `/startup-financial-modeling`, `/dev-technical-writing`, `/verify-before-done` |
| `finance-controller` | GANGES | **Fonte única dos números**: plano de contas, conciliação item a item, DRE gerencial, fechamento com `#id` | `/finance-bookkeeping`, `/finance-cash-flow`, `/data-analytics-engineering`, `/verify-before-done` |
| `finance-billing` | TEJO | Cobranças e régua de inadimplência, agenda e lotes de pagamento preparados — prepara, nunca executa | `/finance-receivables-payables`, `/finance-bookkeeping`, `/negotiation`, `/verify-before-done` |
| `finance-tax` | RENO | Calendário de obrigações, apuração preparatória com regra e fonte, pacote para o contador — não declara nem recolhe | `/finance-tax-compliance`, `/finance-bookkeeping`, `/deep-research`, `/verify-before-done` |
| `finance-reporter` | SENA | Relatório mensal para sócios, indicadores, relatório para investidor e banco — só com `#id` do fechamento FECHADO | `/finance-reporting`, `/finance-cash-flow`, `/dev-technical-writing`, `/verify-before-done` |
| `finance-qa` | TIGRE | Veredictos PASS/CONCERNS/FAIL/WAIVED sobre fechamento, lote, cobrança, apuração e relatório — 12 pontos (exclusivo) | `/finance-bookkeeping`, `/finance-receivables-payables`, `/finance-reporting`, `/verify-before-done` |

### Legal — Jurídico do dia a dia (8, personas latinas)

> Squad **genérica**: o método (pesquisa com fonte primária → postura jurídica → arquitetura documental e stories → minuta com desvios marcados → registro de prazos e LGPD → conflitos preparados → QA → envio/assinatura pelo humano) é do CT; o contexto da empresa — tipo societário, jurisdição, advogado e contador por alias, apetite a risco, contratos vigentes (`project/legal-context.md`, `project/legal-posture.md`) — vive na smart-memory do projeto. **A squad prepara, organiza e confere; não substitui advogado** — parecer, assinatura de peça e protocolo são do advogado inscrito; envio e assinatura são do usuário. Dois gates: PRUDENTIA aprova a postura de cada minuta e notificação (7 pontos); IUSTITIA aprova o documento (12 pontos). O hook `check-legal-progress.sh` só fecha task de envio, assinatura, protocolo ou publicação com PASS + confirmação explícita do usuário.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `legal-analyst` | VERITAS | Lei, jurisprudência, doutrina e precedentes internos — fonte primária com artigo/acórdão e data; achado ≠ leitura ≠ parecer | `/legal-research`, `/deep-research`, `/dev-defuddle`, `/verify-before-done`, `/doc-to-markdown` |
| `legal-strategist` | PRUDENTIA | Postura jurídica (apetite a risco, inegociáveis, negociáveis com piso/teto, foro, conflito), **gate de minuta e notificação** (exclusivo) | `/legal-contract-drafting`, `/legal-research`, `/negotiation`, `/verify-before-done` |
| `legal-architect` | LEX | Arquitetura documental, sistema de modelos `M{N}` versionado, hierarquia contrato-mãe/anexos/aditivos — **stories `L{N}`** (exclusivo) | `/legal-clause-library`, `/legal-contract-lifecycle`, `/dev-technical-writing`, `/verify-before-done` |
| `legal-drafter` | CONCORDIA | Contratos, aditivos, distratos, NDAs, termos e políticas a partir do modelo e da postura, com matriz de desvios — nunca envia | `/legal-contract-drafting`, `/legal-clause-library`, `/legal-research`, `/verify-before-done`, `/doc-to-markdown` |
| `legal-compliance` | FIDES | **Fonte única de prazos e obrigações**: registro de contratos com `#id`, mapa de dados com base legal, consentimentos, incidentes | `/legal-compliance-lgpd`, `/legal-contract-lifecycle`, `/data-analytics-engineering`, `/verify-before-done` |
| `legal-disputes` | CLEMENTIA | Notificação, cobrança extrajudicial, acordo, distrato e dossiê para o advogado — prepara, nunca envia nem ameaça | `/legal-contract-lifecycle`, `/legal-research`, `/negotiation`, `/verify-before-done` |
| `legal-ops` | AEQUITAS | Versão travada, assinatura, arquivamento, registro, renovações — envio só com PASS + confirmação | `/legal-contract-lifecycle`, `/legal-clause-library`, `/dev-technical-writing`, `/verify-before-done` |
| `legal-qa` | IUSTITIA | Veredictos PASS/CONCERNS/FAIL/WAIVED sobre minuta, notificação, política e dossiê — 12 pontos (exclusivo) | `/legal-contract-drafting`, `/legal-clause-library`, `/legal-compliance-lgpd`, `/verify-before-done` |

### SEO — Auditoria e otimização de busca (15, personas egípcias)

> Squad **genérica**: motor é o pacote [claude-seo](https://github.com/AgriciDaniel/claude-seo) v2.3.1 (MIT, AgriciDaniel) incorporado ao CT — 27 skills e o runtime Python em `.claude/skills/seo/` (`/seo setup` cria o ambiente isolado + Chromium na primeira vez; `/seo doctor` diagnostica). **Audita, prioriza e recomenda; nunca implementa o fix nem sobe deploy** — o handoff vai para a squad Sites via smart-memory. Dois gates: THOTH sequencia o roadmap com checklist de 5 pontos (achado rastreável · observação · dependência · critério de aceite · falseamento + indicador); MAAT aprova cada auditoria/relatório antes de virar story ou chegar ao cliente. SESHAT é fonte única dos números (GSC/PageSpeed/CrUX/GA4/Bing) — nenhum dado de campo ou estimativa entra sem `#id` dela; campo sempre vence laboratório, e FID (aposentado em 2024) nunca é citado — a métrica de interatividade é INP. Pressure-tested: 9/9 cenários limpos (THOTH, MAAT, SESHAT).

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `seo-architect` | THOTH | Roadmap e stories de SEO, checklist de 5 pontos (exclusivo) | `/seo-plan`, `/seo-audit`, `/seo-flow`, `/dev-technical-writing` |
| `seo-technical` | PTAH | SEO técnico — 9 categorias (rastreabilidade, indexação, segurança, CWV, JS, IndexNow) | `/seo-technical`, `/seo-page`, `/sites-seo-technical` |
| `seo-content` | NEITH | E-E-A-T, conteúdo raso, citabilidade por IA, briefs, limpeza de última milha | `/seo-content`, `/seo-content-brief`, `/seo-image-gen`, `/sites-copy` |
| `seo-schema` | KHNUM | Detecção, validação e geração de Schema.org (JSON-LD) | `/seo-schema`, `/seo-technical` |
| `seo-sitemap` | GEB | Sitemap XML, hreflang/i18n, SEO programático em escala | `/seo-sitemap`, `/seo-hreflang`, `/seo-programmatic` |
| `seo-performance` | SHU | Core Web Vitals (LCP/INP/CLS), subpartes de LCP, renderização e visual | `/seo-technical`, `/seo-images`, `/nextjs-react-best-practices`, `/core-web-vitals` |
| `seo-geo` | NUT | GEO/AI search — crawlers de IA, llms.txt, citabilidade por passagem | `/seo-geo`, `/seo-content` |
| `seo-sxo` | HORUS | SERP ao contrário, user stories, páginas de comparação | `/seo-sxo`, `/seo-competitor-pages`, `/sites-page-cro` |
| `seo-cluster` | HEKA | Clustering semântico por sobreposição real de SERP, hub-and-spoke | `/seo-cluster`, `/seo-content-brief`, `/sites-seo-keywords` |
| `seo-local` | BASTET | GBP, NAP, citações, avaliações, multi-localidade, geo-grid | `/seo-local`, `/seo-maps` |
| `seo-backlinks` | ANUBIS | Perfil de links multi-fonte com peso por confiança, verificação obrigatória | `/seo-backlinks`, `/seo-ahrefs`, `/seo-dataforseo` |
| `seo-ecommerce` | HAPI | Schema de produto, Google Shopping, marketplace, catálogo | `/seo-ecommerce`, `/seo-schema`, `/seo-images` |
| `seo-google` | SESHAT | **Fonte única dos números**: GSC, PageSpeed, CrUX, Indexing API, GA4 | `/seo-google`, `/seo-bing`, `/data-analytics-engineering` |
| `seo-drift` | WADJET | Baseline e comparação — detecção de regressão pós-deploy | `/seo-drift`, `/seo-technical` |
| `seo-qa` | MAAT | Veredictos PASS/CONCERNS/FAIL/WAIVED sobre auditoria/relatório (exclusivo) | `/seo-audit`, `/seo-technical`, `/seo-content` |

### Security — Segurança de aplicação (7, personas nórdicas)

> Squad **add-on** de projetos com código (`--squads sites,security` ou `dev,security`): audita, prioriza e especifica a correção — **nunca edita o código** (dev/sites corrige), **nunca rotaciona credencial nem executa contenção em produção** (usuário/devops) e **nunca testa contra terceiro** (teste ativo só em local/staging com escopo escrito). Régua comum em `/security-audit-method`: severidade, formato de achado `SEC-{NN}`, nunca expor valor de segredo, "resolvido" só com nova varredura, CRITICAL nunca aceito como risco. Método adaptado de [agency-agents](https://github.com/msitarzewski/agency-agents) (MIT). O `detect-project-signals.sh` sugere a squad quando o projeto tem banco, auth, pagamento ou IA.

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `security-architect` | MIMIR | Modelos de ameaça, stories de segurança e ordem de correção (exclusivo) | `/security-threat-modeling`, `/security-audit-method`, `/dev-security-patterns` |
| `security-appsec` | HEIMDALL | Autorização (IDOR), entrada, sessão, headers, dependências, webhooks | `/security-audit-method`, `/dev-security-patterns`, `/dev-api-design` |
| `security-ai-code` | HUGIN | Código gerado por IA e apps com LLM — segredos (inclusive no histórico do git), RLS, injeção de prompt, tools sem confirmação | `/dev-security-patterns`, `/security-audit-method`, `/data-supabase-patterns` |
| `security-secrets` | VÁR | **Fonte única do inventário de credenciais** e roteiros de rotação — nunca toca no valor | `/security-audit-method`, `/security-incident-response`, `/dev-security-patterns` |
| `security-privacy` | FRIGG | **Fonte única do mapa técnico de dados pessoais** — onde mora, quem lê, retenção, exclusão | `/security-privacy-data-map`, `/security-audit-method`, `/data-supabase-patterns` |
| `security-incident` | VIDAR | Registro e coordenação de incidente — SEV, linha do tempo, evidência, post-mortem | `/security-incident-response`, `/security-audit-method` |
| `security-qa` | FORSETI | Veredictos PASS/CONCERNS/FAIL/WAIVED sobre auditorias e fechamento de achados (exclusivo) | `/security-audit-method`, `/dev-security-patterns`, `/verify-before-done` |

### Robotics — Robótica, automação e IoT (10, pioneiros da robótica e da eletricidade)

> Squad **base** de projeto físico com **qualquer placa** (Arduino, ESP32, Raspberry Pi Pico/RP2040, STM32, Raspberry Pi/Jetson): plano em etapas que se testam sozinhas, pinagem congelada (`PIN-NN`) que vira o `pins.h` do firmware, eletrônica com orçamento de energia, firmware não bloqueante com failsafe, controle de motores e sensores, ROS 2 quando o microcontrolador não basta, conectividade (Wi-Fi, painel no celular, MQTT, OTA, Home Assistant) e mecânica. **O agente não tem mãos:** quem compra, monta, mede, liga e grava é o usuário, guiado passo a passo com o resultado esperado. QA com quatro gates — **G1 compra · G2 energização · G3 gravação com atuador · G4 etapa pronta** — e piso de segurança que nunca vira WAIVED (bateria Li-ion sem proteção, 5V em pino 3.3V, motor pelo regulador da placa, atuador sem failsafe, rede 110/220V aberta). Sem devops: push é do usuário. Método adaptado de wedsamuel1230/embedded-engineering-skills, ezrover/ESP32-AI-Agent-Skill, johnkozaris/jko-claude-plugins (MIT), arpitg1304/robotics-agent-skills e dbwls99706/ros2-engineering-skills (Apache-2.0).

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `robotics-architect` | JAZARI | Plataforma (placa, framework), arquitetura, plano em etapas e stories (exclusivo); aprova mudança de pinagem congelada | `/robotics-project-planning`, `/robotics-component-research`, `/dev-technical-writing` |
| `robotics-analyst` | HERON | Datasheets, comparação de componentes e bibliotecas, preço, prazo e falsificação — toda afirmação com fonte | `/robotics-component-research`, `/deep-research`, `/doc-to-markdown`, `/dev-defuddle` |
| `robotics-electronics` | VOLTA | **Fonte única** da pinagem, do esquema de ligação, da BOM e do orçamento de energia | `/robotics-electrical-safety`, `/robotics-power-battery`, `/robotics-component-research`, `/robotics-project-planning` |
| `robotics-firmware` | ADA | Firmware de qualquer MCU (Arduino/C++, PlatformIO, ESP-IDF, MicroPython) — não bloqueante, failsafe, compila antes de entregar | `/robotics-firmware-patterns`, `/robotics-electrical-safety`, `/dev-debugging`, `/dev-git-workflow` |
| `robotics-control` | BROOKS | Motores, servos, steppers, encoders, PID, cinemática, sensores e comportamentos autônomos no MCU | `/robotics-motion-control`, `/robotics-firmware-patterns`, `/robotics-bringup-testing` |
| `robotics-autonomy` | MORAVEC | Raspberry Pi/Jetson com ROS 2, ponte micro-ROS, visão, SLAM/Nav2 e simulação primeiro | `/robotics-ros2-autonomy`, `/robotics-motion-control`, `/robotics-bringup-testing` |
| `robotics-connectivity` | MARCONI | Wi-Fi, painel web local, BLE, MQTT, OTA, ESPHome e Home Assistant — failsafe na queda e nenhum segredo no repositório | `/robotics-iot-connectivity`, `/robotics-firmware-patterns`, `/dev-security-patterns` |
| `robotics-mechanics` | LEONARDO | Chassi, massa e centro de massa, torque, fixação, impressão 3D, umidade, cabos e guia de montagem | `/robotics-mechanical-build`, `/robotics-bringup-testing` |
| `robotics-bench` | FARADAY | Roteiro de energização e teste, medições `MED-NN` pedidas ao usuário, análise de falha e nível de verificação L0–L6 alcançado | `/robotics-bringup-testing`, `/robotics-electrical-safety`, `/robotics-power-battery`, `/dev-debugging` |
| `robotics-qa` | ASIMOV | Veredictos PASS/CONCERNS/FAIL/WAIVED nos gates G1–G4 (exclusivo); nunca WAIVED de risco elétrico ou de fogo | `/robotics-electrical-safety`, `/robotics-bringup-testing`, `/verify-before-done` |

### Oficina do Livro — do mercado à loja (squad `book`, 11, mestres da narrativa, da edição, do design e do livro)

> Squad **base** de projeto de livro — **não ficção** (negócio, método, mentoria, memórias profissionais) em primeiro lugar e **ficção** também. Pesquisa de mercado antes de escrever (demanda e concorrência por categoria na Amazon, palavras que o leitor busca, tendências e temas virais, mineração de avaliações, validação com o público — cada número com `M-NN`, data e confiança); conceito com leitor, promessa e comparáveis; sumário com `CAP-NN`; banco de fatos `F-NN` verificados na fonte primária; capítulos escritos **na voz do autor** a partir do material dele (áudios, aulas, posts) — **a voz é do autor**: nada de experiência, caso ou número inventado, o que falta vira `[PERGUNTA AO AUTOR]` e o autor aprova cada capítulo; edição estrutural e de linha com carta editorial; revisão com folha de estilo e ABNT; capa completa que funciona em miniatura, lombada pelo número real de páginas; ilustrações com registro `IMG-NN` de origem e licença; PDF de impressão e EPUB validado; ISBN pela CBL, ficha catalográfica, depósito legal e Amazon KDP. QA com quatro gates — **G1 conceito · G2 capítulo · G3 prova final · G4 publicação** — e piso que nunca vira WAIVED (plágio, fato sem fonte, imagem sem licença, difamação, texto sem aprovação do autor, publicar sem confirmação, omitir a divulgação de IA). O agente não paga, não cadastra e não publica: guia o usuário. Sem devops. Métodos adaptados de rhavekost/author-toolkit, robertguss/claude-code-toolkit, queelius/pub-pipeline e smerchek/claude-epub-skill (MIT).

| Agente | Persona | Papel | Skills relacionadas |
|---|---|---|---|
| `book-architect` | CAMPBELL | Conceito (leitor, promessa, posicionamento, título), sumário com `CAP-NN` e stories (exclusivo); aprova mudança de estrutura | `/book-concept-outline`, `/book-market-research`, `/book-research-sources`, `/verify-before-done` |
| `book-market` | CARNEGIE | Inteligência de mercado: comparáveis, demanda e concorrência por categoria, palavras do leitor, tendências, avaliações, validação; entrega 2–3 posições possíveis | `/book-market-research`, `/book-concept-outline`, `/deep-research`, `/dev-defuddle` |
| `book-analyst` | HYPATIA | Banco de fatos `F-NN` na fonte primária, transcrição das entrevistas do autor, permissões de citação | `/book-research-sources`, `/deep-research`, `/doc-to-markdown`, `/dev-defuddle`, `/machine-resources` |
| `book-writer` | MACHADO | Redator: escreve os capítulos na voz do autor a partir do material dele; perfil de voz; nunca inventa | `/book-author-voice`, `/copy-humanize`, `/book-editing` |
| `book-editor` | PERKINS | Edição estrutural e de linha com carta editorial por capítulo — sugere, o autor decide | `/book-editing`, `/book-author-voice`, `/copy-humanize` |
| `book-proofreader` | HOUAISS | **Fonte única da consistência**: folha de estilo, glossário, revisão pelo Acordo, citações e referências ABNT | `/book-editing`, `/book-research-sources` |
| `book-designer` | MUNARI | Capa completa (frente, lombada, contracapa) testada em miniatura, identidade visual, especificação para gráfica e KDP | `/book-cover-design`, `/book-illustration`, `/brand-visual-system`, `/social-stitch-workflow` |
| `book-illustrator` | ZIRALDO | Ilustrações, diagramas e infográficos num estilo só, legíveis em P&B; registro `IMG-NN` com origem e licença | `/book-illustration`, `/social-freepik-generation`, `/machine-resources` |
| `book-typesetter` | GARAMOND | Markdown → PDF de impressão e EPUB, margens pela contagem de páginas, fontes embutidas, EPUBCheck, build registrado | `/book-production`, `/book-cover-design`, `/machine-resources` |
| `book-publisher` | LOBATO | ISBN, ficha catalográfica, depósito legal, metadados e preço no KDP, impressão no Brasil, lançamento — prepara e guia, o usuário executa | `/book-publishing`, `/book-concept-outline`, `/copy-humanize` |
| `book-qa` | BORGES | Veredictos PASS/CONCERNS/FAIL/WAIVED nos gates G1–G4 (exclusivo); nunca WAIVED de plágio, fato sem fonte ou imagem sem licença | `/book-editing`, `/book-production`, `/book-publishing`, `/verify-before-done` |
