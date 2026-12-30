"""Simula o grafo de mods/false-contact/ritmo.json e procura ping preso, sobreposição e trava morta.
Uso: python3 tests/test_ritmo.py          (testes)
     python3 tests/test_ritmo.py medir    (frequência de cada variação)
O comportamento de cada entidade aqui é uma SUPOSIÇÃO tirada dos nomes dos pinos.
Prova que a lógica é coerente, não que o jogo a execute assim."""
import copy, json, random, sys, unittest
from collections import Counter, defaultdict
from pathlib import Path

GRAFO = json.loads((Path(__file__).resolve().parent.parent / "mods/false-contact/ritmo.json").read_text("utf-8"))


class Sim:
    """rearme: 'reinicia' ou 'paralelo', o que um TriggerDelay faz se disparado de novo enquanto conta."""

    def __init__(self, semente=0, rearme="reinicia", grafo=GRAFO):
        self.rng = random.Random(semente); self.rearme = rearme; self.t = 0.0; self.n = 0
        self.tipo = {e["ref"]: e.get("function") for e in grafo["entities"]}
        self.par = {e["ref"]: e.get("parameters", {}) for e in grafo["entities"]}
        self.saidas = defaultdict(list)
        for l in grafo["links"]: self.saidas[l["from"], l["param"]].append((l["to"], l["to_param"]))
        self.est = {"trava": {}, "zona": True, "perigo": False, "ultimo": None, "timers": [], "ping": False, "sons": []}
        self.log = []

    def sai(self, ent, pino):
        alvos = list(self.saidas[ent, pino]); self.rng.shuffle(alvos)  # a ordem dos links não é garantida
        for a, p in alvos: self.chama(a, p)

    def chama(self, ent, m):
        T, e = self.tipo[ent], self.est
        if T == "LogicGate": self.sai(ent, "on_allowed" if e["perigo"] else "on_disallowed")
        elif T == "LogicOnce":
            if m == "reset": e["trava"][ent] = False
            elif e["trava"].get(ent): self.sai(ent, "on_failure")
            else: e["trava"][ent] = True; self.sai(ent, "on_success")
        elif T == "TriggerWeightedRandom":
            p = [(i, self.par[ent].get(f"Weighting_{i:02}", 0)) for i in range(1, 11)]
            # Medido no jogo: tudo a partir do primeiro peso zero é ignorado (regra deduzida, ver RITMO.md)
            p = p[:next((n for n, x in enumerate(p) if not x[1]), 10)]
            if not self.par[ent]["allow_same_pin_in_succession"]: p = [x for x in p if x[0] != e["ultimo"]]
            if not p: return  # nenhuma saída: a trava fica fechada
            e["ultimo"] = self.rng.choices([x[0] for x in p], [x[1] for x in p])[0]
            self.log.append((self.t, "sorteio", e["ultimo"])); self.sai(ent, f"Random_{e['ultimo']}")
        elif T == "TriggerDelay":
            if m == "abort": e["timers"] = [x for x in e["timers"] if x[2] != ent]
            else:
                if self.rearme == "reinicia": e["timers"] = [x for x in e["timers"] if x[2] != ent]
                self.n += 1; e["timers"].append((self.t + self.par[ent]["Sec"], self.n, ent)); self.sai(ent, "triggered")
        elif T == "MotionTrackerPing":
            if m == "start_ping":
                self.log.append((self.t, "sobreposto" if e["ping"] else "ping", e["perigo"])); e["ping"] = True
                self.sai(ent, "started_ping")
            else: e["ping"] = False; self.sai(ent, "stopped_ping")
        elif T == "Sound":
            if m == "start": self.log.append((self.t, ent, e["perigo"]))
        elif T == "PlayerTriggerBox": e["zona"] = m == "enable"
        elif T == "VariableBool":
            e["perigo"] = m == "set_true"; self.sai(ent, "set_to_true" if e["perigo"] else "set_to_false")
        else: raise AssertionError(f"{ent}.{m} não modelado")

    def ate(self, t):
        while self.est["timers"] and min(self.est["timers"])[0] <= t:
            x = min(self.est["timers"]); self.est["timers"].remove(x); self.t = x[0]; self.sai(x[2], "delayed_trigger")
        self.t = t

    def entra(self):
        if self.est["zona"]: self.sai("FC_Zona", "on_entered")

    def recarrega(self, salvo, modo):
        """O que o checkpoint devolve é desconhecido, então testa os quatro casos."""
        ping = self.est["ping"]; t0, est = copy.deepcopy(salvo)
        est["timers"] = [] if "sem_timers" in modo else [(a - t0 + self.t, b, c) for a, b, c in est["timers"]]
        if "ping_orfao" in modo: est["ping"] = ping or est["ping"]
        self.est = est; self.sai("FC_Restaurado", "restored")


