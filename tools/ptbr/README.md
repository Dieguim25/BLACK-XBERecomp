# Tradução PT-BR do Black

Patch de tradução para português do Brasil dos textos do jogo e das fontes, para as versões **USA** e **Europa** do Black (Xbox).

Nenhum arquivo do jogo vem aqui. O script gera os arquivos traduzidos a partir dos arquivos do **seu** jogo:

- `traducao_ptbr.json`: só as frases traduzidas, cada uma pelo ID do texto no jogo.
- `aplicar_traducao.py`: aplica a tradução e acrescenta Ã/ã/Õ/õ às fontes.

## Como usar

Requer Python 3.8 ou mais novo. Usa só a biblioteca padrão, sem instalar nada.

1. Coloque os arquivos do jogo na pasta `assets` do recomp, como de costume.
2. Rode, apontando para a pasta que tem `language`:

   ```
   python tools\ptbr\aplicar_traducao.py assets
   ```

3. Abra o jogo.

O script altera:

| Arquivo | Versão | O que muda |
|---|---|---|
| `language/strings/MainUS.bin` | USA | textos em PT-BR |
| `language/strings/MainUK.bin`, `MainSp.bin` | Europa | textos em PT-BR (inglês e espanhol) |
| `language/fonts/Small.bin`, `Big.bin` | ambas | Ã/ã (e Õ/õ na Big) desenhados a partir do A, do O e do til do Ñ da própria fonte |

Os originais ficam em `language/_original_ptbr/`. Rodar de novo refaz tudo a partir deles. Para desfazer, copie esses arquivos de volta.

As fontes continuam com o mesmo tamanho. Os glifos novos ocupam os registros de Ÿ, ÿ, Ý e ý, que nenhum texto do jogo usa em nenhum idioma.

## Idioma no recomp

- **Europa:** com o Windows em português, o recomp escolhe sozinho o espanhol, que neste fork é o PT-BR, para o jogo e para o menu do recomp. A opção IDIOMA aparece como "Português". Em inglês, o jogo também fica em PT-BR, porque o `MainUK.bin` está traduzido.
- **USA:** o disco só tem um idioma, então o jogo fica em PT-BR, mas o menu próprio do recomp fica em inglês.
