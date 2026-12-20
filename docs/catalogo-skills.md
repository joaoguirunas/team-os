> Catálogo movido do [README](../README.md) para manter a porta de entrada curta. Voltar ao [README](../README.md).

# Catálogo completo de skills

As **144 skills** do pack, todas diretórios reais e versionados em `.claude/skills/` (repositório self-contained). Gerado a partir dos arquivos do pack: **para que serve** resume a `description` da skill; **usada por** são os agentes que a citam no próprio arquivo (o `*install` leva a um projeto exatamente as skills citadas pelos agentes instalados, mais a `team-os`).

Índice rápido: Orquestração (3) · Transversais (16) · Dev (10) · Dados e IA (6) · Sites (9) · SEO (27) · Security (4) · Robotics (10) · Oficina do Livro (9) · Social (13) · Instagram (3) · TikTok (2) · YouTube (4) · LinkedIn (2) · Traffic (4) · Sales (6) · Brand (6) · Finance (5) · Legal (5) = **144**.

#### Orquestração (CT) (3)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`team-os`** | Bootstrap e orquestração da sessão: Agent Teams, smart-memory (Discovery), proposta de time, `*grill`, `*compact`. Vai para todo projeto | `dev-architect`, `pm-data`, `sites-architect`, `traffic-strategist` |
| **`team-os-creator`** | Factory do pack, só no CT: cria, audita, instala, propaga e atualiza agentes e skills; Command Center e mapa do pack (8788) | você, numa sessão no CT (nenhum agente) |
| **`sala-de-controle`** | Sala de Controle, só no CT: lê todas as sessões e a etapa de cada projeto, despacha pedidos e abre o painel ao vivo (8787) | você, numa sessão no CT (nenhum agente) |

#### Transversais (qualquer squad) (16)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`machine-resources`** | Mede a máquina (memória livre, núcleos, swap) antes de processo pesado — Whisper, IA local, vídeo, build — e diz quantos jobs cabem juntos sem travar o computador | todos os 121 agentes (regra 9 do Native Teams Protocol) e o lead do `/team-os` |
| **`verify-before-done`** | Evidência antes de afirmação: verificação obrigatória antes de dizer que algo está pronto ou corrigido | 53 agentes de 12 squads — brand (todos, 8) · finance (todos, 8) · legal (todos, 8) · dev (5) · sales (5) · sites (5) · pm (4) · linkedin (todos, 3) · youtube (todos, 3) · tiktok (2) · security (1) · traffic (1) |
| **`copy-humanize`** | Checklist para tirar a "cara de IA" de texto em pt-BR: tiques, clichês, painel de 5 sinais e ajuste por canal | 7 agentes de 7 squads — brand (1) · instagram (1) · linkedin (1) · sales (1) · tiktok (1) · traffic (1) · youtube (1) |
| **`deep-research`** | Pesquisa multi-fonte com rastreio de citações, evidência persistida e relatório estruturado | 9 agentes de 8 squads — finance (2) · brand (1) · dev (1) · instagram (1) · legal (1) · sales (1) · sites (1) · youtube (1) |
| **`doc-to-markdown`** | Converter PDF, DOCX, XLSX, PPTX, ODT, RTF e HTML em Markdown na própria máquina; nada sai dela | `finance-analyst`, `legal-analyst`, `legal-drafter`, `sales-analyst` |
| **`ui-craft`** | Ofício de interface sem cara de IA: tokens, ~30 sinais a evitar, tipografia, movimento com propósito e gate visual | 6 agentes de 2 squads — dev (3) · sites (3) |
| **`ui-ux-pro-max`** | Banco pesquisável de UI/UX: estilos, paletas, pares de fonte, regras de UX e guias por stack | 5 agentes de 5 squads — brand (1) · dev (1) · sales (1) · sites (1) · traffic (1) |
| **`web-design-guidelines`** | Revisar UI contra as Vercel Web Interface Guidelines, com violações em formato arquivo:linha | `brand-designer`, `dev-ux`, `sites-qa`, `sites-ux` |
| **`accessibility`** | Auditar e corrigir acessibilidade WCAG 2.2 com evidência (Lighthouse/axe, teclado, leitor de tela) | `dev-ux`, `sites-qa`, `sites-ux` |
| **`core-web-vitals`** | Diagnosticar e corrigir LCP, INP e CLS com dado de campo × laboratório e correção por framework | `dev-dev-delta`, `seo-performance`, `sites-dev-delta` |
| **`nextjs-react-best-practices`** | Performance em React e Next.js: waterfalls, bundle, Server Components, data fetching e re-renders | `dev-dev-alpha`, `seo-performance`, `sites-dev-alpha` |
| **`testing-playwright-e2e`** | Testes E2E com Playwright: locators resilientes, fixtures, auth, mocking de rede e combate a flaky | `dev-qa`, `sites-qa` |
| **`negotiation`** | Preparar e conduzir negociação: empatia tática, perguntas calibradas, BATNA e método Ackerman (Voss) | 5 agentes de 3 squads — legal (2) · sales (2) · finance (1) |
| **`pricing`** | Estratégia de preço e empacotamento: tiers, freemium, métrica de valor, Van Westendorp e pricing page | `brand-strategist`, `finance-strategist`, `sales-finance`, `sales-strategist` |
| **`presentation-design`** | Desenhar e avaliar apresentações que comunicam: estrutura, slides e revisão | `sales-designer`, `sales-qa` |
| **`startup-financial-modeling`** | Modelo financeiro de 3–5 anos para startup: receita, custos, caixa, burn, runway e cenários | `finance-planner`, `finance-strategist`, `sales-finance` |

