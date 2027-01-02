"""Confere todo nó, pino, parâmetro e enum dos grafos na tabela de entidades do CathodeLib.
Uso: git clone --depth 1 https://github.com/OpenCAGE/CathodeLib
     CATHODELIB=<pasta do clone> python3 tests/test_pinos.py
Sem CATHODELIB, só roda o que não depende da tabela. Prova que os nomes existem, não o que o jogo faz com eles."""
import gzip, hashlib, json, os, struct, unittest
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent / "mods/false-contact"
GRAFOS = {f.relative_to(MOD).as_posix(): json.loads(f.read_text("utf-8")) for f in [MOD / "ritmo.json", MOD / "cenas/passagem.json"]}
# Cenas do laboratório: só os nomes são conferidos, porque ainda não entram no ritmo nem no audio/cenas.json
LAB = {f"cenas/{n}.json": json.loads((MOD / f"cenas/{n}.json").read_text("utf-8")) for n in ("observador", "surpresa-ponto", "surpresa", "duvida", "perseguicao")}
LAB |= {p["path"]: p for p in json.loads((MOD / "ambientes/fc_teste.json").read_text("utf-8"))["pecas"]}
TODOS = {**GRAFOS, **LAB}
LIGAR = json.loads((MOD / "cenas/ligar-passagem.json").read_text("utf-8"))
CENAS = json.loads((MOD / "audio/cenas.json").read_text("utf-8"))
INFO = Path(os.environ["CATHODELIB"]) / "CathodeLib/Resources/info.dat" if os.environ.get("CATHODELIB") else None

REFERENCIA, EVENTO, SAIDA, METODO, AVISO = 1, 2, 16, 128, 256  # ParameterVariant
SEM_VALOR = {REFERENCIA, METODO, AVISO}
TAMANHO = {2524318704: 1, 3878011271: 4, 4252267228: 4, 3221177144: 12, 2466820086: 4}  # DataType: bool, int, float, vetor, recurso
BOOL, INT, FLOAT, VETOR = 2524318704, 3878011271, 4252267228, 3221177144
TEXTO, ENUM, ENUM_TEXTO = {952963460, 3235614061}, 2355275711, 0xFFFFFFFF


def guid(nome):  # ShortGuidUtils.HashToShortGuid
    h = hashlib.sha1(nome.encode()).digest(); a = b"".join(h[i:i + 4][::-1] for i in range(0, 16, 4))
    return struct.unpack("<I", hashlib.sha1(a.hex().upper().encode()).digest()[:4])[0]


class Leitor:
    def __init__(self, dados, pos=0): self.d, self.p = dados, pos
    def u(self): v = struct.unpack_from("<I", self.d, self.p)[0]; self.p += 4; return v
    def s(self):
        n = k = 0
        while True:
            c = self.d[self.p]; self.p += 1; n |= (c & 127) << k; k += 7
            if c < 128: break
        self.p += n; return self.d[self.p - n:self.p].decode("utf-8", "replace")


class Tabela:
    """Formato em CustomTable.cs e CommandsUtils.ReadAllParameters."""

    def __init__(self, arquivo):
        d = gzip.decompress(arquivo.read_bytes()); n = struct.unpack_from("<I", d, 1)[0]
        inicio = struct.unpack_from(f"<{n}i", d, 5)
        r = Leitor(d, inicio[9] + 1); tam = r.u(); self.c = d[r.p:r.p + tam]  # CATHODE_ENTITY_INFO
        r = Leitor(self.c); self.base, self.onde = {}, {}
        for _ in range(r.u()):
            f = r.u(); self.base[f] = r.u(); self.onde[f] = [(r.u(), r.u()) for _ in range(r.u())]
        pos, quantos = r.u(), r.u(); r = Leitor(self.c, pos); self.avisos = {}
        for _ in range(quantos): m, a = r.u(), r.u(); self.avisos.setdefault(m, a)
        r = Leitor(d, inicio[10] + 1); self.enums = {}  # CATHODE_ENUM_INFO
        for _ in range(r.u()): g = r.u(); r.s(); self.enums[g] = [(r.s(), r.u())[0] for _ in range(r.u())]

    def pinos(self, funcao):
        """{id: [(variante, tipo, enum)]}, com o que vem das classes de base."""
        f, saida = guid(funcao), {}
        if f not in self.onde: raise KeyError(funcao)
        while f:
            for var, pos in self.onde.get(f, ()):
                r = Leitor(self.c, pos)
                for _ in range(r.u()):
                    g = r.u(); tipo = enum = None
                    if var not in SEM_VALOR:
                        tipo = r.u()
                        if var == EVENTO: pass
                        elif tipo in TEXTO: r.s()
                        elif tipo == ENUM_TEXTO: r.s(); r.s()
                        elif tipo == ENUM:
                            enum = r.u()
                            if enum != 0xFFFFFFFF: r.u()
                        else: r.p += TAMANHO.get(tipo, 0)
                    saida.setdefault(g, []).append((var, tipo, enum))
                    if var == AVISO and g in self.avisos: saida.setdefault(self.avisos[g], []).append((EVENTO, None, None))
            f = self.base.get(f)
        return saida


