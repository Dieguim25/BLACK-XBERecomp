"""Aplica a tradução PT-BR do Black (Xbox) nos arquivos do SEU jogo.

Uso:  python aplicar_traducao.py <pasta do jogo> [--idioma ingles|espanhol|ambos]
      (a pasta com default.xbe e language\\; por exemplo a pasta assets do recomp)

A versão é reconhecida pelos arquivos: a USA tem só MainUS.bin; a Europa tem MainUK.bin e os
outros idiomas. Na Europa o script pergunta qual idioma do jogo vira português: o inglês, o
espanhol ou os dois (ou use --idioma para não perguntar; sem terminal, traduz os dois). O idioma
que não for escolhido volta ao original, se uma execução anterior o tinha traduzido.

O que faz, só com a biblioteca padrão do Python 3.6+:
  - language/strings/MainUS.bin (USA), MainUK.bin e/ou MainSp.bin (Europa): troca os textos pelos
    de traducao_ptbr.json, pelo ID de cada texto; os demais ficam como estão;
  - language/fonts/Small.bin e Big.bin: desenha Ã/ã (e Õ/õ na Big) a partir do A, do O e do til do Ñ
    da própria fonte, reaproveitando glifos que nenhum idioma usa (Ÿ ÿ Ý ý), sem mudar o tamanho.
Antes de alterar, guarda os originais em language/_original_ptbr/ (uma vez só). Rodar de novo
refaz a partir desses originais, então é seguro repetir.
Nenhum arquivo do jogo vem com este patch: tudo é gerado a partir dos arquivos de quem joga.
"""
import json
import os
import shutil
import stat
import struct
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- textos: Main*.bin
# cabeçalho de 8 bytes, quantidade, início da tabela de offsets; cada texto: ID (u32) + UTF-8 + NUL,
# alinhado a 4 (menos o último)


def ler_textos(d):
    n, tab = struct.unpack_from('<II', d, 8)
    out = []
    for o in struct.unpack_from('<%dI' % n, d, tab):
        h = struct.unpack_from('<I', d, o)[0]
        out.append((h, d[o + 4:d.index(b'\0', o + 4)]))
    return out


def montar_textos(d, traducao):
    textos = ler_textos(d)
    n = len(textos)
    pos = 0x10 + 4 * n
    corpo = bytearray()
    offs = []
    trocados = 0
    for i, (h, s) in enumerate(textos):
        t = traducao.get('%08x' % h)
        if t is not None:
            s = t.encode('utf-8')
            trocados += 1
        offs.append(pos + len(corpo))
        corpo += struct.pack('<I', h) + s + b'\0'
        if i != n - 1:
            while len(corpo) % 4:
                corpo += b'\0'
    return d[:8] + struct.pack('<II', n, 0x10) + struct.pack('<%dI' % n, *offs) + bytes(corpo), trocados