#### Dev (10)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`dev-api-design`** | Design de APIs: REST, tRPC, contratos, versionamento e respostas de erro padronizadas | 7 agentes de 3 squads — dev (3) · sites (3) · security (1) |
| **`dev-database-patterns`** | Padrões de banco: migrations seguras, índices, detecção de N+1, soft delete e pooling | `dev-data-engineer`, `sites-data` |
| **`dev-debugging`** | Depuração pela causa raiz: reproduzir, localizar, reduzir, corrigir e proteger com teste de regressão | `dev-dev-beta`, `dev-dev-delta`, `dev-qa`, `sites-dev-delta` |
| **`dev-defuddle`** | Extrair Markdown limpo de páginas web (Defuddle CLI), sem nav, anúncios e barras laterais | 7 agentes de 6 squads — dev (2) · brand (1) · finance (1) · legal (1) · sales (1) · sites (1) |
| **`dev-error-handling`** | Resiliência: retry, circuit breaker, timeouts, error boundaries, logs estruturados e observabilidade | `dev-dev-delta`, `sites-dev-delta` |
| **`dev-git-workflow`** | Fluxo git: estratégia de branch, conventional commits, templates de PR, merge e autoridade de push | `dev-devops`, `sites-devops` |
| **`dev-security-patterns`** | Segurança de app: auth, autorização, RLS, OWASP top 10, segredos e armadilhas de código gerado por IA | 11 agentes de 3 squads — security (5) · dev (3) · sites (3) |
| **`dev-technical-writing`** | Documentação técnica: ADRs, specs de módulo e decision logs em Markdown com Mermaid | 12 agentes de 8 squads — pm (3) · finance (2) · legal (2) · brand (1) · dev (1) · sales (1) · seo (1) · sites (1) |
| **`dev-testing-strategy`** | Estratégia de testes: pirâmide, cobertura mínima, unit × integração × E2E e mocking | 6 agentes de 2 squads — dev (3) · sites (3) |
| **`dev-typescript-patterns`** | TypeScript idiomático: types × interfaces, generics, discriminated unions e padrões de domínio | 6 agentes de 2 squads — dev (3) · sites (3) |

#### Dados e IA (6)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`ai-ml-data-science`** | Ciência de dados e ML: EDA, feature engineering, modelagem, avaliação e handoff para produção | `dev-data-performance` |
| **`ai-ml-timeseries`** | Previsão de séries temporais: LightGBM, Transformers, validação temporal e deploy | `dev-data-performance` |
| **`data-analytics-engineering`** | Analytics engineering: modelos dbt, definição de métricas e camada semântica para BI | 7 agentes de 6 squads — pm (2) · brand (1) · dev (1) · finance (1) · legal (1) · seo (1) |
| **`data-lake-platform`** | Data lake e lakehouse: ingestão, CDC, Iceberg/Delta/Hudi, Trino/DuckDB e governança | `dev-bi` |
| **`data-sql-optimization`** | Otimização de SQL em OLTP: EXPLAIN, índices, schema, migrations e alta disponibilidade | `dev-bi`, `pm-data` |
| **`data-supabase-patterns`** | Postgres e Supabase: índices, RLS performática, pooling, locking e diagnóstico com EXPLAIN | 5 agentes de 4 squads — security (2) · dev (1) · pm (1) · sites (1) |

