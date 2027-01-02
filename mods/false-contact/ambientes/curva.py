"""Muda a curva de volume por distancia de um som, so no pacote de som de um nivel.

uso: python curva.py <LEVEL_SOUND_OVERRIDE.PCK> <id da atenuacao> <id novo> "<dist>:<valor>,..." [--gravar]

O valor e o do Wwise: 0 = cheio, -1 = silencio, ganho = 1 + valor. A curva nova precisa ter
o mesmo numero de pontos da original, porque nada muda de tamanho no arquivo.
A atenuacao ganha um id novo: varios bancos do jogo trazem a original, e o primeiro carregado vence.
Sem --gravar, so mostra o que faria. Com --gravar, faz copia ao lado (.antes-da-curva).
"""
import os, shutil, struct, sys

def objetos(b):
    p = -1
    while (p := b.find(b"BKHD", p + 1)) >= 0:
        k = p
        while k + 8 <= len(b) and (k == p or b[k:k+4] != b"BKHD") and b[k:k+4] in (b"BKHD", b"DIDX", b"DATA", b"HIRC", b"STID", b"STMG", b"ENVS", b"FXPR"):
            n = struct.unpack_from("<I", b, k + 4)[0]
            if b[k:k+4] == b"HIRC":
                q = k + 12
                for _ in range(struct.unpack_from("<I", b, k + 8)[0]):
                    tipo, tam = struct.unpack_from("<BI", b, q)
                    yield p, tipo, q + 5, tam
                    q += 5 + tam
            k += 8 + n

def mudar(b, velho, novo, pontos):
    b = bytearray(b); v, nv = struct.pack("<I", velho), struct.pack("<I", novo); curvas = refs = 0
    for banco, tipo, ini, tam in list(objetos(bytes(b))):
        o = bytes(b[ini:ini+tam])
        if tipo == 14 and o[:4] in (v, nv):
            # id, cone, 5 indices de curva, quantidade de curvas; a 1a curva e a de volume
            k = 4 + 1 + 5 + 1
            escala, cont = struct.unpack_from("<BH", o, k)
            assert o[4] == 0 and escala == 2 and cont == len(pontos), (o[:20].hex(), escala, cont)
            print("banco em", banco, "curva atual", [tuple(round(x, 3) for x in struct.unpack_from("<ff", o, k+3+12*j)) for j in range(cont)])
            for j, (d, g) in enumerate(pontos):
                struct.pack_into("<ffI", b, ini+k+3+12*j, d, g, 4)   # 4 = linear
            b[ini:ini+4] = nv; curvas += 1
        elif tipo != 14:
            for alvo in (v,):
                q = -1
                while (q := o.find(alvo, q + 1)) >= 0:
                    print("  referencia no objeto", struct.unpack_from("<I", o)[0], "tipo", tipo, "em", q)
                    b[ini+q:ini+q+4] = nv; refs += 1
    return bytes(b), curvas, refs

if __name__ == "__main__":
    arq, velho, novo = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    pts = [tuple(float(x) for x in p.split(":")) for p in sys.argv[4].split(",")]
    assert pts[0][0] == 0 and all(a[0] < c[0] for a, c in zip(pts, pts[1:])) and all(-1 <= g <= 0 for _, g in pts)
    antes = open(arq, "rb").read(); depois, c, r = mudar(antes, velho, novo, pts)
    print("curvas", c, "referencias", r, "bytes mudados", sum(x != y for x, y in zip(antes, depois)))
    assert len(antes) == len(depois) and c
    if "--gravar" in sys.argv:
        if not os.path.exists(arq + ".antes-da-curva"): shutil.copy2(arq, arq + ".antes-da-curva")
        open(arq, "wb").write(depois); print("gravado")
