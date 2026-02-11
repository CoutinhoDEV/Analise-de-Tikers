# GDevelop 5 — Folha de Eventos (Núcleo)  
## As Aventuras de Stella e Allana (Endless Runner Mobile)

> Formato usado: **CONDIÇÃO -> AÇÃO**  
> Arquitetura: **PlayerHitbox** (lógica) + **PlayerSprite** (visual)

---

## Grupo: 00_Constantes e Variáveis

### Variáveis de Objeto (PlayerHitbox)
- `EstaGirando` (boolean: 0/1)
- `PodeGirar` (boolean: 0/1)
- `Morto` (boolean: 0/1)

### Variáveis de Cena
- `VelocidadeRunner` (número, ex: 320)
- `ForcaPulo` (número, ex: 900)
- `ShakeForcaImpacto` (número, ex: 6)
- `ShakeTempoImpacto` (número, ex: 0.12)

### Timers recomendados
- Timer de objeto em `PlayerHitbox`: `CooldownGiro`

---

## Grupo: 01_Inicialização da Cena

1. **No começo da cena** -> Definir `PlayerHitbox.Variable(EstaGirando) = 0`.
2. **No começo da cena** -> Definir `PlayerHitbox.Variable(PodeGirar) = 1`.
3. **No começo da cena** -> Definir `PlayerHitbox.Variable(Morto) = 0`.
4. **No começo da cena** -> Definir variáveis de cena (`VelocidadeRunner`, `ForcaPulo`, `ShakeForcaImpacto`, `ShakeTempoImpacto`).
5. **No começo da cena** -> Reiniciar timer `CooldownGiro` do `PlayerHitbox`.

---

## Grupo: 02_Movimento Base (Auto-Run + Pulo)

1. **PlayerHitbox.Variable(Morto) = 0** -> Simular tecla **Direita** no comportamento Plataforma do `PlayerHitbox`.
2. **BotãoUI_Pular está pressionado** E **PlayerHitbox está no chão** E **PlayerHitbox.Variable(Morto) = 0** -> Simular tecla **Pulo** no comportamento Plataforma.
3. **BotãoUI_Pular foi tocado (trigger once)** E **PlayerHitbox está no chão** -> Tocar som `SFX_Pulo`.
4. **PlayerHitbox.Variable(Morto) = 1** -> Não simular entradas de movimento (bloquear controles).

---

## Grupo: 03_Sincronização Visual (Hitbox separada)

1. **Sempre** -> Posicionar `PlayerSprite.X()` = `PlayerHitbox.X()`.
2. **Sempre** -> Posicionar `PlayerSprite.Y()` = `PlayerHitbox.Y()`.
3. **PlayerHitbox está no chão** E **PlayerHitbox.Variable(EstaGirando) = 0** -> Trocar animação do `PlayerSprite` para `Corrida`.
4. **PlayerHitbox NÃO está no chão** E **PlayerHitbox.Variable(EstaGirando) = 0** -> Trocar animação do `PlayerSprite` para `Pulo`.

---

## Grupo: 04_Giro (Estado Crítico + Anti-spam)

### Entrada do giro
1. **BotãoUI_Girar foi tocado (trigger once)** E **PlayerHitbox.Variable(PodeGirar) = 1** E **PlayerHitbox.Variable(EstaGirando) = 0** E **PlayerHitbox.Variable(Morto) = 0** ->
   - Definir `PlayerHitbox.Variable(EstaGirando) = 1`
   - Definir `PlayerHitbox.Variable(PodeGirar) = 0`
   - Reiniciar timer `CooldownGiro` do `PlayerHitbox`
   - Trocar animação do `PlayerSprite` para `Giro`
   - Reiniciar animação do `PlayerSprite` (frame 0)
   - Tocar som `SFX_GiroVento`
   - (Mobile) Acionar vibração curta de confirmação (ex: 20ms)

### Saída do giro baseada em animação
2. **PlayerHitbox.Variable(EstaGirando) = 1** E **PlayerSprite animação atual = Giro** E **PlayerSprite animação terminou** -> Definir `PlayerHitbox.Variable(EstaGirando) = 0`.

### Liberação do próximo giro por cooldown
3. **Timer `CooldownGiro` do PlayerHitbox >= 0.35s** E **PlayerHitbox.Variable(EstaGirando) = 0** -> Definir `PlayerHitbox.Variable(PodeGirar) = 1`.