#### Sites (9)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`sites-canvas-design`** | Visual que CSS não resolve: Canvas HTML5 e SVG para gráficos, partículas e fundos custom | `sites-ux` |
| **`sites-copy`** | Copy de site: estratégia de conteúdo, frameworks (AIDA, PAS, StoryBrand) e revisão editorial | 6 agentes de 4 squads — sites (3) · brand (1) · sales (1) · seo (1) |
| **`sites-deployment`** | Deploy de Next.js ou Astro em Vercel, Netlify e Cloudflare Pages, com CI/CD e release | `sites-devops` |
| **`sites-frontend-stack`** | Stack de site: Next.js App Router ou Astro, Tailwind v4, shadcn/ui e Motion | `sites-architect`, `sites-dev-alpha`, `sites-ux` |
| **`sites-page-cro`** | Conversão de página: estrutura de landing, hierarquia, provas, CTAs e redução de fricção | `seo-sxo`, `sites-dev-gamma` |
| **`sites-scroll-motion`** | Scroll cinematográfico, parallax, GSAP e 3D, sempre com prefers-reduced-motion | `sites-dev-alpha`, `sites-dev-gamma`, `sites-ux` |
| **`sites-seo-keywords`** | Pesquisa de keywords: intenção de busca, clustering e mapeamento de termos por página | `seo-cluster`, `sites-analyst` |
| **`sites-seo-technical`** | SEO técnico no código (Next.js ou Astro): meta tags, schema, sitemap, robots e Core Web Vitals | 6 agentes de 2 squads — sites (5) · seo (1) |
| **`sites-ux-interaction`** | UX e interação de site: header sticky, nav mobile, micro-interações e animação de entrada | `sites-dev-alpha`, `sites-ux` |

#### SEO (27)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`seo`** | Orquestradora da squad SEO e runtime Python (setup, doctor): auditoria, página, técnico, schema, conteúdo, GEO | squad `seo` inteira (15) |
| **`seo-ahrefs`** | Dados Ahrefs via MCP: domínios de referência, backlinks, keywords orgânicas e Content Explorer | `seo-backlinks` |
| **`seo-audit`** | Auditoria SEO completa: rastreia até 500 páginas, aciona até 14 especialistas e gera health score | `seo-architect`, `seo-qa` |
| **`seo-backlinks`** | Perfil de backlinks: domínios de referência, âncoras, links tóxicos e gap contra concorrentes | `seo-backlinks` |
| **`seo-bing`** | Bing Webmaster Tools e IndexNow: visibilidade no Bing (base do Copilot) e submissão de URLs | `seo-google` |
| **`seo-cluster`** | Clusters semânticos pela sobreposição real de SERP, hub-and-spoke com matriz de links internos | `seo-cluster` |
| **`seo-competitor-pages`** | Páginas de comparação e alternativas ("X vs Y") com matriz de features, schema e conversão | `seo-sxo` |
| **`seo-content`** | Qualidade de conteúdo e E-E-A-T, prontidão para citação por IA e limpeza final do rascunho | `seo-content`, `seo-geo`, `seo-qa` |
| **`seo-content-brief`** | Briefs de conteúdo competitivos: palavras por seção, scoring de concorrentes e templates por página | `seo-cluster`, `seo-content` |
| **`seo-dataforseo`** | Dados de SEO ao vivo via MCP DataForSEO: SERP, keywords, backlinks, local e menções em LLMs | `seo-backlinks` |
| **`seo-drift`** | "Git para SEO": baseline dos elementos críticos e detecção de regressão depois de deploy | `seo-drift` |
| **`seo-ecommerce`** | SEO de e-commerce: Google Shopping, marketplace, schema de produto e preços de concorrentes | `seo-ecommerce` |
| **`seo-flow`** | Framework FLOW (Find → Leverage → Optimize → Win): SEO guiado por evidência com prompts por estágio | `seo-architect` |
| **`seo-geo`** | GEO: visibilidade em AI Overviews, ChatGPT e Perplexity — crawlers de IA, llms.txt e citabilidade | `seo-geo` |
| **`seo-google`** | APIs Google: Search Console, PageSpeed, CrUX (25 semanas), Indexing API e GA4 orgânico | `seo-google` |
| **`seo-hreflang`** | Hreflang e SEO internacional: auditoria, validação de idioma/região e implementação correta | `seo-sitemap` |
| **`seo-image-gen`** | Imagens de IA para SEO (OG, hero, produto, infográfico) via Gemini/nanobanana — depende de MCP | `seo-content` |
| **`seo-images`** | Imagens para SEO e performance: alt text, peso, formato, responsivas, lazy loading e CLS | `seo-ecommerce`, `seo-performance` |
| **`seo-local`** | SEO local: Google Business Profile, NAP, citações, avaliações, schema local e multi-localidade | `seo-local` |
| **`seo-maps`** | Inteligência de mapas: geo-grid de ranking, GBP via API, avaliações e raio de concorrentes | `seo-local` |
| **`seo-page`** | Análise profunda de uma única URL: on-page, conteúdo, meta tags, schema, imagens e performance | `seo-technical` |
| **`seo-plan`** | Plano estratégico de SEO: templates por setor, análise competitiva, conteúdo e roadmap | `seo-architect` |
| **`seo-programmatic`** | SEO programático: páginas em escala a partir de dados, padrões de URL e proteção contra index bloat | `seo-sitemap` |
| **`seo-schema`** | Detectar, validar e gerar Schema.org em JSON-LD | `seo-ecommerce`, `seo-schema` |
| **`seo-sitemap`** | Analisar ou gerar sitemaps XML com templates por setor | `seo-sitemap` |
| **`seo-sxo`** | Search Experience: lê a SERP ao contrário, acha descasamento de tipo de página e pontua por persona | `seo-sxo` |
| **`seo-technical`** | SEO técnico em 9 categorias: rastreio, indexação, segurança, URL, mobile, CWV, schema, JS e IndexNow | 5 agentes — seo (5) |

