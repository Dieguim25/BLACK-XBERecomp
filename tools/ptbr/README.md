# Tradução PT-BR do Black

Patch de tradução para português do Brasil dos textos do jogo e das fontes, para as versões **USA** e **Europa** do Black (Xbox).

Nenhum arquivo do jogo vem aqui. O script gera os arquivos traduzidos a partir dos arquivos do **seu** jogo:

- `traducao_ptbr.json`: só as frases traduzidas, cada uma pelo ID do texto no jogo.
- `aplicar_traducao.py`: aplica a tradução e acrescenta Ã/ã/Õ/õ às fontes.

## Como usar

### Jeito mais fácil: `traduzir.bat`

Na raiz do projeto, dê dois cliques em **`traduzir.bat`**, com o jogo fechado. Ele:

- acha a pasta do jogo sozinho: usa `out\build\release\assets` se existir, senão a `assets` da raiz;
- usa o Python instalado no PC. Se não houver, baixa o **Python embutido** (versão "embeddable", cerca de 11 MB) de python.org para `tools\ptbr\python` e usa esse nas próximas vezes, sem instalar nada no Windows;
- roda a tradução e pergunta o idioma, se o jogo for da Europa.

Também aceita a pasta e o idioma pelo terminal:

```
traduzir.bat "C:\caminho\do\jogo" ambos
```

O resto desta seção explica como rodar o script direto com o Python.

### Requisitos

- **Python 3.6 ou mais novo** (testado no 3.15), de https://www.python.org/downloads/. Na instalação, marque **"Add python.exe to PATH"**. Usa só a biblioteca padrão, sem instalar mais nada. No Windows, se o comando `python` não funcionar, use `py`.
- **Arquivos do jogo extraídos numa pasta.** O recomp também aceita a ISO direto em `assets`, mas o script precisa dos arquivos soltos. Para extrair uma ISO, use o `extract-xiso`.
- **Versão original do disco:** USA ou Europa, as que o recomp aceita.

### Passo a passo

1. Coloque os arquivos do jogo na pasta `assets` do recomp, como de costume, e compile.
2. Feche o jogo, se estiver aberto.
3. Abra o PowerShell na pasta do projeto:

   ```
   cd "C:\caminho\do\BLACK-XBERecomp"
   ```

4. Rode o script, apontando para a pasta `assets` (a que tem `language`):

   ```
   python tools\ptbr\aplicar_traducao.py assets --idioma ambos
   ```

5. Abra o jogo. Não precisa compilar de novo: a tradução fica nos arquivos do jogo, não no código.

### Qual pasta `assets`

O jogo procura a pasta `assets` ao lado do `BLACK.exe` e, se não achar, nas pastas acima dele. Num build novo, sem outra pasta, é a `assets` da raiz do projeto. Se você criou uma `assets` dentro de `out\build\release`, é essa que o jogo usa, e o script tem que ser aplicado nela:

```
python tools\ptbr\aplicar_traducao.py out\build\release\assets --idioma ambos
```

### Conferindo

- O menu do recomp (Esc e F9) fica em PT-BR depois do script, nas duas versões.
- Os textos do jogo (menus, missões, legendas) só ficam em PT-BR depois do script.
- **Jogo da Europa abrindo em espanhol:** o script ainda não foi aplicado na pasta que o jogo usa. Com o Windows em português, o recomp escolhe o espanhol, que neste fork é o lugar do PT-BR. Sem o script, aparece o espanhol original.

### Versão e idioma

O script reconhece a versão pelos arquivos:

- **USA:** tem só `MainUS.bin`. O inglês é traduzido, sem perguntas.
- **Europa:** tem `MainUK.bin` e os outros idiomas. O script pergunta qual idioma do jogo vira português:
  1. **Inglês:** no recomp, deixe IDIOMA em Inglês.
  2. **Espanhol:** com o Windows em português, o recomp já escolhe esse idioma, e o menu do recomp também fica em PT-BR.
  3. **Os dois (recomendado):** funciona com qualquer uma das duas opções de idioma.

Para não responder à pergunta, use `--idioma ingles`, `--idioma espanhol` ou `--idioma ambos`:

```
python tools\ptbr\aplicar_traducao.py assets --idioma ambos
```

Sem um terminal para responder, o script traduz os dois. O idioma que não for escolhido volta ao original, caso uma execução anterior o tenha traduzido.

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
- **USA:** o disco só tem um idioma, e o jogo fica em PT-BR.
- **Menus do recomp (Esc e F9):** o script grava `language/ptbr.txt`. Com esse arquivo, o recomp mostra os próprios menus em PT-BR nas duas versões, qualquer que seja o idioma do Windows.
