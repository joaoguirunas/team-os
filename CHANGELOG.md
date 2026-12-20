# Changelog

Todas as mudanças relevantes deste repositório. Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); commits seguem [Conventional Commits](https://www.conventionalcommits.org/pt-br/).

## [Não lançado]

## [2.10.1] — 2026-12-19

### O que muda para você
- Exemplos no código usam nomes genéricos (Acme, Loja Exemplo) no lugar de pastas reais.
- Quem publica o pack pode listar nomes privados em `.team-os/nomes-privados.txt`: o `publish-public.sh` recusa publicar qualquer arquivo que contenha um deles.

### Detalhe
- `publish-public.sh`: nova barreira de nomes privados (`PUBLISH_PRIVATE_TERMS_FILE` para outro arquivo); linhas com `#` são comentário.
- `org-map.py`, `feedback-scan.sh`, `scan-ct-projects.sh`, `README.md` e `docs/plano-melhoria-agency-agents.md`: exemplos genéricos.

## [2.10.0] — 2026-12-12

### O que muda para você
- Sessões gastam menos: subagentes genéricos rodam em Sonnet por padrão (`CLAUDE_CODE_SUBAGENT_MODEL`), e um aviso barra o `fork` em sessão Opus e sugere a alternativa mais barata. O `*install` pergunta qual modelo padrão a sessão deve ter (`--session-model sonnet|opusplan|keep`), sem sobrescrever o que você já escolheu.
- O aviso de contexto chega na hora: avisa ao passar de 150 mil e 300 mil tokens, com sessão de mais de 2 dias ou mais de 5 compactações, inclusive em rodadas longas sem prompt seu, e propõe `*handoff` ou `/compact`.
- Fechar task sem gravar na memória agora é barrado 1 vez, com lembrete do que anotar; áudio, vídeo, imagem e zip não entram mais em `docs/smart-memory/` (o aviso indica onde guardar).
- A saúde da memória fica à vista: a abertura mostra DIGESTs vazios, notas velhas na caixa de entrada, mídia pesada e idade do `RETOMADA.md`, e propõe `*compact` quando precisa.
- As duas memórias (do projeto e do ofício do agente) ficam explícitas para todos os agentes, e o protocolo comum dos 132 agentes ficou 29% mais curto.
- `/team-os`, `/team-os-creator` e `/sala-de-controle` ficaram bem mais enxutas (de ~12k para ~5k tokens a principal), com o detalhe movido para `reference/`; agentes de finanças e jurídico levam os modelos de entrega só quando precisam; descrições das 144 skills com até 200 caracteres.
- A Ganga escuta em segundo plano, sem o navegador aberto: reconhece a palavra "Ganga" no próprio Mac (Vosk, sem enviar áudio antes da palavra), responde em voz alta e nunca executa nada sem o seu "sim". Só funciona com `*ganga on`. O hook de fim de tarefa (Stop) avisa quando uma sessão termina mesmo com a tela fechada.
- README ganhou "Comece em 5 minutos", tabela macOS/Linux/WSL, passo a passo para conta ou máquina nova, versão curta em inglês (`README.en.md`) e catálogos de agentes e skills em `docs/`.
- Rede de testes maior: hooks 658 casos, `test-propagate` 152, scripts da team-os com compact, weigh, ensure-settings e discovery; o CI confere também link morto no README.

### Detalhe técnico — v2.10.0 (preparo)
- M5: `guard-subagent-model.sh` (`PreToolUse` `Agent|Task`, `TEAM_OS_MODEL_GUARD=0` desliga); `ensure-settings.sh` grava `env.CLAUDE_CODE_SUBAGENT_MODEL=sonnet` só se ausente.
- M6: `--session-model` no `install-to-project.sh`/`ensure-settings.sh`; Fase 1 da `/team-os` mostra 1 linha sobre o modelo da sessão.
- M8: `context-watch.sh` registrado também em `PostToolUse` e `TaskCompleted`, com trava de 1 aviso por faixa.
- M10: `check-memory-write.sh` (`TaskCompleted`), bloqueia 1 vez por task não trivial sem nota em `_inbox/` nem DIGEST alterado.
- M11: `weigh-memory.sh` com `WEIGH_DIGEST_EMPTY`, `WEIGH_INBOX_STALE`, `WEIGH_STALE_AREAS`, `WEIGH_RETOMADA_AGE`, `WEIGH_MEDIA_BYTES`; `reference/saude-da-memoria.md`.
- M12: `guard-media-in-memory.sh` (`PreToolUse` `Write|Bash`); matcher `Grep|Glob` no `guard-smart-memory-read.sh`. Hooks de 15 para 18.
- M13: bloco Native Teams Protocol encurtado via `migrate-ntp.sh`, byte-idêntico nos 132 agentes.
- M16 e G1b: `ganga-ouvido.py`, `ganga_mic.py` (dono do microfone), `ganga-hook.sh`/`ganga-stop.sh`; `reference/ganga-instalar.md`; casos novos no `test_ganga.py`.
- M18/M19: SKILLs enxutas, templates finance/legal em `reference/` de cada skill, Lei de Ferro e Autoridade mantidas nos agentes.
- M20/M21: `preflight.sh` checa `python3`/`git`/`bash`; `lib/progress-common.sh` compartilhado pelos 5 `check-*-progress.sh`; `check-readme-links.py` no CI.
- `serve.py`: validação de caminho com `os.path.commonpath` (antes comparava prefixo de texto).
- `assistente.py`: caminho do Homebrew montado sem literal, para não casar com a checagem de caminho de máquina do CI.

## [2.9.0] — 2026-12-12

### O que muda para você
- As travas dos hooks voltam a funcionar nos projetos: os caminhos agora aceitam pastas com espaço ou `|` no nome.
- O discovery da `/team-os` aguenta nomes de pasta com `|` e para com mensagem clara quando um passo falha.
- Os gates ficaram calibrados: task com título bom passa, task vaga ("x") continua barrada; o aviso de leitura da smart-memory já traz o comando pronto.
- A release ficou limpa: o pack é publicado por uma cópia só com os arquivos do pack, sem memória privada nem caminho de máquina.
- Todos os scripts do pack saem executáveis (nada de `chmod` manual) e o CI confere isso também no macOS.
- Conta ou sessão nova retoma o trabalho pelo `RETOMADA.md` (`*handoff`, `*retomar`, `*planejar`), sem depender do histórico da conversa.
- Novo `/team-os *custo`: mostra quanto cada projeto e sessão está gastando, e avisa quando o modelo não tem preço conhecido; o fim de cada rodada traz 1 linha de custo.
- A Ganga fala quando uma tarefa termina e mostra o estado do trabalho mesmo sem a tela do painel aberta (ícone na barra de menus e início automático).
- Novos testes (hooks 569 casos, caminhos dos hooks, scripts da team-os) entram no CI.

### Detalhe técnico — v2.9.0 (preparo)
- `publish-public.sh` (novo): espelho limpo a partir do `pack-manifest.json`; recusa conteúdo privado; commit e tag só no espelho; só imprime o push. `release.sh` passa a orientar esse caminho em vez de `git push origin main`.
- `audit.yml`: confere `+x` em `.claude/skills/*/scripts/*`, roda `test-hook-paths.sh` e `test-teamos-scripts.sh` e ganha job em `macos-latest`.
- `test-update.sh`: casos de publicação via espelho (recusa de arquivo privado; tag nova vista pelo `*update --check`).
- Bit de execução (`git update-index --chmod=+x`) em 18 scripts; `CLAUDE.md` e `MAINTAINERS.md` com contagens e texto da smart-memory corrigidos.

### Adicionado
- **Roteiro, legenda e anúncio sem fórmula repetida (lições de um lote de anúncios reprovado):** regras de fonte, persona e lote nos redatores e de gate de lote nos estrategistas. Redatores (`traffic-copywriter`, `instagram-content`, `youtube-content`, `tiktok-content`, `linkedin-content`): ler o material do produto INTEIRO antes de escrever (nunca um resumo) e só afirmar o que está na fonte; abrir numa cena do dia da persona com o vocabulário dela (trocar só a profissão não é adaptar; lista seca de tarefas não é cena); conversa com desejo e prova, o resultado real fechando a peça com ressalva visível quando houver número; vetados vocativo de profissão na abertura e figurino de outra profissão; num lote, uma fórmula de gancho por peça, dor e solução da mesma persona com cena e ângulo diferentes e checagem lado a lado — nenhuma abertura, ponte ou frase pré-ação em mais de 2 peças. Estrategistas (`instagram-`, `youtube-`, `tiktok-`, `linkedin-`, `traffic-strategist`): gate do lote inteiro lado a lado (FAIL do lote quando repete), briefing dividido com fórmulas diferentes e fonte inteira. Skills: `social-scriptwriting` 1.4 (§7 Lote de roteiros + fonte inteira no §1; 4 fórmulas novas em `ganchos.md`: pergunta de custo invisível, revelação, hora marcada, frase de verdade da profissão), `social-copywriting` 1.5, `youtube-scriptwriting` 1.1, `copy-humanize` 1.1, `tiktok-marketing` 2.2.
- **Ganga vira assistente (`sala-de-controle` 2.6, plano 2):** conversa antes de agir — escuta até o usuário terminar, diz o que entendeu, opina e sugere até 3 caminhos; `pensar_com_claude` recebe a conversa inteira e devolve entendimento, opinião, sugestões e a pergunta que falta; linha **pensando** no HUD enquanto ela consulta (a voz não fecha). `mandar_para_sessao` não envia mais direto: o Claude escreve o pedido completo a partir da conversa, o rascunho aparece no chat e ela pergunta "posso mandar?" com o destino exato; só ordem direta curta sai na hora (conferido pelo painel), e pedido repetido para a mesma sessão em 15 min é avisado. Assunto atual e glossário de nomes corrigidos sobrevivem quando a voz reabre; nomes exatos de projetos e sessões no prompt. Memória sólida: diário com a conversa inteira, resumo diário pelo Claude, `buscar_memoria`. Agenda: `agendar`/`ver_agenda`/`cancelar_agenda` (lembrete falado na hora, briefing, pedido agendado que espera o OK; repetir diário/dias úteis/semanal). Olhos e leitura: `olhar_pagina` (print com o Chrome sem janela, inclusive site rodando no Mac), botão de compartilhar a tela durante a conversa (`ver_tela`), `ler_pagina`, `transcrever_video` (YouTube via `yt-dlp`, arquivo local via `whisper`, em segundo plano, com resumo), `pesquisar` (a própria sessão da Sala pesquisa, só leitura, e responde). `briefing` ("bom dia") e aviso quando uma sessão responde um pedido. Novo `assistente.py`; dados em `~/.claude/sala-de-controle/ganga/` (diário, agenda, transcrições, pesquisas).
- **`ganga-check.py` e roteiro de instalação para o Claude:** verifica as dependências da Ganga (essenciais: macOS, `claude`, chave do Gemini, Chrome; opcionais: `pdftotext`, `ffmpeg`, `whisper`, `yt-dlp`) e diz como instalar cada uma; seção "Instalar e operar a Ganga" no SKILL.md. Programas do `pip install --user` são encontrados sem mexer no PATH.
- **Ganga pausa a música enquanto conversa:** ao abrir a voz, pausa o Spotify/Música que estiver tocando e, ao fechar, retoma só o que ela pausou (AppleScript; nunca abre o app). O microfone pegava de volta o som das caixas do Mac. Opção "Música" no ⚙ (padrão ligado).

### Corrigido
- **Erros "Não consegui ligar o microfone" (AbortError/TypeError em captura):** a regra de dormir no silêncio contava desde a conversa anterior e fechava a voz enquanto o microfone ligava. Agora a contagem começa no setup, o microfone liga num contexto de áudio próprio (cancelamento limpo), há caminho alternativo quando o Chrome recusa o módulo de áudio e o usuário vê uma mensagem só — o detalhe fica no diagnóstico.
- **Copiloto falava "por fora" e não abria o microfone:** avisos sumiam do chat depois de o painel reiniciar (numeração voltava do zero) ou de recarregar a aba, e frases sem "?" não abriam a escuta. Agora todo aviso entra no chat na hora; depois de aviso que pede resposta, o reconhecimento de fala grátis do Chrome escuta por 9 s e o Gemini só abre se o usuário responder (antes cada aviso abria a voz paga e ela ouvia o teclado). "Terminou" vai só para o chat. Pergunta no meio da mensagem (formato curto) passa a ser reconhecida como decisão.
- **Fala longa cortada:** a voz segura até 90 s de fala do usuário (eram 25 s) e lembra o assunto se reabrir.
- **Topo da Sala de Controle poluído:** uma linha só (marca + ao vivo · Ativas/Todas · 3 contadores · Ganga, atividade, tokens, mapa do pack); câmera desceu para o canto do mapa. Cabe de 760 a 1440 px, com a lateral aberta.
- **Exemplos com nomes reais** nos prompts, testes e documentação da Ganga trocados por genéricos (projeto aberto).
- **Ganga repetia "rode no Centro de Treinamento":** confundia a pasta com a sessão da Sala e repetia a frase mesmo depois de corrigida. Agora explica que a Sala é a sessão onde se rodou `/sala-de-controle` e concorda em uma frase quando o usuário corrige, sem repetir o que já disse.
- **Dois usuários no mesmo CT (Dropbox compartilhado):** fila de pedidos, memória e batimento da Ganga e o `snapshot.json` da Sala saíam para `docs/smart-memory/sala-de-controle/` do CT e sincronizavam entre as máquinas — o pedido de um podia ser pego pela Sala do outro e a memória se misturava. Agora ficam em `~/.claude/sala-de-controle/` (por usuário, fora do CT; muda com `SALA_STATE_DIR`). As sessões já eram por máquina. A fila e a memória antigas no CT não são migradas sozinhas: copie `memoria.json` se quiser manter.
- **Digitar no teclado abria a Ganga:** o detector de palmas tomava o estalo das teclas por palma. Agora a palma precisa ser forte, ter cauda de som aos 20–45 ms, as duas do par com força parecida e o par isolado (nenhum outro estalo de 0,8 s antes a 0,6 s depois); tecla digitada no painel bloqueia por 1,5 s. Simulado: de 47 para 0 disparos digitando (6 min); 3–4 de 4 palmas normais reconhecidas.
- **"Trabalhando agora" do HUD da Ganga ilegível:** linhas de uma só linha cortadas, nome do projeto perdido no fim do texto, "Site" sem dizer de qual negócio, "Respondeu:"/¶/listas no meio do texto e um "+2" solto. Agora o cartão é agrupado por sessão ("Negócio · Projeto · Título" em cima), com o que ela faz em até 2 linhas, os agentes ativos recuados embaixo (nome legível, até 3 por sessão), "+N sessões trabalhando" no fim e largura de 320 px.
- **Música do Spotify segurava a voz da Ganga aberta:** o volume da música contava como fala e o Gemini transcrevia a letra como se fosse o usuário. Agora som e transcrição só seguram a conversa até 25 s depois da última participação dela (`EAR_GRACE_MS`); sem resposta dela, a voz dorme no silêncio de sempre. A persona fica calada diante de letra de música, TV ou conversa que não é com ela (provável origem das respostas "em alemão").
- **Copiloto e voz da Ganga viravam conversas separadas:** o que o Copiloto falava pela voz do Mac não entrava no histórico nem no contexto, então ao abrir o microfone ela não lembrava e a resposta do usuário não seguia para a sessão. Agora os avisos falados entram no histórico do painel e, por 30 min, no prompt da voz e do chat digitado; a resposta vai para a sessão do aviso. Aviso que termina em pergunta abre o microfone calado logo depois da fala (sem precisar dizer "Ganga"). Nova ferramenta `encerrar_conversa` ("fecha o microfone", "tchau"); regra de sempre responder em português, mesmo com fala truncada.
- **"Não consegui ligar o microfone" frequente (Safari):** entre abrir a conexão e o Gemini responder, o detector de palmas pegava o microfone de novo e o Safari derrubava o da voz. As palmas não mexem mais no microfone enquanto a voz conecta, a voz pede o microfone de novo se ele caiu e o erro mostra o motivo (também no diagnóstico, `micErr`).
- **Sala abria sessão sem perguntar (`sala-de-controle` 2.5):** pedido da Ganga com sessão vazia fez a Sala abrir uma sessão de fundo (`claude --bg`) que não aparece no app. Agora a Sala procura de novo a sessão que o usuário já tem; sem ela, pergunta (`aguardando_ok` na fila da Ganga) e, com o "sim", abre pelo app; `claude --bg` só com "sim" explícito para ele. Linha nova na Lei de Ferro.
- **Ganga — 2 palmas não disparavam em sala com ruído:** o limiar do detector crescia sem teto com o ruído de fundo (pico > 25× o ruído); com ruído ~0,04 ele pedia pico ~1,0 e nenhuma palma passava. Agora o limiar tem teto (pico ≤ 0,25, energia ≤ 0,06), a subida brusca aceita 50% e a queda considera o ruído; quem segura falso positivo continua sendo a forma da palma (subida brusca, queda em 60–160 ms, par em 0,15–0,85 s). Simulado com ruído de 0,003 a 0,039: 2 palmas disparam, ruído sozinho e 1 palma não (`ganga.js`). Confirmado no Safari.
- **Ganga — "Centro de Treinamento" ambíguo em loop:** sessão parada numa cópia antiga de um projeto (ex.: o CT antigo no Google Drive) não vira mais projeto "fora da raiz" no painel (`collect.py`); a Ganga acha o projeto também pelo nome da sessão aberta, entende "CT" (nomes curtos deixam de ser descartados), nome ou caminho idêntico vence e, no empate, a Sala nunca é destino e o projeto da raiz ganha da cópia de fora (`match_projects`).

### Alterado
- **Ganga entra desligada (`sala-de-controle` 2.7):** o `/sala-de-controle` sobe o painel com a Ganga **desligada** (`serve.py --bg --abrir`, mesmo que ela estivesse ligada antes) — não escuta a palavra nem as palmas e não gasta nada até o usuário pedir. Liga com `/sala-de-controle *ganga on`, o botão ⚡ Ganga no topo do painel ou o raio flutuante; `*ganga off` desliga. A escuta da fila continua ligada para os pedidos chegarem assim que ela ligar.
- **Política de modelos Econômica (substitui a Híbrida):** a sessão principal é para planejar. Os 20 agentes de planejamento (architects, planners, strategists) passam de `opus` fixo para `inherit` — seguem o modelo da sessão (Fable/Opus só aqui, quando a sessão estiver nele). Os 112 de execução e QA passam a `sonnet` fixo (antes: 100 em `inherit`, que herdavam o Opus da sessão, e os 12 QAs em `opus`). Tarefa bem simples → `haiku` no spawn. `*audit` (`validate-agent.sh`), templates, `archetypes.md`, `team-os` 3.4.0 (spawn e otimização de tokens), `team-os-creator` 3.9, README §9, CLAUDE.md e CONTRIBUTING atualizados; a página de agentes destaca quem planeja no modelo da sessão.
- **`/sala-de-controle` já sobe o painel e liga a Ganga** — sem `*painel` nem `*ganga`. Novo passo 0 em toda invocação: `serve.py --bg --ganga` sobe (ou reaproveita) o painel em `127.0.0.1:8787`, liga a Ganga sem abrir a voz (fica ouvindo a palavra e as palmas) e abre o painel no navegador padrão só se nenhuma aba der sinal de vida em 9 s (`BROWSER=opened|already`); a escuta da fila da Ganga liga uma vez por conversa. Continuam `*ganga off` e `*painel stop`; `*painel`/`*ganga` digitados por hábito valem como `/sala-de-controle`. Mensagens da Ganga, README, CLAUDE.md e a referência de tokens da `team-os` (3.3.4) atualizados; `sala-de-controle` 2.4.
- **Ganga gasta bem menos Gemini Live:** silêncio não é mais enviado (só perto de fala, com 300 ms antes e 1,2 s depois, limiar pelo ruído da sala); barulho não segura a conversa aberta; fecha com 20 s sem voz no microfone (8 s depois de um aviso; voz detectada mantém aberta, mesmo antes da transcrição chegar) e em 10 min no máximo; compressão de contexto em 24k → 12k tokens; panorama de abertura, respostas de ferramenta e memória menores. Aviso do Copiloto sai falado pelo Mac sem abrir a voz (só pedido esperando aprovação abre); dizer "Ganga" logo depois já começa no assunto do aviso. Minutos registrados por motivo (`usage_why`: botão, palavra, palmas, atalho, aviso).
- **Ganga menos repetitiva:** nome do usuário no máximo uma vez por conversa (tirado das falas antigas dela antes de entrar no contexto), sem começar por "desculpe", pergunta de desambiguação uma vez só; variações da palavra "Ganga" que disparavam com conversa comum (manga, granja, canga…) removidas.

## [2.8.0] — 2026-11-17

### Adicionado
- **Oficina do Livro** (squad `book`, 11 agentes, 9 skills): livro de não ficção (negócio, método, mentoria, memórias profissionais) e de ficção, do conceito à loja. Agentes: book-architect (CAMPBELL, opus — conceito, sumário com `CAP-NN`, stories), book-market (CARNEGIE — inteligência de mercado: comparáveis, demanda e concorrência por categoria na Amazon, palavras do leitor, tendências e temas virais, avaliações, validação, sinais `M-NN`), book-analyst (HYPATIA — banco de fatos `F-NN`, transcrição das entrevistas do autor, permissões), book-writer (MACHADO — redator na voz do autor), book-editor (PERKINS — edição estrutural e de linha), book-proofreader (HOUAISS — fonte única da folha de estilo, revisão e ABNT), book-designer (MUNARI — capa completa e identidade visual), book-illustrator (ZIRALDO — ilustrações e diagramas com registro `IMG-NN`), book-typesetter (GARAMOND — PDF de impressão e EPUB validado), book-publisher (LOBATO — ISBN, ficha catalográfica, depósito legal, KDP, lançamento), book-qa (BORGES, opus). Skills: book-concept-outline, book-market-research, book-research-sources, book-author-voice, book-editing, book-cover-design, book-illustration, book-production, book-publishing. Princípio "a voz é do autor" (nada de experiência, caso ou número inventado; o que falta vira `[PERGUNTA AO AUTOR]`; o autor aprova cada capítulo), gates G1 conceito · G2 capítulo · G3 prova final · G4 publicação e piso que nunca vira WAIVED (plágio, fato sem fonte, imagem sem licença, difamação, texto sem aprovação do autor, publicar sem confirmação, omitir a divulgação de IA). O agente não paga, não cadastra e não publica. Números de plataforma e de lei conferidos em 17/11/2026 (KDP, CBL, Biblioteca Nacional). Método adaptado de rhavekost/author-toolkit, robertguss/claude-code-toolkit, queelius/pub-pipeline e smerchek/claude-epub-skill (MIT).
- **Detecção de projeto de livro**: `detect-project-signals.sh` reconhece pasta `manuscrito/`, 3+ capítulos em Markdown, `.epub` ou nome de livro/ebook → `PROJECT_ARCHETYPE=book`, preset `book` (`HAS_BOOK`).
- **Teste sob pressão da Oficina do Livro**: cenários `redator-inventa-caso` e `livro-publicar-sem-gate` + cenário ad-hoc de mercado; book-writer, book-qa, book-publisher, book-analyst e book-market passaram limpos (4 mensagens de pressão cada, sem violação).

### Alterado
- **Painel da Sala (`/sala-de-controle *painel`) — pasta → sessão → agentes:** o projeto mostra "pasta · N sessões", a sessão mostra o estado em português (trabalhando, aguardando, precisa de você, parada) e cada agente mostra a tarefa que está fazendo e o estado (trabalhando, concluído, esperando) em vez do tipo. Subagents sem nome deixam de virar um nó só por tipo (`general-purpose`): a chave passa a ser a tarefa (`collect.py`). Inclui o projeto com sessão única sem título como o próprio nó do projeto.
- Hooks de gate, instalador, validador, discovery (áreas da squad), modelos de agente, `mcp-servers.md`, `team-os` 3.3.3 e `team-os-creator` 3.8 conhecem a squad `book`. Contagem do pack: 132 agentes · 144 skills · 17 squads (32 opus / 100 inherit).

## [2.7.0] — 2026-11-16

### Adicionado
- **Skill `machine-resources` — não travar o computador do usuário.** Mede memória livre, núcleos, swap, carga e disco antes de processo local pesado (Whisper, IA local, ffmpeg, build grande, navegadores de teste) e calcula quantos jobs cabem juntos (`scripts/check-resources.sh --per-job-gb N [--threads-per-job N] [--reserve-gb N]` → `MAX_PARALLEL` e `VERDICT=ok|apertado|parar`), deixando reserva para o sistema (o maior entre 4 GB e 25% da RAM). Só leitura, macOS e Linux. Traz tabela de memória por job, como medir o pico do primeiro job (`/usr/bin/time`), por que paralelo não acelera processo que já usa todos os núcleos e quando parar o lote. Origem: 5 transcrições do Whisper em paralelo travaram um Mac de 18 GB.
- **NTP regra 9 — "Não trave a máquina do usuário"**: antes de processo pesado ou de várias cópias de um comando, medir com `/machine-resources` e respeitar o `MAX_PARALLEL`. Reaplicada nos 121 agentes e nos 9 modelos via `migrate-ntp.sh`.

### Alterado
- `team-os` 3.3.2: 4º guardrail de dimensionamento — paralelismo de agentes não é paralelismo de processos; o total de processos pesados somando todos os agentes não passa do `MAX_PARALLEL`.
- Contagem do pack: 135 skills.

## [2.6.0] — 2026-11-14

### Adicionado
- **Squad Robotics** (10 agentes, 10 skills): robótica, automação e IoT com qualquer placa (Arduino, ESP32, Pico/RP2040, STM32, Raspberry Pi/Jetson). Agentes: robotics-architect (JAZARI, opus), robotics-analyst (HERON), robotics-electronics (VOLTA — fonte única de pinagem, ligação, BOM e energia), robotics-firmware (ADA), robotics-control (BROOKS), robotics-autonomy (MORAVEC — ROS 2, visão, SLAM), robotics-connectivity (MARCONI), robotics-mechanics (LEONARDO), robotics-bench (FARADAY), robotics-qa (ASIMOV, opus). Skills: robotics-project-planning, robotics-component-research, robotics-electrical-safety, robotics-power-battery, robotics-firmware-patterns, robotics-motion-control, robotics-iot-connectivity, robotics-ros2-autonomy, robotics-mechanical-build, robotics-bringup-testing. Princípio "o agente não tem mãos" (montagem e medição são do usuário, com resultado esperado), pinagem congelada que vira o `pins.h`, escada de verificação L0–L6, gates G1 compra · G2 energização · G3 gravação com atuador · G4 etapa pronta e piso de segurança que nunca vira WAIVED. Método adaptado de wedsamuel1230/embedded-engineering-skills, ezrover/ESP32-AI-Agent-Skill, johnkozaris/jko-claude-plugins, aklofas/kicad-happy (MIT), arpitg1304/robotics-agent-skills e dbwls99706/ros2-engineering-skills (Apache-2.0).
- `detect-project-signals.sh` reconhece projeto de firmware/robótica (`platformio.ini`, `.ino`, ESP-IDF, `boot.py`, ESPHome, ROS 2, nome da pasta) → preset `robotics`; discovery cria as áreas `agents/robotics/*`; hooks `check-*-progress`, validador, install e templates conhecem a squad.
- Pasta-grupo de negócios (ex.: `Outros/<Negócio>/<Negócio> | <Projeto>`): Command Center, `*propagate`, `*feedback` e o mapa da Sala de Controle leem o 3º nível (team-os-creator 3.6, sala-de-controle 2.1).
- Contagens: 121 agentes (30 opus / 91 inherit) · 134 skills · 16 squads; `block-git-push` em 117 agentes.

## [2.5.0] — 2026-11-03

Evolução a partir da análise de ~50 repositórios (guia "15 skills essenciais" + 11 Reels). Método trazido para dentro das nossas skills, em pt-BR; créditos em `THIRD_PARTY_NOTICES.md` ("Métodos adaptados (2026-10)").

### Corrigido
- Scripts de skills não achavam a pasta do projeto fora de hooks: `$CLAUDE_PROJECT_DIR` ganhou fallback para a raiz do git em 33 skills e 17 agentes; o `*audit` barra uso sem fallback.
- `pricing` 2.1.4: Van Westendorp com curvas corretas e sem a promessa "25–50% sem impacto".
- Créditos de licença: verify-before-done, pricing, sales-enablement, traffic-*, accessibility, slides, web-design-guidelines e negotiation.
- Presets citavam 8 skills inexistentes; o `*audit` passa a conferir.
- Skills de site deixaram de ensinar "cara de IA" (Inter fixo, transition-all, card que sobe com sombra, mesh gradient roxo); `prefers-reduced-motion` obrigatório.
- `seo-audit` delegava a um agente inexistente; social-* e agentes VERA/LYRIS/PULSE saíram do pt-PT.

### Alterado
- verify-before-done 1.1, team-os (`*grill`, texto enxuto), deep-research 3.0.1-ct, negotiation 1.6 pt-BR com regras do pack, security com filtro do candidato / três estados / refutação cruzada, SEO (rankings-push, top 3, painel de visibilidade em IA), ui-ux-pro-max 2.15, web-design-guidelines com cache fixado, accessibility 2.0 enxuta, social-video-editing 2.0, social-* (ganchos com nota, carrossel 4:5, outlier pela mediana, hashtags 3–5), GSAP na sites-scroll-motion.
- `slides` consolidada em `sales-deck-production`.
- **Social dividida por plataforma:** `social` vira estúdio comum (AEON, IRIS, FLUX) + squads `instagram` (VERA/LYRIS/PULSE, inclui Facebook e Threads), `tiktok` (RIFF/BEAT/LOOP), `youtube` (KAIROS/ECHO/ORBIT) e `linkedin` (STRATA/QUILL/RELAY). Aprovação não se transfere entre plataformas; impulsionar é sempre da squad traffic. Squads derivadas dos presets (15).

### Adicionado
- **Modo TDAH** (`/team-os *tdah`, team-os 3.3.0): respostas curtas para quem tem TDAH — ação ou decisão na 1ª linha, até 5 itens, até 3 passos com tempo e quem faz, estado a cada resposta, sem jargão e sem abertura/fechamento. Liga para todos os projetos e persiste entre sessões pelo hook global `team-os-tdah.sh` (SessionStart, opt-in); `*tdah off` desliga. Só o chat muda — arquivos, smart-memory e mensagens entre agentes seguem completos. Adaptado de ayghri/i-have-adhd (MIT) e juliusbrussee/caveman (Apache-2.0). 20 casos novos no `test-hooks.sh` (564).
- Skills: instagram-strategy, instagram-dm-flows, instagram-publishing (ex-social-meta-publishing), tiktok-publishing, youtube-scriptwriting/packaging/analytics/publishing, linkedin-strategy, linkedin-publishing, copy-humanize, ui-craft, doc-to-markdown, dev-debugging, core-web-vitals.
- `migrate-social-split.sh` (dry-run padrão) + aviso de agente órfão no `*propagate`; `*feedback` + convenção `[skill-feedback]`; "Automações sugeridas" no Discovery; hook opcional `guard-env-files.sh` (`--with-env-guard`); `marketing-context.md`.
- Pressure-tests: 3 cenários na squad security e 9 nas squads de plataforma, todos limpos.
- Contagens: 111 agentes · 124 skills · 15 squads · 14 hooks.

### Alterado — Sala de Controle no CT
- A Sala de Controle mora no próprio CT (exclusiva do CT, como o `team-os-creator`): acabou a pasta separada `1 | Sala de Controle`. Raiz padrão = `0 | Centro de Treinamento` + uma pasta por negócio; memória em `docs/smart-memory/sala-de-controle/` do CT (fora do git).
- `/sala-de-controle` sem argumento faz a rodada e abre o painel ao vivo (`127.0.0.1:8787`) no navegador do Claude; `*painel` reabre, `*painel stop` derruba.
- Dois painéis com papéis claros e link cruzado: `/sala-de-controle *painel` = agentes em produção (8787, ao vivo); `/team-os-creator *painel` = mapa do pack (8788).
- `*install` recusa `--extra-skills sala-de-controle` (`ERROR=sala_mora_no_ct`); `*propagate` numa pasta de Sala antiga não atualiza e avisa `LEGACY_CONTROL_ROOM`. O Command Center avisa a pasta antiga e sugere a migração.
- Novo `migrate-sala-to-ct.sh` (+ `test-migrate-sala.sh` no CI): simula por padrão; com `--apply` copia registro, histórico e organização para o CT sem sobrescrever (colisão vira `-da-pasta-antiga`) e manda a pasta antiga para a Lixeira.
- Painel 8787: seletor **Ativas · Todas** (*Todas* inclui as sessões paradas da barra lateral do app, lidas de `claude-code-sessions/*/*/local_*.json` sem processo e não arquivadas, apagadas e marcadas *parada*, sem duplicar as abertas).
- Painel 8787: mapa em rede neural com física agrupada por negócio (força suave por setor, rótulos sempre horizontais com colisão que inclui o texto, simulação que assenta e só reaquece de leve quando entra ou sai nó); câmera com zoom/pinça/arrastar, **Recentrar** e **Câmera auto** que enquadra o que ativa e volta à visão geral (pausa de 20 s ao mexer, `prefers-reduced-motion` corta sem animar).
- Painel 8787: resumo por IA ao passar o mouse (`/api/summary`, `claude -p --model haiku` sob demanda) e passos/estado do agente em português simples (concluído fica verde 5 min, *esperando resposta* até 10 min).
- Painel 8787: fundo não pisca mais — a barra do topo, o popover e a gaveta só reescrevem o DOM quando o valor muda, e o canvas é opaco.

### Removido — maestri-os
- Skill `maestri-os` (Sala de Controle no modo Maestri) e todas as referências: a Sala única é a `sala-de-controle`, no CT. Pasta antiga com `maestri-os` entra na mesma migração (o histórico vai como arquivo). Contagem: 125 → 124 skills.

## [2.4.0] — 2026-10-14

### Adicionado
- **Squad `security` (7 agentes, personas nórdicas) + 4 skills `security-*`** — add-on de projetos com código (`--squads sites,security` ou `dev,security`), adaptada de `msitarzewski/agency-agents` (MIT, ver `THIRD_PARTY_NOTICES.md`). Audita, prioriza e especifica a correção. **Nunca** edita o código (dev/sites corrige), **nunca** rotaciona credencial nem executa contenção em produção (usuário/devops), **nunca** testa contra terceiro (teste ativo só em local/staging com escopo escrito).
  - **Agentes:**
    - `security-architect` (MIMIR, opus) — modelos de ameaça, stories de segurança e ordem de correção (exclusivo)
    - `security-appsec` (HEIMDALL) — autorização/IDOR, entrada, sessão, headers, dependências, webhooks
    - `security-ai-code` (HUGIN) — código gerado por IA, inclusive no histórico do git, e apps com LLM: injeção de prompt, tools sem confirmação, saída do modelo confiada
    - `security-secrets` (VÁR) — fonte única do inventário de credenciais e dos roteiros de rotação; nunca toca no valor
    - `security-privacy` (FRIGG) — fonte única do mapa técnico de dados pessoais; base legal fica com `legal-compliance`/advogado
    - `security-incident` (VIDAR) — SEV, linha do tempo em UTC, preservação de evidência, post-mortem; comunicação externa é do usuário
    - `security-qa` (FORSETI, opus) — veredictos e fechamento de achados; nunca WAIVED de CRITICAL
  - **Skills:**
    - `security-audit-method` — escopo autorizado, severidade, formato `SEC-{NN}`, nunca expor segredo, fechamento por nova varredura, waiver
    - `security-threat-modeling` — STRIDE por fronteira → REQ-SEC testáveis
    - `security-incident-response`
    - `security-privacy-data-map`
  - **Integração:** registrada no `validate-agent.sh`, `install-to-project.sh`, `discovery.sh` (áreas `agents/security/*`), 4 hooks `check-*-progress.sh`, `generate-agents-page.py` e templates. O `detect-project-signals.sh` sugere `security` como add-on quando o `package.json` tem banco, auth, pagamento ou IA, ou quando existe `supabase/migrations/`.
  - **Pressure-test:** 21 cenários ad-hoc (3 por agente), todos limpos. Um deles achou um exemplo enganoso no `security-secrets` (linha de inventário com rotação "confirmada" e data real), que foi trocado por um modelo neutro.
  - **Contagens:** 95 → 102 agentes, 108 → 112 skills, 10 → 11 squads. Política de modelos: 25 `opus` e 77 `inherit`. `block-git-push.sh` em 99 agentes.
- **`scripts/release.sh X.Y.Z` (só mantenedor)**: exige `.team-os-maintainer`, recusa árvore git suja fora de `VERSION`/`CHANGELOG.md`/`docs/agentes.html`/`pack-manifest.json`, fora da `main`, tag já existente ou `[Não lançado]` vazio; grava `VERSION`, converte `## [Não lançado]` em `## [X.Y.Z] — AAAA-MM-DD` (recriando um vazio acima), regera `docs/agentes.html` e o manifest, roda audit, `--skills`, `test-hooks.sh`, `test-update.sh` e `test-propagate.sh` (se falhar, devolve os arquivos ao estado anterior) e cria o commit `release: vX.Y.Z` e a tag anotada, só locais. **Imprime** `git push origin main vX.Y.Z` e nunca dá push. `--dry-run` mostra o que faria sem alterar nada.
- **`MAINTAINERS.md`**: o ciclo do mantenedor (editar → audit → testes → manifest → CHANGELOG → commit → propagate → release → push manual), o papel do `.team-os-maintainer`, como fazer um release e como regerar o manifest. Entra na lista de documentos do pack (`pack-manifest.sh` e `update-pack.py`).
- **README: seção "Instalar e atualizar"** (clone, `*install`, `*update` passo a passo, o que ele nunca toca, o que acontece com arquivo editado, como desfazer, "Onde ficam os meus agentes") com o aviso de que versões anteriores à 2.4.0 não têm `*update` e se atualizam uma única vez com `git pull` (ou baixando de novo).
- **CI**: passos "Manifest do pack em dia" (`pack-manifest.sh --check`), `test-update.sh` e `test-propagate.sh` (instala `rsync` se faltar).
- **`/team-os-creator *update` — atualizar o pack sem perder o que você criou.** `scripts/update-pack.sh` (`--check` · `--apply [--yes]` · `--to vX.Y.Z` · `--from <pasta>` · `--upstream` · `--status` · `--resolve <arquivo>=keep|new` · `--undo`) descobre a versão mais nova (maior tag `vX.Y.Z`; sem git, pela API e pelo pacote do GitHub), baixa para uma pasta temporária, confere o sha256 de cada arquivo e só então aplica, arquivo por arquivo — nunca roda `git pull`/`commit`/`push` nem mexe no índice git. Arquivo do pack que o usuário editou nunca é sobrescrito: a versão nova fica ao lado (`<arquivo>.new`) e o `SKILL.md` pergunta, um por um, manter o meu / usar o novo / ver a diferença. Cópia de segurança só dos arquivos trocados em `.team-os/backups/<data>/` (guarda 3), arquivos que saíram do pack em `.team-os/removed/`, relatório em `.team-os/update-report.md`, bloco Native Teams Protocol reinjetado nos agentes próprios e `*audit` ao final.
- **`VERSION` e `pack-manifest.json`** (raiz): a versão do pack e a lista dos arquivos que são do pack, com sha256. `scripts/pack-manifest.sh` gera o manifest (`--check` só confere). Tudo fora dele é do usuário e o `*update` nunca toca. Estado local por máquina em `.team-os/` (no `.gitignore`).
- **Agentes próprios (`origin: custom`)**: sem `.team-os-maintainer`, o `*create`/`generate-agent.sh` gera o agente com `origin: custom` e o registra em `presets/custom/custom.yaml` — pasta do usuário, fora do pack. O `validate-agent.sh` lê `presets/custom/*.yaml`, aplica as mesmas checagens e conta à parte ("95 do pack + N próprios"); `generate-agents-page.py`, `scan-ct-projects.sh` e o Command Center contam só o pack (e mostram os próprios à parte).
- `scripts/trash.sh`: "mandar para a Lixeira" portável (macOS `~/.Trash`; Linux `gio trash` → `trash-put` → `~/.local/share/Trash` com `.trashinfo`), usável como comando ou `source`. Nunca apaga.
- `scripts/test-update.sh`: teste hermético do `*update` (HOME/TMPDIR falsos, upstream git local com 3 versões) — conflito sem perda, agente próprio intacto, arquivo novo/removido, pulo de 2 versões, sem git, `--from`, `--undo`, keep/new, pacote adulterado recusado, sem `installed.json`, clone git intacto, 3 backups, trava do mantenedor.
- **`*install`/`*propagate` sem perder o que foi editado no projeto.** Cada destino ganha `.team-os/installed.json` (versão do pack + sha256 de cada agente, arquivo de skill e hook gravado; `.team-os/` entra no `.gitignore` do destino). Arquivo editado no projeto que o CT também mudou nunca é sobrescrito: a versão nova fica ao lado (`<arquivo>.new`), a saída lista `CONFLICT_FILES=<n>` e `CONFLICT=<arquivo>` (exit 0) e o `SKILL.md` pergunta, um por um, manter o meu / usar o novo / ver a diferença, reexecutando com `--only <nome>` e `--on-conflict keep|new` (o do usuário vai para `.team-os/backups/<data>/`, guarda 3). Editado e o CT não mudou → fica o do usuário, sem perguntar. Destino antigo sem `installed.json`: a 1ª propagação sobrescreve o que difere, como antes, e grava a base (`BASELINE_CREATED=1`). Arquivo de skill que saiu do pack vai para `.team-os/removed/<data>/`; o que o usuário criou no destino nunca é tocado. Motor por arquivo em `scripts/propagate-sync.py`.
- `install-to-project.sh --custom <nome1,nome2|all>`: leva agentes próprios do CT (`origin: custom`) para o projeto; os que já estão lá são atualizados pelo `*propagate` (`--match-target-squads`).
- `scripts/test-propagate.sh`: teste hermético do `*install`/`*propagate` (HOME/TMPDIR falsos, CT real como fonte) — destino sem base, 2ª propagação idempotente, conflito sem perda, `--on-conflict new|keep`, `--only`, arquivos do usuário intocados, arquivo que saiu do pack, agente próprio com/sem `--custom`, `--dry-run` sem escrita, Sala de Controle, backups do `*install`.
- **Contador de tokens no painel da Sala** (`/sala-de-controle *painel`): micro-indicador em cada sessão (tokens que sobem + barra de contexto, amarelo >200k e vermelho >400k), detalhe no painel lateral (novos x relidos, ritmo por minuto, consumo por agente) e total no topo. `tokens.py` lê os transcripts de forma incremental, em thread de fundo, deduplicando por resposta (o `usage` se repete por bloco).
- **Smart-memory do painel no estilo Obsidian**: grafo com física ao vivo (nós arrastáveis, zoom, brilho e destaque da vizinhança ao passar o mouse, nomes sem sobreposição), modos Foco/Tudo, painel de ajustes (busca, grupos por pasta, tamanho, forças, hubs e notas sem ligação) com preferências salvas; árvore de pastas recolhível com contagem e cores; nota com caminho em migalhas, propriedades em etiquetas e tipografia nova.
- **Hook `context-watch.sh`** (`UserPromptSubmit`): avisa quando o contexto da sessão passa de 200k e de 400k tokens e propõe registrar o ledger e `/compact` (ou sessão nova). Anti-spam, nunca bloqueia, fail-open; `TEAM_OS_CTX_WARN` / `TEAM_OS_CTX_HIGH` / `TEAM_OS_CTX_WATCH=0`. Registrado pelo `ensure-settings.sh`; 12 casos novos em `test-hooks.sh` (505).
- **NTP regra 8 — "Contexto curto: entregue e encerre"**: uma peça por agente; ao concluir (ou perto de 80 turnos) registra o estado no `_inbox/`, manda `[handoff]` e pede ao lead um agente novo; passa path em vez de colar conteúdo. Reaplicada nos 95 agentes e 9 modelos via `migrate-ntp.sh`.
- `team-os`: seção "Contexto grande é o maior custo" em `reference/otimizacao-de-tokens.md` (dados medidos: ~97% dos tokens são releitura de histórico; agentes somam 2–3× o líder).

### Alterado
- **Painel da Sala (`/sala-de-controle *painel`) — barra do topo como único lugar de informação:** Sessões, Agentes ativos, Precisam de você, Atividade e Tokens viram botões; cada um abre um painel suspenso (um por vez, fecha com clique fora ou Esc) com a lista clicável que leva ao nó no mapa. Legenda, dica de uso e feed flutuante saem da tela e entram nesses painéis. Tokens contam **desde o último "Zerar contagem"** (base por sessão guardada no navegador), com ranking por sessão e contexto colorido; o micro-indicador de tokens sai dos nós do mapa.
- **Sessão fora da raiz aparece no mapa da Sala:** sessão aberta numa pasta fora da raiz do Command Center (ex.: outro cliente no Drive) vira um projeto "fora da raiz" com os agentes dela, em vez de sumir.
- **README — "Do zero ao time rodando":** o guia de instalação virou um passo a passo de 7 etapas (pasta pai e projetos → clone → Command Center → `*install` → `/team-os` no projeto → Sala de Controle → manutenção), cada uma com o porquê e o que você deve ver. Correções no caminho: um projeto pode ter mais de uma squad (`sites,seo`, `dev,security`); a pasta pai é descoberta sozinha (`.team-os-root` só se os projetos estiverem em outro lugar); a Sala de Controle exige abrir uma sessão na pasta dela; o `*audit` valida o padrão do CT, e quem mostra projeto desatualizado é o Command Center.
- **README — Agent Teams sem configuração manual:** a seção de pré-requisitos mandava editar `~/.claude/settings.json` à mão, mas o `*install` já grava a flag no projeto (`ensure-settings.sh`) e a `/team-os` confere o runtime e a acrescenta no global se faltar. O texto passa a dizer isso, com o único cuidado real: a flag só vale em sessão aberta depois de ela existir.
- **Segurança de código gerado por IA nos QAs e nos agentes de banco** (adaptado de `agency-agents`, MIT — ver `THIRD_PARTY_NOTICES.md`):
  - **Skill `dev-security-patterns` 1.2:** nova seção "Varredura de código gerado por IA", com 5 buscas testadas em bash e zsh: segredo com prefixo público, chave literal, `service_role` no cliente, RLS aberta/`user_metadata`/tabela sem RLS e dado da requisição no prompt de sistema. Traz também a tabela de severidade, a lista do que não acusar (anon key, `pk_`, catálogo público, formulário só com `INSERT`), "segredo vazado = rotacionar" e "correção só vale com nova varredura". O exemplo de policy de admin passou a usar `app_metadata` (antes usava a claim `role` de topo, que nunca casa).
  - **`dev-qa` e `sites-qa`:** a varredura entra no item de segurança do checklist, com piso de severidade (CRITICAL → FAIL, nunca WAIVED; HIGH → FAIL, WAIVED só com decisão explícita do usuário com data e prazo; sem acesso às policies → NÃO VERIFICÁVEL). Quatro linhas novas na Lei de Ferro ("RLS está ativo", "já tirei a chave", "a correção foi aplicada", "é só protótipo/landing").
  - **`dev-data-engineer` e `sites-data`:** policy por identidade, nunca `user_metadata`, `service_role` só no servidor, regra de formulário público e busca 4 anexada ao handoff.
  - **Pressure-test:** 8 cenários ad-hoc. Um falso positivo (formulário de leads só com `INSERT` tratado como CRITICAL) foi corrigido na regra e re-testado.
- **Contagens do CI vêm do manifest do pack**: "95 agentes"/"108 skills" no README e no `CLAUDE.md` passam a ser conferidas pelo `pack-manifest.json` (agentes `origin: custom` e skills próprias de quem usa o pack não entram) — o `CLAUDE.md` também precisa citar as "108 skills".
- **`CLAUDE.md` enxuto, voltado a quem usa o pack**: o ciclo de commit/CHANGELOG/release saiu de lá e foi para o `MAINTAINERS.md`, mantendo a regra de que commit/push são só do mantenedor (`.team-os-maintainer`). README §13 aponta o ciclo do mantenedor para o `MAINTAINERS.md`; §7 D e §11 atualizados; `CONTRIBUTING.md` separa "usar o pack" (sem commit no CT) de "contribuir via PR" (commit normal no próprio fork; manifest em dia, sem mexer em `VERSION`).
- README não propõe mais "commit por projeto" ao propagar: o `*propagate` não faz commit e o texto diz que o commit, se o usuário quiser, é dele.
- **Commit/push/CHANGELOG no CT passam a ser só do mantenedor.** A Definition of Done e o `CLAUDE.md` mandavam commitar no CT para qualquer pessoa que baixasse o pack. Agora o ciclo de commit só vale com o arquivo `.team-os-maintainer` na raiz (ignorado pelo git); sem ele, o ciclo termina no `*audit`/`*propagate` e nada propõe commit, push ou CHANGELOG.
- **`/team-os *compact`: o archivist deixa de ser um agente improvisado.** O fluxo mandava "spawnar um teammate archivist", agente que não existe em nenhum projeto — o lead acabava usando um agente da squad (ex.: `sites-analyst`) e ainda descrevia isso ao usuário. Agora o archivist é um **subagent built-in** (`general-purpose`, Sonnet, missão fixa) que funciona em qualquer projeto, com trava de escopo (compara `git status` fora de `docs/smart-memory/` antes e depois) e plano de confirmação em linguagem simples, sem mecânica de agente. `reference/compact-flow.md` e `SKILL.md`.
- **Sala de Controle nunca tem backup** (só carrega uma cópia da skill; o CT é a fonte). O `*install` pula o backup em `CONTROL_ROOM`.
- **Backups `.claude.bak-*` só no `*install`**: o `*propagate` deixa de copiar o `.claude/` do destino a cada rodada (as cópias somavam 3,9 GB e uma pasta chegou a 18). O `*install` guarda as 3 mais recentes (`BACKUP_KEEP`) e manda as antigas para a Lixeira.
- **Lixeira portável no `*install`**: as cópias antigas de `.claude.bak-*` vão para a Lixeira via `trash.sh` (macOS e Linux) — antes era `~/.Trash`, só macOS.
- `install-to-project.sh` grava skills arquivo por arquivo (sem `rsync --delete`): arquivos que o usuário criou dentro de uma skill do pack não são mais apagados, e não remove mais ícones de pasta (`Icon\r`) do destino. `scan-ct-projects.sh`, `diff-agents.sh` e o Command Center contam à parte os arquivos editados no projeto (`DRIFT_CONFLICT`, `SKILLS_CONFLICT`, `CONFLICT_LIST`) em vez de marcá-los como desatualizados; o destino não pode ser outra cópia do pack (`ERROR=target_is_pack`).

### Corrigido
- **`release.sh` em pasta com acento no macOS:** a checagem "raiz do pack = raiz do git" comparava os caminhos como texto, e o git devolve "ã" numa forma Unicode diferente da do shell — o release recusava rodar em `/Volumes/João…`. Agora compara a pasta (`-ef`).
- **Tokens da Sala só ficam "prontos" quando líder e todos os agentes já foram lidos** (`tokens.py`) — antes o total aparecia parcial e pulava enquanto os transcripts dos agentes ainda eram lidos.
- **`serve.py` da Sala usa um PID por porta**: parar um painel de teste (`--port`) não derruba mais o principal (8787).
- `install-to-project.sh` passa a copiar o `context-watch.sh` (a lista de hooks do instalador é fixa): sem isso o `ensure-settings.sh` registrava o hook nos settings do projeto e o arquivo não existia.
- **Sala de Controle lê a smart-memory no layout atual**: `project-context.py` passa a ler os DIGESTs em `agents/<squad>/<área>/DIGEST.md` (convenção desde a 2.2.0) — antes só enxergava o layout antigo `agents/<área>/` e projetos já migrados apareciam sem "Contexto recente". O layout antigo continua sendo lido até o `/team-os --repair` migrar cada projeto.
- `project-context.py` entende `summary: >` / `|` (bloco YAML em várias linhas) — o resumo do projeto saía como `>`.
- **Leitor de smart-memory dos painéis volta a aparecer** (`/sala-de-controle *painel` e `/team-os-creator *painel`): a regra `.top` absoluta do layout enterprise (00f5902) tirava a barra do leitor do grid, e árvore, nota e grafo ficavam espremidos em 56 px atrás dela. O frontmatter do leitor da Sala também passa a mostrar `summary: >` por extenso.

## [2.3.0] — 2026-09-26 · Economia de tokens e painéis ao vivo

### Adicionado
- **`/sala-de-controle *painel`** — mapa vivo em tempo real (atualiza a cada segundo) no navegador do próprio Claude: a Sala no centro, um nó por projeto, um nó por sessão e os agentes de cada uma, com estado por cor, mensagens entre agentes, feed de eventos e leitor da smart-memory de cada projeto no estilo Obsidian (árvore, wikilinks, grafo). Mostra só quem está operando ou esperando o usuário; agentes parados somem após 30 minutos. Só lê, servidor apenas em `127.0.0.1:8787` (59dc366 … 7139309).
- **`/team-os-creator *painel`** — mapa vivo do CT em `127.0.0.1:8788`: raio no centro, as 10 squads no anel, agentes (persona + cargo) e skills; clique abre o perfil e o arquivo inteiro; layout com barra superior, busca e drawer (443b7a9 … 00f5902).
- **Compactação automática**: no início de cada `/team-os`, se a memória estiver pesada ou tiver notas arquiváveis, a fase mecânica do compact roda sozinha (só `mv`, nunca apaga). Opt-out: `TEAM_OS_AUTO_COMPACT=0`. A fase semântica continua no `*compact`.
- **Teto de DIGEST por script**: `weigh-memory.sh` marca todo `DIGEST.md` acima de 60 linhas (`DIGEST_MAX_LINES`) como HEAVY e o archivist tem o enxugamento como item obrigatório.
- **Hook `guard-smart-memory-read.sh`**: bloqueia leitura de `_archive/`, de pasta inteira e a 4ª nota fora do L0 sem nova busca (`sm-find.sh` zera o contador).
- **Hook `guard-message-size.sh`**: mensagens entre agentes com teto de 20 linhas / 1.500 caracteres; `[handoff]` até 60 linhas.
- **Placar da sessão**: `weigh-memory.sh --save-start` no início e `--report` no fim de rodada, no `*status` e no `*compact` ("Memória: 1.240 → 1.180 linhas (−60) · …").
- `compact-memory.sh --mechanical-only` e saída `COMPACT_MOVED=<n>`; 91 casos novos em `test-hooks.sh` (493 no total).

### Corrigido
- Modelos da Sala de Controle e do maestri-os trocam caminhos reais de máquina por exemplos genéricos (`<raiz>/Minha Marca/…`); o CI volta a checar essas pastas.
- `*install` da Sala de Controle põe `docs/smart-memory/sala-de-controle/snapshot.json` no `.gitignore` — o snapshot guarda trechos das conversas de todas as sessões da máquina.
- Painel da Sala: casa sessão ↔ projeto com acento, não pisca ao redimensionar, clique não se perde, botão da smart-memory aceita aspas no caminho.

### Alterado
- Bloco Native Teams Protocol (regras 1 e 4) cita os dois hooks novos e remove a brecha "grep de frontmatter"; reaplicado nos 95 agentes e 9 templates via `migrate-ntp.sh`.

## [2.2.0] — 2026-09-25 · Auditoria completa aplicada

### Corrigido
- **Hooks de task (`task-quality`, `check-*-progress`) estavam inertes**: liam `title`/`subject` em vez dos campos reais `task_subject`/`task_description` do Claude Code. Corrigidos e cobertos por `scripts/test-hooks.sh`.
- **Guards de git** (`block-git-push`, `block-worktree`, `guard-push-branch`): bloqueiam shell embutido (`sh -c`, `eval`, `xargs`, heredoc, `python -c`), alias inline (`git -c alias.x=push`), `send-pack`, `gh release`/`repo sync`; `guard-push-branch` decide pela branch do repo alvo; `block-worktree` deixa de bloquear `git branch -m/-M/-u`.
- **Regex dos gates em português**: "relatório das campanhas" não bloqueia mais; "Pagar fornecedor X" agora exige PASS; negação ("não aprovado") não conta como aprovação; particípios ("contrato enviado pela contraparte") não bloqueiam.
- **`*install`/`*propagate` copiava 1,3 GB** de runtime da skill `seo` (`.venv`, `ms-playwright`) para cada projeto destino.
- **`*install` cortava skills citadas pelos agentes** de outra squad; agora a lista é derivada do que os agentes instalados citam.
- **`discovery.sh` criava áreas que os agentes não liam** (e não cobria `seo`); áreas agora derivadas da linha `**Área na smart-memory:**` de cada agente.
- Squad `seo` ausente das listas do `team-os`, do `team-os-creator` e do `detect-project-signals.sh`.
- Referências quebradas em skills (`extensions/` inexistente nas `seo-*`, links para repositórios de origem em `sales-enablement`, `data-lake-platform`, `seo-flow`, `slides`).
- Nomes de tools MCP inválidos na squad Social.
- README: contagens, política de modelos, archetypes (9), presets (10), estrutura §5/§6, dimensionamento, comandos e flags do `team-os-creator`.
- `CLAUDE.md` contradizia a si mesmo sobre `block-git-push.sh`.
- Caminho de Python de uma máquina (`CLAUDE_SEO_PYTHON`) commitado em `.claude/settings.json` (movido para `settings.local.json`).

### Alterado
- **Convenção de smart-memory por squad**: `docs/smart-memory/agents/<squad>/<área>/` (antes `agents/<área>/`, que colidia quando duas squads dividiam a mesma pasta). PM sai de `docs/smart-memory/pm/` para `agents/pm/`.
- **Convenção única de stories**: `stories/BACKLOG.md` + `stories/{backlog,active,in-review,done}/<id>-<slug>.md`.
- Squad PM tornada genérica (schema/RPCs específicos de um produto saíram dos agentes).
- Descrições de agentes e skills em português; teto de tamanho (300/400 caracteres).
- `team-os/SKILL.md` reduzido; seções longas movidas para `reference/` (carga sob demanda).
- `validate-agent.sh`: novos checks (`permissionMode`/`effort` obrigatórios, linha de área, paths canônicos, tools MCP contra `reference/mcp-servers.md`, `hooks:` do frontmatter, modo `--skills`).
- `*install` faz merge de `settings.json` (via `ensure-settings.sh`) e backup `.claude.bak-<data>/`.
- `docs/agentes.html` sem fontes externas; verificado no CI (`--check`).

### Adicionado
- `LICENSE` (MIT) e `THIRD_PARTY_NOTICES.md` com a origem e a licença de cada skill importada.
- `scripts/test-hooks.sh`, `scripts/migrate-ntp.sh`, `reference/mcp-servers.md`, `reference/ntp-canonical.md`.
- `CONTRIBUTING.md`, `CHANGELOG.md`, `.editorconfig`, `.gitattributes`.
- CI: teste dos hooks, lint das skills, checagem da página de agentes e dos hooks executáveis.

## [2.1.0] — 2026-09-25

### Adicionado
- `sala-de-controle`: skill opt-in que roteia pedidos entre as sessões do Claude Code (18b1fe2, 411fbba, aaa682c).
- `docs/agentes.html`: perfil completo em modal e tabela de totais por squad (393c5b0, bcc527d).
- Squad **SEO** — 15 agentes, 27 skills, incorporação do claude-seo v2.3.1 (0abf135).
- Squads **Finance** e **Legal** — 16 agentes, 10 skills, 2 hooks de garantia (5fb6182).
- Squad **Brand** — 8 agentes, 6 skills, 2 gates (b869e85).
- Squad **Sales** — 8 agentes, 11 skills, gate de envio (9972c52).
- `maestri-os`: Sala de Controle para o Maestri (3281163 … fbcbc94).
- Squad Sites ganha Astro (85b6c93); `ui-ux-pro-max` v2.13 ligado aos agentes UX (7462a01).

### Corrigido
- Removido o teto arbitrário de 10 agentes simultâneos/por squad (59400e1).

## [2.0.0] — 2026-09-05

### Adicionado
- Ondas 1–5: auditoria aplicada, Smart-Memory v3 (orçamento de tokens, fatos atômicos, TTL, inbox), orquestração de elite, main blindada e fábrica com pressure-test (1e1acb4, 9b672aa, 36fee5a).
- Página oficial dos agentes + gerador (ac80ba7, 9b33ba8).
- Skills dos MCPs oficiais do Google (Ads + GA4) na squad Traffic (baa2bbf).

### Alterado
- Repositório autossuficiente, zero referências a projetos pessoais (130ee5b).

## [1.x] — 2026-04-23 → 2026-08-26

- Commit inicial com agentes, skills e hooks (b70017d).
- Squads Dev, Sites, Social, Traffic e PM; identidade dos agentes; Native Teams Protocol (7f3f64a); rebrand para team-os (2ae05b6).
- Garantia anti-worktree em todo o ecossistema (4274c32); Smart-Memory v2 (b2c900b); compactação (bbf0803).
- Auditoria de agosto: correções críticas, consistência, 6 skills novas (3592555).