#### Security (4)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`security-audit-method`** | Régua comum da squad Security: escopo, severidade, achado SEC-{NN}, três estados e fechamento por nova varredura | squad `security` inteira (7) |
| **`security-incident-response`** | Resposta a incidente: SEV1–SEV4, primeira hora, evidência, contenção planejada, rotação e post-mortem | `security-incident`, `security-secrets` |
| **`security-privacy-data-map`** | Mapa técnico de dados pessoais: onde mora, quem lê, para onde vai, retenção e exclusão provada | `security-privacy` |
| **`security-threat-modeling`** | Modelagem de ameaças leve: ativos, fronteiras, STRIDE por fronteira e requisitos testáveis | `security-architect` |

#### Robotics (10)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`robotics-project-planning`** | Plano em etapas, resolução da placa, physical gate, convenções de ids e arquivos, checklist de 5 pontos da story, controle de mudança da pinagem | `robotics-architect`, `robotics-electronics` |
| **`robotics-component-research`** | Ledger de afirmações com datasheet e página, limites elétricos, armadilhas de componentes de hobby, falsificação, maturidade de biblioteca, ficha de compra | `robotics-analyst`, `robotics-architect`, `robotics-electronics` |
| **`robotics-electrical-safety`** | Contrato antes de energizar: níveis lógicos 3.3V/5V, pinos proibidos por placa, cargas e flyback, desacoplamento, proteção, multímetro, piso de segurança dos gates | `robotics-electronics`, `robotics-firmware`, `robotics-bench`, `robotics-qa` |
| **`robotics-power-battery`** | Orçamento de energia com pico e stall, químicas, Li-ion/LiPo com BMS e carregador, regulação, "funciona no USB e não na bateria" | `robotics-electronics`, `robotics-bench` |
| **`robotics-firmware-patterns`** | Build reproduzível por plataforma, `pins.h` gerado, loop não bloqueante e máquina de estados, ISR e tasks, failsafe por heartbeat, recursos com limite | `robotics-firmware`, `robotics-control`, `robotics-connectivity` |
| **`robotics-motion-control`** | Interface única de movimento, drivers, sensores com leitura inválida = parar, PID com sintonia por log, cinemática diferencial, comportamentos em camadas, hierarquia de parada | `robotics-control`, `robotics-autonomy` |
| **`robotics-iot-connectivity`** | Wi-Fi AP/STA, painel web com WebSocket, BLE, MQTT, OTA com rollback, ESPHome e Home Assistant, segurança do dispositivo | `robotics-connectivity` |
| **`robotics-ros2-autonomy`** | Quando subir para ROS 2, ponte com o MCU, QoS, TF/URDF, SLAM e Nav2, visão, simulação primeiro, bringup com systemd, e-stop fora do ROS | `robotics-autonomy` |
| **`robotics-mechanical-build`** | Massa e centro de massa, torque e roda, fixação, impressão 3D, umidade e poeira, cabos, guia de montagem passo a passo | `robotics-mechanics` |
| **`robotics-bringup-testing`** | Escada de verificação L0–L6, roteiro de energização, medições `MED-NN`, teste suspenso, falhas provocadas com operador, resistência, análise de falha | `robotics-bench`, `robotics-qa`, `robotics-control`, `robotics-autonomy`, `robotics-mechanics` |

