# Notas da engenharia reversa dos cheats (Black, xbe USA)

Endereços do xbe USA, que o recomp usa também para o disco europeu.

## Já prontos (no main)
- **Mundo:** `[0x2D45D4]`. **Jogador:** mundo + 0x30. **Jogo:** `[0x2D45F0]`; dificuldade em `jogo+0x2014C` (0 a 3).
- **Arma:** tipo `+0x00`, linha do tipo `+0xE8`, dados `+0xEC`, dono `+0xF0`, munição primária `+0xF4` e secundária `+0xF8`.
  - Na estrutura de munição: total `+0x14` (u32), pente `+0x18` (u16), pentes `+0x1A` (u8).
  - Atualização da arma: `sub_1EEFD0`.
- **Granadas:** `jogador+0x286` (u16). São descontadas no despachante de eventos de animação `sub_1E8830`.
- **Vida:** `jogador+0x2F0` (float; 1200 cheia nas dificuldades fáceis, 750 nas difíceis).
  - Dano no jogador: `sub_1ED1E0`, `1ED2B0`, `1ED700`, `1ED990`, `1E74B0`.
  - `1DF830` e `1DFA90` atingem só inimigos.
- **Armas prateadas:** `mundo+0x5CB0`, decidido ao carregar a fase em `sub_1EDC90`.
  - Liga com progresso ≥ 2 na tabela `0x2D0E64 + dificuldade×0x100`, ou na dificuldade Black Ops.
  - Ligado, carrega `Stg_XXXX\Guns_s.bin`.
- **Texto em espanhol "problema con el disco":** vem de uma tabela embutida no xbe (mensagem do sistema), não do `MainSp.bin`.

## Escolher arma (branch wip-escolher-arma)
- **Tabela de tipos:** `[[0x2D12D0]]`; o cabeçalho tem a quantidade em `+1` e as linhas em `+4`, 0x20 bytes por tipo.
  - Linha: hash de 64 bits em `+0`/`+4`, dados em `+8`, classe de munição em `+0x1C`.
  - `sub_14090` acha o tipo pelo hash.
- **Trocar pela arma do chão:** evento `0xEEFD4080712F541C` em `sub_1E8830`. Ele chama:
  - `sub_1C5CD0(ebx = jogador, hash)`: prende o modelo à mão durante a animação. Usa `jogador+0x258`, que fora da animação vale 0 e derruba o jogo.
  - `sub_1C2A30(ebx = arma)`: libera a munição.
  - `sub_1C9FA0(ecx = dono, edx = arma, al = tipo, pilha 0)`: transforma a arma.
- **Modelo em primeira pessoa:** só atualiza quando a arma na mão muda. O recomp aperta "trocar arma" duas vezes (`input::TapWeaponSwitch`).
- **17 tipos.** Modelos "normais" (pasta `fpguns` das fases): pst shg snr smg asr ak1 rpg bns hvy gk1 grl mgn p90 mp1 m16 rm1 sm3.

### Tipos testados na fase 0

| Tipo | Classe | Resultado do teste |
|---|---|---|
| 0 | 1 | pistola (pst) |
| 1 | 2 | escopeta (shg) |
| 2 | 3 | sniper (snr) |
| 3 | 4 | uzi (smg) |
| 4 | 5 | fuzil dos inimigos, nome não confirmado |
| 5 | 6 | AK-47 (ak1) |
| 6 | 0xA | bazuca (rpg) |
| 7 | 0xC | nada |
| 8 | 0xF | erro de disco (modelo fora da fase) |
| 9 | 0x10 | não testado |
| 10 | 0x11 | não testado |
| 11 | 0x12 | não testado |
| 12 | 5 | não testado |
| 13 | 2 | não testado |
| 14 | 1 | equipado sem erro, nome não confirmado |
| 15 | 4 | fecha o jogo (modelo fora da fase) |
| 16 | 5 | M16 (m16) |

- **Modelo presente na fase:** o carregamento do modelo (0x1C5CF6) faz a chave com `sub_C09F0(hash lo, hash hi, 0x48000000, 0xE69A1DD7)` (resultado em edx:eax) e procura com `sub_1F83E0([0x2D45D8], chave lo, chave hi)`; 0 = a fase não tem o modelo (erro de disco ou trava). O recomp faz essa busca a cada 500 ms no tique da arma e mostra no F9 só os tipos encontrados (`weapon: types with a model in the level` no log).

### Códigos dos modelos e armas reais

