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

### Falta
- Testar a lista filtrada em várias fases e confirmar os nomes dos tipos 4, 7 e 8 a 15.
- Juntar no main depois do teste.