#### Oficina do Livro (9)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`book-concept-outline`** | Leitor e problema, promessa em uma linha, tese do autor, posicionamento contra comparáveis, testes de título, sumário com `CAP-NN`, plano em stories, checklist do G1; em ficção, premissa e bíblia | `book-architect`, `book-publisher` |
| **`book-market-research`** | Pesquisa de mercado editorial: demanda e concorrência por categoria com ranking da Amazon, palavras que o leitor busca, tendências e temas virais, coleta com Apify, mineração de avaliações, padrão de quem vende, posicionamento, validação e relatório com `M-NN` | `book-market`, `book-architect` |
| **`book-research-sources`** | Hierarquia de fontes, banco de fatos `F-NN`, verificação, transcrição dos áudios do autor (máquina medida antes), citações e permissões pela Lei 9.610/98 | `book-analyst`, `book-architect`, `book-proofreader` |
| **`book-author-voice`** | Perfil de voz a partir de amostras reais, material bruto em capítulo sem inventar (`[PERGUNTA AO AUTOR]`), anatomia do capítulo, aprovação do autor; em ficção, cena, diálogo e ponto de vista | `book-writer`, `book-editor` |
| **`book-editing`** | Três níveis na ordem (estrutural, linha, revisão), carta editorial, edição de linha que preserva a voz, Acordo Ortográfico, folha de estilo, ABNT, continuidade, checklist do G2 | `book-editor`, `book-proofreader`, `book-writer`, `book-qa` |
| **`book-cover-design`** | Brief, teste da miniatura em 160 px, hierarquia, capa completa com sangria, cálculo da lombada (KDP e gráfica), 300 dpi e CMYK, capa do e-book, contracapa e orelhas, checklist do G3 | `book-designer`, `book-typesetter` |
| **`book-illustration`** | Guia de estilo único, quando usar foto, diagrama ou tabela, legível em P&B, IA com consistência, registro `IMG-NN`, direitos e divulgação de IA na KDP, 300 dpi | `book-illustrator`, `book-designer` |
| **`book-production`** | Markdown → Pandoc → PDF de impressão (Typst ou LaTeX) e EPUB 3, formatos e margens oficiais, fontes embutidas, pré e pós-textuais, EPUBCheck e Kindle Previewer, `build-log.md` | `book-typesetter`, `book-qa` |
| **`book-publishing`** | ISBN pela CBL por formato, código de barras, ficha catalográfica, depósito legal, direitos, metadados e royalty do KDP, impressão no Brasil, checklist do G4, lançamento | `book-publisher`, `book-qa` |

#### Social — método comum (estúdio e plataformas) (13)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`social-analytics`** | Métricas sociais: outlier sobre a mediana da conta, retenção em 3 s, KPIs por objetivo e relatório | 12 agentes de 5 squads — traffic (6) · instagram (todos, 3) · brand (1) · linkedin (1) · tiktok (1) |
| **`social-apify-research`** | Pesquisa de tendências e concorrentes via Apify, com referências escolhidas pelo múltiplo de outlier | `instagram-content`, `tiktok-content`, `traffic-analyst` |
| **`social-carousel-design`** | Carrossel: capa de até 6 palavras, uma ideia por slide, CTA único e alt text, feito no Stitch | `instagram-content`, `linkedin-content`, `social-design`, `traffic-designer` |
| **`social-cinematic-composition`** | Composição cinematográfica para foto e vídeo: enquadramento, color grading e linguagem visual | `social-photo`, `traffic-designer` |
| **`social-copywriting`** | Copy social: linha antes do "mais", termos de busca, uma ação por post, CTA e hashtags enxutas | 7 agentes de 5 squads — linkedin (2) · traffic (2) · instagram (1) · tiktok (1) · youtube (1) |
| **`social-editorial-validation`** | Gate editorial comum: qualidade, estratégia, compliance, valor original, mídia sintética e direitos | 7 agentes de 5 squads — traffic (3) · instagram (1) · linkedin (1) · tiktok (1) · youtube (1) |
| **`social-format-specs`** | Specs técnicas por plataforma: dimensões, duração, peso, codecs e zonas seguras | 11 agentes de 6 squads — traffic (4) · linkedin (2) · tiktok (2) · instagram (1) · social (1) · youtube (1) |
| **`social-freepik-generation`** | Fotos com IA via Freepik: prompts eficazes, estilos fotográficos e specs por formato | `social-photo`, `traffic-designer` |
| **`social-heygen-avatar`** | Vídeo com avatar de IA via HeyGen: talking-head, image-to-video, dublagem e escolha de voz | `social-video` |
| **`social-key-visual`** | Key Visual de campanha: paleta, tipografia e elemento central para todas as peças derivadas | `brand-designer`, `social-design`, `traffic-designer` |
| **`social-scriptwriting`** | Roteiro de vídeo curto: 3 ganchos com nota, fala e texto de tela separados, loop final | 5 agentes de 4 squads — traffic (2) · instagram (1) · tiktok (1) · youtube (1) |
| **`social-stitch-workflow`** | Fluxo de design no Google Stitch: projeto, design system, telas, variantes e exportação | `social-design` |
| **`social-video-editing`** | Edição com ffmpeg: corte por fala e silêncio, legenda .srt, ducking/loudnorm e capítulos | `social-video` |