### Segurança anti-spam adicional
4. **BotãoUI_Girar foi tocado** E (**PlayerHitbox.Variable(EstaGirando) = 1** OU **PlayerHitbox.Variable(PodeGirar) = 0**) -> Não fazer nada (input ignorado).

**Por que desse desenho?**  
- `EstaGirando` controla a janela real de “hit ofensivo” e depende da animação terminar (sensação correta e previsível).  
- `PodeGirar` + timer evita spam instantâneo mesmo que a animação seja curta ou interrompida.  
- Separar as duas variáveis evita bugs comuns de estado (travar em giro ou liberar giro cedo demais).

---

## Grupo: 05_Câmera (X segue, Y travado)

1. **Sempre** -> Centralizar câmera no eixo X em `PlayerHitbox.X()` (camada principal).
2. **Sempre** -> Forçar centro Y da câmera para um valor fixo (ex: `CameraYBase` da cena, como 360).

> Dica prática: guarde `CameraYBase` em variável de cena no início e reaplique a cada frame para impedir oscilação vertical.

---

## Grupo: 06_Colisões Letais (Regras principais)

### 6.1 Caixa/Inimigo vs Jogador correndo/pulando
1. **PlayerHitbox está em colisão com InimigoOuCaixa** E **PlayerHitbox.Variable(EstaGirando) = 0** E **PlayerHitbox.Variable(Morto) = 0** ->
   - Definir `PlayerHitbox.Variable(Morto) = 1`
   - Tocar som `SFX_DanoErro`
   - (Mobile) Vibração média de dano (ex: 80ms)
   - Pausa curta opcional (hit-stop leve: 0.05s)
   - Reiniciar cena (ou trocar para cena de Game Over)

### 6.2 Caixa/Inimigo vs Jogador girando
2. **PlayerHitbox está em colisão com InimigoOuCaixa** E **PlayerHitbox.Variable(EstaGirando) = 1** ->
   - Deletar `InimigoOuCaixa`
   - Tocar som `SFX_ImpactoSucesso`
   - Criar objeto `FX_ExplosaoFumaca` na posição do inimigo
   - Aplicar Camera Shake (força `ShakeForcaImpacto`, tempo `ShakeTempoImpacto`)
   - (Mobile) Vibração curta de impacto bem-sucedido (ex: 30ms)
   - (Opcional) Somar pontos/combo

### 6.3 Buraco/Espinho vs Jogador (qualquer estado)
3. **PlayerHitbox está em colisão com BuracoOuEspinho** E **PlayerHitbox.Variable(Morto) = 0** ->
   - Definir `PlayerHitbox.Variable(Morto) = 1`
   - Tocar som `SFX_DanoErro`
   - (Mobile) Vibração longa de falha (ex: 120ms)
   - Reiniciar cena (ou Game Over)

---

## Grupo: 07_Áudio e Prioridades de Feedback

1. **Evento de pulo válido** -> `SFX_Pulo` (volume moderado, prioridade média).
2. **Evento de início de giro** -> `SFX_GiroVento` (curto, prioridade média).
3. **Evento de destruição por giro** -> `SFX_ImpactoSucesso` + partículas + shake (prioridade alta).
4. **Evento de morte/dano** -> `SFX_DanoErro` (prioridade máxima da falha).

> Ajuste recomendado: Ducking simples de efeitos (reduzir sons não críticos por 0.1–0.2s no impacto) para destacar acerto/erro.

---

## Grupo: 08_Organização (Boas práticas de Event Sheet)

1. **Sub-eventos por contexto**: manter colisão de inimigo com dois ramos (girando / não girando) no mesmo bloco para evitar conflito.
2. **Trigger once nos botões UI**: essencial para evitar repetição por frame em mobile.
3. **Ordem de execução**: bloco de morte deve vir antes de lógicas cosméticas para impedir ações após `Morto = 1`.
4. **Nomes claros**: prefira grupos `01_`, `02_`... para leitura sequencial da lógica.

---

## Fluxo resumido (estado do jogador)

- **Correndo/Pulando**: auto-run ativo, pulo permitido no chão, colisão com inimigo/caixa = morte.  
- **Girando**: iniciado por botão (com trava), termina somente quando animação de giro termina, colisão com inimigo/caixa = destruição com feedback completo.  
- **Morto**: entradas bloqueadas, toca feedback de erro e reinicia/transiciona cena.

Esse desenho entrega o “timing de reação” que você quer (estilo runner com leitura rápida), com respostas sensoriais claras para **acerto** e **erro**.