@unittest.skipUnless(INFO, "defina CATHODELIB com a pasta do clone do CathodeLib")
class NaTabela(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.t = Tabela(INFO)

    def test_a_leitura_da_tabela_faz_sentido(self):
        p = self.t.pinos("MotionTrackerPing")
        for n in ("FakePosition", "start_ping", "stop_ping", "started_ping"): self.assertIn(guid(n), p)
        self.assertNotIn(guid("pino_inventado"), p)
        with self.assertRaises(KeyError): self.t.pinos("EntidadeInventada")

    def test_parametros(self):
        def serve(v, tipo, enum):
            if tipo == BOOL: return isinstance(v, bool)
            if tipo == INT: return type(v) is int
            if tipo == FLOAT: return type(v) in (int, float)
            if tipo == VETOR: return isinstance(v, list) and len(v) == 3
            if tipo == ENUM: return v in self.t.enums.get(enum, ())
            return isinstance(v, str) and (tipo in TEXTO or tipo == ENUM_TEXTO)
        for nome, g in TODOS.items():
            for e in g["entities"]:
                if "function" not in e: continue
                pinos = self.t.pinos(e["function"])
                for k, v in e.get("parameters", {}).items():
                    with self.subTest(grafo=nome, no=e["ref"], parametro=k, valor=v):
                        self.assertTrue(any(serve(v, t, en) for _, t, en in pinos.get(guid(k), ())))

    def test_links(self):
        """Evento sai de um evento e entra em um método; dado sai de quem usa o valor e aponta para uma referência."""
        for nome, g in TODOS.items():
            tipo = {e["ref"]: e for e in g["entities"]}
            for l in g["links"]:
                with self.subTest(grafo=nome, link=l):
                    de, para = tipo[l["from"]], tipo[l["to"]]; evento = None
                    if "function" in de:
                        vs = {v for v, _, _ in self.t.pinos(de["function"]).get(guid(l["param"]), ())}
                        self.assertTrue(vs, "pino de origem não existe"); self.assertFalse(vs <= {METODO, AVISO, REFERENCIA}, "origem é um método")
                        # Um nome pode ser evento e valor ao mesmo tempo; aí o destino decide
                        evento = True if vs == {EVENTO} else False if EVENTO not in vs else None
                    if "function" in para:
                        vs = {v for v, _, _ in self.t.pinos(para["function"]).get(guid(l["to_param"]), ())}
                        self.assertTrue(vs, "pino de destino não existe")
                        if evento is not None: self.assertTrue(vs & ({METODO, AVISO} if evento else {REFERENCIA, SAIDA}), "evento ligado a dado, ou o contrário")

    def test_mudancas_do_ligar(self):
        for m in LIGAR["steps"][0]["arguments"]["changes"]:
            g = next(g for g in GRAFOS.values() if g["path"] == m["composite"]); e = next(e for e in g["entities"] if e.get("name") == m["entity"])
            for k in m["parameters"]: self.assertIn(guid(k), self.t.pinos(e["function"]))


class SemTabela(unittest.TestCase):
    def test_refs_e_variaveis(self):
        for nome, g in TODOS.items():
            refs = {e["ref"]: e for e in g["entities"]}; self.assertEqual(len(refs), len(g["entities"]), nome)
            self.assertEqual(len({json.dumps(l, sort_keys=True) for l in g["links"]}), len(g["links"]), "link repetido")
            for l in g["links"]:
                self.assertIn(l["from"], refs); self.assertIn(l["to"], refs)
                for lado, pino in (("from", "param"), ("to", "to_param")):
                    if "variable" in refs[l[lado]]: self.assertEqual(l[pino], refs[l[lado]]["variable"]["name"], l)

    def test_ligar_usa_os_pinos_de_cada_composite(self):
        pinos = {g["path"].split("\\")[-1]: {e["variable"]["name"]: e["variable"]["pin"] for e in g["entities"] if "variable" in e} for g in GRAFOS.values()}
        for l in LIGAR["steps"][1]["arguments"]["links"]:
            self.assertEqual((pinos[l["from"]][l["param"]], pinos[l["to"]][l["to_param"]]), ("target", "method"), l)

    def test_cada_cena_com_som_aponta_para_um_no_que_existe(self):
        com = [c for c in CENAS if "evento" in c]; self.assertTrue(com)
        self.assertEqual(len({c["evento"] for c in com}), len(com), "duas cenas no mesmo evento tocariam o mesmo som")
        for c in CENAS:
            self.assertEqual(len({"grafo", "entidade", "evento"} & set(c)) in (0, 3), True, c)
        usados = {(c["grafo"], c["entidade"]) for c in com}
        self.assertEqual(usados, {(n, e["ref"]) for n, g in GRAFOS.items() for e in g["entities"] if e.get("function") == "Sound"}, "Sound sem pasta, ou pasta sem Sound")


if __name__ == "__main__": unittest.main()