#### Instagram (3)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`instagram-dm-flows`** | Fluxos de DM (ManyChat por palavra-chave) e triagem de comentários — a squad escreve, o humano configura | `instagram-content`, `instagram-strategist` |
| **`instagram-publishing`** | Publicação orgânica via Meta (Instagram, Facebook, Threads) com PASS da VERA + confirmação; nunca impulsiona | `instagram-publisher`, `traffic-meta` |
| **`instagram-strategy`** | Estratégia orgânica no Instagram: pilares, papel de cada formato, mix, cadência e pauta | `instagram-content`, `instagram-strategist` |

#### TikTok (2)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`tiktok-marketing`** | TikTok orgânico: pilares, gancho nos 3 primeiros segundos, sons em alta (~48h), cadência e retenção | `tiktok-content`, `tiktok-publisher`, `tiktok-strategist`, `traffic-tiktok` |
| **`tiktok-publishing`** | Pacote de upload do TikTok para o usuário subir (arquivo, legenda, som, capa, rótulo de IA) e leitura de métricas | `tiktok-publisher`, `tiktok-strategist` |

#### YouTube (4)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`youtube-analytics`** | Leitura do canal em 24h/7d contra a mediana, retenção por cena e A/B de título/thumb com z ≥ 1,96 | `youtube-publisher`, `youtube-strategist` |
| **`youtube-packaging`** | Pacote do vídeo: título, texto de thumb, descrição, capítulos, tags e 2–3 variantes | `youtube-content`, `youtube-publisher`, `youtube-strategist` |
| **`youtube-publishing`** | Prontidão e pacote private + publishAt para o usuário subir no Studio (claims, direitos, mídia sintética) | `youtube-publisher`, `youtube-strategist` |
| **`youtube-scriptwriting`** | Roteiro longo e Shorts: 5 estruturas, gancho de 0–5 s, pontos de retenção e claims com fonte | `youtube-content`, `youtube-strategist` |

#### LinkedIn (2)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`linkedin-publishing`** | Pacote de publicação do LinkedIn sem automação: texto, PDF 1080×1350, alt text, destino e métricas exportadas | `linkedin-publisher`, `linkedin-strategist` |
| **`linkedin-strategy`** | Estratégia B2B no LinkedIn: tese, pilares, perfil pessoal × página, cadência, formatos e social selling | `linkedin-content`, `linkedin-strategist` |

#### Traffic (4)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`traffic-analytics-tracking`** | Analytics de campanha: GA4, GTM, plano de eventos, UTMs e atribuição multi-touch | `traffic-automation`, `traffic-bi`, `traffic-qa` |
| **`traffic-ga4-mcp`** | MCP oficial do GA4: relatórios, validação realtime pré-launch, funis e dicionário de métricas | 5 agentes — traffic (5) |
| **`traffic-google-ads-mcp`** | MCP oficial do Google Ads: GAQL, descoberta de contas, limites read-only e handoff para mutations | 5 agentes — traffic (5) |
| **`traffic-paid-ads-optimization`** | Tráfego pago: brief, estrutura de conta, budget, retargeting por funil e escala para Google, Meta, LinkedIn, TikTok | 6 agentes — traffic (6) |

#### Sales (6)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`sales-deck-production`** | Artefato final da proposta: HTML com print CSS → PDF headless, variante deck e checagem do PDF | `sales-designer`, `sales-qa` |
| **`sales-discovery-intake`** | Reunião, transcrição ou e-mails viram ficha de intake: dores, stack, sinais de compra, decisor e pendências | `sales-analyst`, `sales-planner` |
| **`sales-enablement`** | Materiais de vendas: sales deck, one-pager, doc de objeções, ROI por deal, demo script e playbook | `sales-closer`, `sales-copywriter`, `sales-planner`, `sales-strategist` |
| **`sales-pricing-payback`** | Economia da proposta: preço × tabela, desconto, breakeven, payback do cliente e alternativas | `sales-finance`, `sales-strategist` |
| **`sales-proposal-copy`** | Régua editorial de proposta: voz declarativa, objeção respondida pelo enquadramento, número só com origem | `sales-closer`, `sales-copywriter`, `sales-qa` |
| **`sales-proposal-planning`** | Planejamento interno da proposta em 9 seções, do diagnóstico à estrutura do PDF | `sales-copywriter`, `sales-planner` |