Nomes e descrições do IMFDB (https://www.imfdb.org/index.php?title=Black). O código vem dos arquivos `bg1_<código>` em `levels\level_NN\fpguns`. A versão prateada de cada arma tem o código terminado em 5 (ps5, sh5, sn5...). Tudo marcado com "?" ainda é dedução, não teste.

| Código | Arma no jogo | Classe |
|---|---|---|
| pst | "DC3 Elite" (pistola, Beretta + Desert Eagle) | pistola |
| gk1 | Glock 17 ("Glock 19" no jogo) | pistola |
| mgn | Magnum (S&W 629, munição própria) | pistola |
| smg | Uzi | submetralhadora |
| mp1 | "MP5" (HK94) | submetralhadora |
| sm3 | ? MAC-10 Elite (MAC-11, já vem com silenciador; prata = mc5) | submetralhadora |
| p90 | P90 (usa munição de fuzil) | submetralhadora |
| ak1 | AK-47 | fuzil |
| asr | ? G36C (fuzil dos aliados, com coronha dobrável) | fuzil |
| m16 | "M16" (AR-15A2); prata = m45 | fuzil |
| bns | ? "M16 A2" com lança-granadas M203 (arma bônus do Black Ops; não tem versão prata, já é prata) | fuzil |
| shg | SPAS-12 | escopeta |
| rm1 | Remington 870 | escopeta |
| snr | Walther WA2000 (sniper) | sniper |
| hvy | ? M249 SAW (metralhadora) | metralhadora |
| grl | Lança-granadas M203 avulso | lançador |
| rpg | RPG-7 | lançador |

### Armas normais em cada fase (pasta fpguns, disco europeu)

| Fase | Armas |
|---|---|
| level_00 | pst shg snr smg asr ak1 rpg bns hvy |
| level_01 | gk1 shg snr smg asr ak1 rpg bns hvy |
| level_03 | pst shg smg asr p90 mgn grl rpg bns hvy |
| level_04 | gk1 mgn shg smg mp1 asr m16 rpg bns hvy |
| level_05 | pst shg snr smg asr ak1 grl rpg bns hvy |
| level_06 | rm1 snr smg sm3 asr ak1 rpg bns hvy |
| level_07 | pst rm1 snr smg sm3 asr m16 grl rpg bns hvy |
| level_08 | gk1 mgn rm1 snr smg sm3 mp1 asr rpg bns hvy |

Pelo IMFDB: a P90 só aparece em "Nazran Foundry" (então level_03), e a "M16" e a "MP5" aparecem primeiro em "Tivliz Asylum" (então level_04).

### Tipo → código (pelo teste e pela classe de munição)
- Confirmados no jogo: 0 pst, 1 shg, 2 snr, 3 smg, 4 asr (G36C), 5 ak1, 6 rpg, 10 hvy (M249), 16 "M16".
- No F9, o tipo 0 fica fora da lista, e o 14 aparece como "Pistola" (escolha do teste no jogo).
- Na fase 0, os tipos 7, 8, 9, 11, 12, 13, 14 e 15 fecham o jogo. A fase 0 tem 9 armas normais (pst shg snr smg asr ak1 rpg bns hvy), e os tipos que funcionam nela são exatamente 9: 0 a 6, 10 e 16. Então o 16 deve ser o `bns`, a "M16 A2" bônus com lança-granadas, e não o `m16` (que não está na fase 0). Falta conferir se a arma 16 tem o lança-granadas embaixo.
- Os tipos 7, 8, 9, 11, 12, 13, 14 e 15 ficam com gk1, grl, mgn, p90, mp1, m16, rm1 e sm3.
- Na fase 1 (level_01: gk1 shg snr smg asr ak1 rpg bns hvy), os tipos 7, 8, 9, 11, 12, 13 e 15 fecham o jogo. A única arma nova da fase é a gk1, então o **14 é a gk1 (Glock 17)**. Sobram grl, mgn, p90, mp1, m16, rm1 e sm3 para 7, 8, 9, 11, 12, 13 e 15.
- Próximo teste: level_03 (Nazran Foundry: p90, mgn, grl) e level_04 (mp1, m16).
  - Prováveis pela classe: 13 rm1 (classe 2, escopeta), 14 gk1 (classe 1, pistola), 12 p90 ou m16 (classe 5, munição de fuzil), 15 mp1 ou sm3 (classe 4, submetralhadora).
  - 7, 8, 9 e 11 ficam com grl, mgn e as duas que sobrarem.
- **Uma arma só na mão:** o Equipar troca o tipo, mas o modelo só muda quando a mão troca de arma. Sem uma segunda arma, a mão não troca. O recomp então desfaz o Equipar depois de 3 tentativas e o F9 avisa que é preciso uma segunda arma.
- Como fechar: o log grava `weapon: types with a model in the level XXXXXXXX` em cada fase. Cada bit ligado é um tipo, e cruzando com a tabela de fases acima dá para resolver o resto.

### Falta
- Juntar as linhas `weapon: types with a model in the level` de várias fases e fechar a tabela tipo → código.
- Juntar no main depois do teste.