# ---------------------------------------------------------------- DXT3
def c565(c):
    return ((c >> 11 & 31) * 255 // 31, (c >> 5 & 63) * 255 // 63, (c & 31) * 255 // 31)


def paleta(c0, c1):
    p0, p1 = c565(c0), c565(c1)
    return [p0, p1, tuple((2 * x + y) // 3 for x, y in zip(p0, p1)), tuple((x + 2 * y) // 3 for x, y in zip(p0, p1))]


def ler_dxt3(d, ini, w, h):
    img = [[None] * w for _ in range(h)]
    for by in range(h // 4):
        for bx in range(w // 4):
            o = ini + (by * (w // 4) + bx) * 16
            a = struct.unpack_from('<Q', d, o)[0]
            c0, c1, idx = struct.unpack_from('<HHI', d, o + 8)
            pal = paleta(c0, c1)
            for k in range(16):
                img[by * 4 + k // 4][bx * 4 + k % 4] = pal[idx >> 2 * k & 3] + ((a >> 4 * k & 15) * 17,)
    return img


def bloco_dxt3(pix):
    a = 0
    for k, p in enumerate(pix):
        a |= ((p[3] + 8) // 17 & 15) << 4 * k
    vis = [p for p in pix if p[3] > 0] or pix
    lum = lambda p: p[0] * 3 + p[1] * 6 + p[2]
    to565 = lambda p: ((p[0] * 31 + 127) // 255 << 11) | ((p[1] * 63 + 127) // 255 << 5) | ((p[2] * 31 + 127) // 255)
    c0, c1 = to565(max(vis, key=lum)), to565(min(vis, key=lum))
    if c0 < c1:
        c0, c1 = c1, c0
    pal = paleta(c0, c1)
    idx = 0
    for k, p in enumerate(pix):
        idx |= min(range(4), key=lambda i: sum((p[c] - pal[i][c]) ** 2 for c in range(3))) << 2 * k
    return struct.pack('<QHHI', a, c0, c1, idx)


# ---------------------------------------------------------------- fontes: Small.bin / Big.bin
# "4.1v", fim dos glifos, ..., +0x1C glifo padrão, +0x20 128 baldes (código & 0x7F) apontando para
# registros de 0x28 bytes (7 floats: u v largura altura x y avanço; +0x1C código; +0x20 minúscula),
# depois um cabeçalho de textura de 0x80 bytes (formato 0x0E = DXT3, largura, altura) e a textura.

def montar_fonte(d, remover):
    d = bytearray(d)
    fim = struct.unpack_from('<I', d, 4)[0]
    padrao = struct.unpack_from('<I', d, 0x1C)[0]
    fmt, W, H = struct.unpack_from('<III', d, fim + 0x34)
    if fmt != 0x0E:
        raise ValueError('textura não é DXT3')
    tex = fim + 0x80
    regs = []
    o = 0x220
    while o <= padrao:
        regs.append(bytearray(d[o:o + 0x28]))
        o += 0x28
    codigo = lambda r: struct.unpack_from('<I', r, 0x1C)[0]
    floats = lambda r: struct.unpack_from('<7f', r, 0)
    por = {codigo(r): r for r in regs}
    if ord('Ã') in por:
        return None  # já tem
    img = ler_dxt3(d, tex, W, H)

    def caixa(c):
        u, v, w, h = floats(por[ord(c)])[:4]
        return round(u * W), round(v * H), round(w * W), round(h * H)

    ocupado = [[img[y][x][3] > 0 for x in range(W)] for y in range(H)]
    for r in regs:
        u, v, w, h = floats(r)[:4]
        if u < 0:
            continue
        x0, y0 = round(u * W), round(v * H)
        for y in range(max(0, y0 - 1), min(H, y0 + round(h * H) + 1)):
            for x in range(max(0, x0 - 1), min(W, x0 + round(w * W) + 1)):
                ocupado[y][x] = True

    def lugar(gw, gh, m=2):
        bw, bh = (gw + 2 * m + 3) // 4 * 4, (gh + 2 * m + 3) // 4 * 4
        for by in range(H - bh, -1, -4):
            for bx in range(W - bw, -1, -4):
                if not any(ocupado[y][x] for y in range(by, by + bh) for x in range(bx, bx + bw)):
                    for y in range(by, by + bh):
                        for x in range(bx, bx + bw):
                            ocupado[y][x] = True
                    return bx + m, by + m, (bx, by, bw, bh)
        raise ValueError('sem espaço na textura')

    sujos = set()

    def compor(novo, base):
        bx, by, bw, bh = caixa(base)
        tx, ty, tw, th = caixa('Ñ')
        k = th - caixa('N')[3]  # linhas do til
        gw, gh = max(bw, tw), bh + k
        px, py, blk = lugar(gw, gh)
        for y in range(gh):
            for x in range(gw):
                img[py + y][px + x] = (0, 0, 0, 0)
        for y in range(k):
            for x in range(tw):
                img[py + y][px + (gw - tw) // 2 + x] = img[ty + y][tx + x]
        for y in range(bh):
            for x in range(bw):
                img[py + k + y][px + (gw - bw) // 2 + x] = img[by + y][bx + x]
        for yy in range(blk[1], blk[1] + blk[3], 4):
            for xx in range(blk[0], blk[0] + blk[2], 4):
                sujos.add((xx // 4, yy // 4))
        u, v, w, h, xo, yo, av = floats(por[ord(base)])
        novos = []
        for c, minuscula in ((novo, 0), (novo.lower(), 1)):
            r = bytearray(0x28)
            struct.pack_into('<7f', r, 0, px / W, py / H, gw / W, gh / H, xo - ((gw - bw) // 2) / W, yo - k / H, av)
            struct.pack_into('<III', r, 0x1C, ord(c), minuscula, 0)
            novos.append(r)
        return novos

    novos = []
    if ord('Õ') not in por:
        novos += compor('Õ', 'O')
    novos += compor('Ã', 'A')
    rm = {ord(c) for c in remover[:len(novos)]}
    if not rm <= set(por):
        raise ValueError('glifos a reaproveitar não encontrados')
    corpo = [r for r in regs[:-1] if codigo(r) not in rm]
    for r in novos:
        b = codigo(r) & 0x7F
        i = max((i for i, x in enumerate(corpo) if codigo(x) & 0x7F == b), default=len(corpo) - 1)
        corpo.insert(i + 1, r)
    corpo.append(regs[-1])
    tabela = [padrao] * 128
    for i, r in enumerate(corpo[:-1]):
        b = codigo(r) & 0x7F
        if tabela[b] == padrao:
            tabela[b] = 0x220 + 0x28 * i
    struct.pack_into('<128I', d, 0x20, *tabela)
    for i, r in enumerate(corpo):
        d[0x220 + 0x28 * i:0x248 + 0x28 * i] = r
    for bx, by in sujos:
        o = tex + (by * (W // 4) + bx) * 16
        d[o:o + 16] = bloco_dxt3([img[by * 4 + j][bx * 4 + i] for j in range(4) for i in range(4)])
    return bytes(d)


# ---------------------------------------------------------------- principal
def gravar(caminho, dados):
    """grava, tirando antes o somente leitura (arquivos copiados de um DVD costumam vir assim)"""
    if os.path.exists(caminho):
        os.chmod(caminho, stat.S_IREAD | stat.S_IWRITE)
    with open(caminho, 'wb') as f:
        f.write(dados)


def original(lang, rel):
    """o arquivo original: o guardado em _original_ptbr, guardando-o na primeira vez"""
    atual = os.path.join(lang, rel)
    copia = os.path.join(lang, '_original_ptbr', rel)
    if not os.path.exists(copia):
        os.makedirs(os.path.dirname(copia), exist_ok=True)
        shutil.copy2(atual, copia)
    with open(copia, 'rb') as f:
        return f.read()


IDIOMAS = {'ingles': ['MainUK.bin'], 'espanhol': ['MainSp.bin'], 'ambos': ['MainUK.bin', 'MainSp.bin']}
OUTROS = ('MainFr.bin', 'MainGe.bin', 'MainIt.bin')


def argumentos(args):
    pasta, idioma = None, None
    i = 0
    while i < len(args):
        if args[i] == '--idioma' and i + 1 < len(args):
            idioma = args[i + 1].lower()
            i += 2
        elif args[i].startswith('--idioma='):
            idioma = args[i].split('=', 1)[1].lower()
            i += 1
        elif pasta is None:
            pasta = args[i]
            i += 1
        else:
            return None, None
    if idioma is not None:
        idioma = idioma.replace('inglês', 'ingles')
        if idioma not in IDIOMAS:
            return None, None
    return pasta, idioma


def perguntar():
    print()
    print('Versão europeia: o jogo tem inglês, francês, alemão, italiano e espanhol.')
    print('Qual idioma do jogo deve virar português?')
    print('  1) Inglês   (o jogo em inglês fica em PT-BR)')
    print('  2) Espanhol (o jogo em espanhol fica em PT-BR, e o menu do recomp também)')
    print('  3) Os dois  (recomendado)')
    while True:
        try:
            r = input('Escolha [3]: ').strip()
        except EOFError:
            r = ''
        if r in ('', '3'):
            return 'ambos'
        if r == '1':
            return 'ingles'
        if r == '2':
            return 'espanhol'
        print('Digite 1, 2 ou 3.')


def restaurar(lang, rel):
    """volta o arquivo ao original guardado, se houver; True se restaurou"""
    copia = os.path.join(lang, '_original_ptbr', rel)
    if not os.path.exists(copia):
        return False
    with open(copia, 'rb') as f:
        gravar(os.path.join(lang, rel), f.read())
    return True


def main():
    pasta, idioma = argumentos(sys.argv[1:])
    if not pasta:
        print(__doc__)
        return 1
    lang = next((os.path.join(pasta, n) for n in ('language', 'Language') if os.path.isdir(os.path.join(pasta, n))), None)
    if not lang:
        print('Não achei a pasta language em', pasta)
        return 1
    tem = lambda nome: os.path.exists(os.path.join(lang, 'strings', nome))
    with open(os.path.join(AQUI, 'traducao_ptbr.json'), encoding='utf-8') as f:
        traducao = json.load(f)

    if tem('MainUS.bin') and not tem('MainUK.bin'):
        print('Versão reconhecida: USA (só inglês).')
        if idioma and idioma != 'ingles':
            print('A versão USA não tem espanhol: o inglês será traduzido.')
        alvos, fora = ['MainUS.bin'], []
    elif tem('MainUK.bin'):
        outros = [n[4:6] for n in ('MainSp.bin',) + OUTROS if tem(n)]
        print('Versão reconhecida: Europa (%s).' % ', '.join(['UK'] + outros))
        if not tem('MainSp.bin'):
            print('Sem MainSp.bin: só o inglês será traduzido.')
            alvos, fora = ['MainUK.bin'], []
        else:
            if idioma is None:
                idioma = perguntar() if sys.stdin and sys.stdin.isatty() else 'ambos'
            alvos = IDIOMAS[idioma]
            fora = [n for n in IDIOMAS['ambos'] if n not in alvos]
    else:
        print('Nenhum MainUS.bin ou MainUK.bin em', os.path.join(lang, 'strings'))
        return 1

    for nome in alvos:
        rel = os.path.join('strings', nome)
        novo, n = montar_textos(original(lang, rel), traducao)
        gravar(os.path.join(lang, rel), novo)
        print('%-11s %d textos traduzidos' % (nome, n))
    for nome in fora:
        if restaurar(lang, os.path.join('strings', nome)):
            print('%-11s voltou ao original' % nome)
        else:
            print('%-11s mantido como está' % nome)
    if fora == ['MainUK.bin']:
        print('Aviso: com o Windows em português o recomp já escolhe o espanhol, então o jogo abre em PT-BR.')
    elif fora == ['MainSp.bin']:
        print('Aviso: no recomp, deixe IDIOMA em Inglês; em Espanhol o jogo ficaria em espanhol.')

    for nome, remover in (('Small.bin', 'Ÿÿ'), ('Big.bin', 'ŸÿÝý')):
        rel = os.path.join('fonts', nome)
        if not os.path.exists(os.path.join(lang, rel)):
            print('Fonte não encontrada:', rel)
            return 1
        novo = montar_fonte(original(lang, rel), remover)
        if novo is None:
            print('%-11s já tinha Ã/ã, mantida' % nome)
            continue
        gravar(os.path.join(lang, rel), novo)
        print('%-11s Ã/ã%s adicionados' % (nome, ' e Õ/õ' if nome == 'Big.bin' else ''))
    # a marca que faz o recomp mostrar os próprios menus (Esc, F9) em PT-BR, também na versão USA
    gravar(os.path.join(lang, 'ptbr.txt'), b'PT-BR\r\n')
    print('Pronto. Originais em', os.path.join(lang, '_original_ptbr'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