#### Brand (6)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`brand-platform`** | Plataforma e arquitetura de marca: propósito, promessa, posicionamento, provas e gate de 7 pontos | 7 agentes de 4 squads — brand (4) · linkedin (1) · tiktok (1) · youtube (1) |
| **`brand-research`** | Pesquisa para reposicionamento: auditoria da marca atual, concorrentes, territórios e públicos com fonte | `brand-analyst`, `brand-strategist` |
| **`brand-rollout`** | Implantação do reposicionamento: pré-condições, inventário de ativos, fases e kit de handoff | `brand-architect`, `brand-rollout` |
| **`brand-tracking`** | Medição de marca: scorecard do funil, share of voice, sentimento, linha de base e leitura do depois | `brand-insights` |
| **`brand-verbal-identity`** | Identidade verbal: tom em escala, dizemos/não dizemos, mensagens, manifesto, tagline e naming | `brand-qa`, `brand-rollout`, `brand-voice` |
| **`brand-visual-system`** | Identidade visual: direções, cor com contraste medido, tipografia, grid, imagem e brandbook | `brand-designer`, `brand-qa`, `brand-rollout`, `sites-ux` |

#### Finance (5)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`finance-bookkeeping`** | Escrituração gerencial: plano de contas, conciliação item a item, DRE e fechamento com `#id` | 5 agentes — finance (5) |
| **`finance-cash-flow`** | Plano de caixa de 13 semanas: entradas, saídas, gap, cenários, reserva, runway e burn | `finance-controller`, `finance-planner`, `finance-reporter`, `finance-strategist` |
| **`finance-receivables-payables`** | Contas a receber e a pagar: régua de cobrança, aging e lote de pagamento preparado (humano executa) | `finance-billing`, `finance-qa` |
| **`finance-reporting`** | Relatório mensal para sócios e dicionário de indicadores, todo número com `#id` do fechamento | 5 agentes — finance (5) |
| **`finance-tax-compliance`** | Obrigações fiscais: calendário, apuração preparatória com fonte e pacote para o contador | `finance-tax` |

#### Legal (5)

| Skill | Para que serve | Usada por |
|---|---|---|
| **`legal-clause-library`** | Biblioteca de modelos e cláusulas `M{N}.{c}` por relação, com variantes de piso e teto | `legal-architect`, `legal-drafter`, `legal-ops`, `legal-qa` |
| **`legal-compliance-lgpd`** | LGPD: mapa de dados, bases legais, política e termos, direitos do titular e incidentes | `legal-compliance`, `legal-qa` |
| **`legal-contract-drafting`** | Redação e revisão de contratos, aditivos e NDAs: 15 blocos, matriz de desvios e versionamento | `legal-drafter`, `legal-qa`, `legal-strategist` |
| **`legal-contract-lifecycle`** | Ciclo de vida do contrato: registro, vigência, assinatura travada, envio, aditivo, notificação e dossiê | `legal-architect`, `legal-compliance`, `legal-disputes`, `legal-ops` |
| **`legal-research`** | Pesquisa jurídica com fonte primária e data; separa achado, leitura e recomendação — não é parecer | `legal-analyst`, `legal-disputes`, `legal-drafter`, `legal-strategist` |

> Regra de prefixo: método usado por 2+ plataformas = `social-*`; de uma plataforma só = `<plataforma>-*`; transversal = sem prefixo, entra por citação no agente. Fusões 2026-09: `sites-copy` absorve content-strategy + copywriting + copy-editing; `sites-frontend-stack` absorve frontend-design + tailwind-design-system + shadcn-ui; `sites-web-accessibility` foi absorvida por `accessibility` (WCAG 2.2). Antigas: `instagram-publishing` era `social-meta-publishing`; a parte de anúncios da `tiktok-marketing` foi para `traffic-paid-ads-optimization`.

### De onde vêm as skills