MODOS = [(), ("sem_timers",), ("ping_orfao",), ("sem_timers", "ping_orfao")]


def sem(grafo, ent):
    g = copy.deepcopy(grafo); g["links"] = [l for l in g["links"] if l["from"] != ent]; return g


def fuzz(semente, rearme, modo, grafo=GRAFO):
    s = Sim(semente, rearme, grafo); r = random.Random(semente + 1); salvo = (0.0, copy.deepcopy(s.est))
    for _ in range(60):
        s.ate(s.t + r.choice([.1, 1, 3, 5, 15, 40, 100]))
        a = r.random()
        if a < .55: s.entra()
        elif a < .70: s.sai("FC_Vigia", r.choice(["Suspicious", "Aware", "Unaware"]))
        elif a < .85: salvo = (s.t, copy.deepcopy(s.est))
        else: s.recarrega(salvo, modo)
    s.sai("FC_Vigia", "Unaware"); s.ate(s.t + 200)
    return s


class Ritmo(unittest.TestCase):
    def test_grafo_bem_formado(self):
        refs = {e["ref"] for e in GRAFO["entities"]}
        self.assertEqual(len(refs), len(GRAFO["entities"]))
        for l in GRAFO["links"]: self.assertLessEqual({l["from"], l["to"]}, refs)
        usados = {l["param"] for l in GRAFO["links"] if l["from"] == "FC_Sorteio"}
        pesos = {f"Random_{int(k[-2:])}" for k, v in Sim().par["FC_Sorteio"].items() if k.startswith("Weighting") and v}
        self.assertEqual(usados, pesos, "saída com peso e sem link deixaria a trava fechada para sempre")
        self.assertEqual(pesos, {f"Random_{i + 1}" for i in range(len(pesos))}, "peso zero no meio corta as saídas seguintes")

    def test_versao_de_teste(self):
        """Isolar a saída 3: com zeros a trava morre, como no jogo; com 0,0001 funciona."""
        for outros, vivo in ((0, False), (0.0001, True)):
            s = Sim(1); s.par["FC_Espera"] = {"Sec": 5}
            s.par["FC_Sorteio"] = dict({f"Weighting_0{i}": outros for i in (1, 2, 4, 5)}, Weighting_03=1, allow_same_pin_in_succession=True)
            for _ in range(3): s.entra(); s.ate(s.t + 30)
            self.assertEqual([x[2] for x in s.log if x[1] == "sorteio"], [3, 3, 3] if vivo else [])
            self.assertEqual(bool(s.est["trava"]["FC_Trava"]), not vivo)

    def test_nunca_prende_nem_sobrepoe(self):
        for rearme in ("reinicia", "paralelo"):
            for modo in MODOS:
                for i in range(1500):
                    with self.subTest(rearme=rearme, modo=modo, semente=i):
                        s = fuzz(i, rearme, modo)
                        self.assertFalse(s.est["ping"], "ping preso")
                        self.assertFalse(s.est["trava"].get("FC_Trava"), "trava morta")
                        self.assertTrue(s.est["zona"], "zona desligada")
                        self.assertNotIn("sobreposto", [x[1] for x in s.log])
                        self.assertFalse([x for x in s.log if x[1] in ("ping", "FC_Som_Plausivel", "FC_Som_Absurdo") and x[2]],
                                         "contato ou som durante perigo")

    def test_sem_limpeza_o_ping_prende(self):
        """Confere que a simulação enxerga o defeito que a limpeza corrige."""
        g = sem(GRAFO, "FC_Restaurado")
        self.assertTrue(any(fuzz(i, "reinicia", ("sem_timers", "ping_orfao"), g).est["ping"] for i in range(400)))

    def test_reentrar_na_espera_nao_dispara(self):
        s = Sim(3); s.entra(); n = len(s.log)
        for _ in range(20): s.ate(s.t + 4); s.entra()
        self.assertEqual(len(s.log), n)


def medir(n=20000):
    s = Sim(1); s.par["FC_Espera"] = {"Sec": 1}
    for _ in range(n): s.entra(); s.ate(s.t + 30)
    c = Counter(x[2] for x in s.log if x[1] == "sorteio"); seq = [x[2] <= 2 for x in s.log if x[1] == "sorteio"]
    print({k: f"{v / n:.0%}" for k, v in sorted(c.items())})
    print(f"nada: {sum(seq) / n:.0%}; nada depois de nada: {sum(a and b for a, b in zip(seq, seq[1:])) / sum(seq):.0%}")


if __name__ == "__main__":
    if sys.argv[1:] == ["medir"]: medir()
    else: unittest.main()