> **Novas 2026-10 (Fase 3):** `copy-humanize` (checklist anti-"cara de IA" em pt-BR — tiques, léxico, painel de 5 sinais, ajuste por canal; citada por todo agente que escreve texto final), `ui-craft` (postura e piso de ofício de interface — tokens, anti-padrões, animação, microdetalhes, testes swap/squint; para UX, devs de frontend e designers), `core-web-vitals` (LCP/INP/CLS com evidência de campo × laboratório e correção por framework), `dev-debugging` (depuração pela causa raiz com teste de regressão red-green-revert), `doc-to-markdown` (PDF/DOCX/XLSX/PPTX/ODT/RTF/HTML → Markdown na própria máquina via `scripts/convert.sh`; nada sai da máquina). Créditos em [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
>
> **Novas (adaptadas do registry [skills.sh](https://www.skills.sh/), auditadas):** `nextjs-react-best-practices` (Vercel — performance React/Next para devs de dev/sites), `data-supabase-patterns` (Supabase — Postgres/RLS/indexing para data engineers), `testing-playwright-e2e` (E2E para os QAs), `traffic-paid-ads-optimization` e `traffic-analytics-tracking` (marketingskills — para strategist/copywriter/bi/qa da traffic), `verify-before-done` (superpowers — gate de verificação antes de declarar "pronto", uso geral de todos os agentes).
>
> **Novas 2026-09 (squad Brand):** autorais do CT, todas com templates Obsidian — `brand-research` (auditoria, mapa de territórios, públicos), `brand-platform` (plataforma + gate de 7 pontos + arquitetura de marca), `brand-verbal-identity` (dimensões de tom, dizemos/não dizemos, mensagens, manifesto, naming), `brand-visual-system` (cor com papel e contraste, tipo, grid, imagem, brandbook via Claude Design), `brand-tracking` (scorecard, baseline, leitura do depois, ficha com `#id`), `brand-rollout` (pré-condições, fases, checklist por canal, kit de handoff `brand.md`).
>
> **Novas 2026-09 (squads Finance e Legal):** autorais do CT, com templates Obsidian — `finance-cash-flow` (plano de caixa 13 semanas, forecast, runway), `finance-bookkeeping` (plano de contas, conciliação, fechamento com `#id`), `finance-receivables-payables` (régua de cobrança, aging, lote de pagamento preparado), `finance-tax-compliance` (calendário fiscal, apuração preparatória, pacote para o contador; `reference/brasil.md` sem alíquotas cravadas), `finance-reporting` (relatório mensal, dicionário de indicadores); `legal-research` (fonte primária, achado ≠ parecer; `reference/fontes-brasil.md`), `legal-contract-drafting` (anatomia em 15 blocos, matriz de desvios, revisão da contraparte), `legal-clause-library` (modelos `M{N}.{c}`, variantes com piso/teto), `legal-compliance-lgpd` (mapa de dados, bases legais, incidentes), `legal-contract-lifecycle` (registro, assinatura travada por hash, notificação, dossiê).
>
> **Nova 2026-09-25 (Sala de Controle):** `sala-de-controle` — autoral do CT, o lugar único de comando para as sessões do Claude Code (`scripts/refresh.py` junta `scan-sessions.py` + `session-tail.py` + `project-context.py` + `org-map.py`, todos read-only; templates de panorama/registro/histórico/organização; painel ao vivo em `scripts/painel/` — `collect.py` + `serve.py` + `index.html`, servidor local em `127.0.0.1:8787` aberto no navegador do Claude). Desde 2026-10 mora no CT (exclusiva do CT); a `maestri-os` foi removida do pack.
>
> **Novas 2026-09 (squad Sales):** autorais do CT — `sales-discovery-intake`, `sales-proposal-planning`, `sales-pricing-payback`, `sales-proposal-copy`, `sales-deck-production` (com `html-to-pdf.mjs` e `check-pdf.sh`); adotadas do registry após vetting — `sales-enablement` e `pricing` (marketingskills), `startup-financial-modeling` (wshobson), `negotiation` (wondelai — framework Voss), `presentation-design` (jwynia). A `slides` (nextlevelbuilder) entrou aqui e foi consolidada em `sales-deck-production` em 2026-10 (references `deck-*`). Descartadas no vetting: `proposal-writer` (template raso com número inventado), `html-slides`/`meeting-notes` (frontmatter quebrado), `html-to-pdf` (abaixo do corte — abordagem incorporada em `sales-deck-production`).
>
> **Nova 2026-09 (squad SEO):** pacote externo [claude-seo](https://github.com/AgriciDaniel/claude-seo) v2.3.1 (MIT, AgriciDaniel) incorporado 100% ao CT — as 25 skills do core + `seo-ahrefs` e `seo-bing` (mirrors de extensão), com o runtime Python (58 scripts: GSC, PageSpeed, CrUX, GA4, Playwright, geração de schema, drift) reidratado em `.claude/skills/seo/scripts/` e reescrito para rodar via `${CLAUDE_PROJECT_DIR}` em vez de `${CLAUDE_PLUGIN_ROOT}` (não é plugin, é skill do CT). `seo-flow`, `seo-dataforseo` e `seo-image-gen` entram como skill mas sem agente dedicado — `seo-flow` é framework de prompt, os outros dois dependem de MCP pago (DataForSEO, Gemini/nanobanana) ainda não autorizado. Os 15 agentes (personas egípcias) e a autoria do preset/bodies são do CT — pressure-tested 9/9.

> **Idioma das skills vendorizadas grandes (exceção C6):** `ui-ux-pro-max` e o pacote `claude-seo` (`seo`, `seo-*`) mantêm o corpo em inglês, com `description` em pt-BR — decisão do mantenedor, para facilitar a sincronização com o upstream. Todas as demais skills são em pt-BR.

**Orquestração (CT):** `team-os` (distribuída a todos os projetos — obrigatória para rodar `/team-os` em cada sessão) · `team-os-creator` e `sala-de-controle` (**exclusivas do CT** — nunca vão para os projetos; ver abaixo).
