"""Simula o grafo de mods/false-contact/ritmo.json e procura ping preso, sobreposição e trava morta.
Uso: python3 tests/test_ritmo.py          (testes)
     python3 tests/test_ritmo.py medir    (frequência de cada variação)
O comportamento de cada entidade aqui é uma SUPOSIÇÃO tirada dos nomes dos pinos.
Prova que a lógica é coerente, não que o jogo a execute assim."""
import copy, itertools, json, random, sys, unittest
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
        self.est = {"trava": {}, "zona": True, "olhar": False, "bool": {}, "vigia": True, "cena": False, "ultimo": None, "timers": [], "ping": False, "sons": []}
        self.log = []

    def sai(self, ent, pino):
        alvos = list(self.saidas[ent, pino]); self.rng.shuffle(alvos)  # a ordem dos links não é garantida
        for a, p in alvos: self.chama(a, p)

    def chama(self, ent, m):
        T, e = self.tipo[ent], self.est
        if ent == "Cena":  # FA_Passagem.Armar: até 10 s esperando o olhar, mais até 8 s de Alien
            self.log.append((self.t, "cena", self.perigo())); e["cena"] = True; self.agenda("cena_fim", self.rng.uniform(2, 18))
            if e["vigia"]: self.sai("FC_Vigia", "Aware")  # pior caso: o falso Alien conta como ameaça
        elif ent == "Cena_Desarmar": pass  # só impede a cena que ainda não começou; ver test_conjunto.py
        elif ent == "Cena_Cancelar":
            self.fim_cena()  # avisa mesmo sem cena em andamento
        elif ent == "FC_Vigia":
            e["vigia"] = m == "apply_start"
            if not e["vigia"]: self.sai(ent, "stop_applied")
        elif T == "LogicGate":
            nome = self.saidas[ent, "allow"][0][0]; self.sai(ent, "on_allowed" if e["bool"].get(nome) else "on_disallowed")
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
                self.log.append((self.t, "sobreposto" if e["ping"] or e["cena"] else "ping", self.perigo())); e["ping"] = True
                self.sai(ent, "started_ping")
            else: e["ping"] = False; self.sai(ent, "stopped_ping")
        elif T == "Sound":
            if m == "start": self.log.append((self.t, ent, self.perigo()))
        elif T == "PlayerTriggerBox": e["zona"] = m == "enable"
        elif T == "TriggerCameraViewCone": e["olhar"] = m == "start"
        elif T == "VariableBool":
            e["bool"][ent] = m == "set_true"; self.sai(ent, "set_to_true" if e["bool"][ent] else "set_to_false")
        else: raise AssertionError(f"{ent}.{m} não modelado")

    def perigo(self): return any(self.est["bool"].values())

    def agenda(self, nome, seg): self.n += 1; self.est["timers"].append((self.t + seg, self.n, nome))

    def sem_cena(self): self.est["cena"] = False; self.est["timers"] = [x for x in self.est["timers"] if x[2] not in ("cena_fim", "cena_aviso")]

    def fim_cena(self): self.sem_cena(); self.agenda("cena_aviso", self.rng.uniform(10, 18))

    def ate(self, t):
        while self.est["timers"] and min(self.est["timers"])[0] <= t:
            x = min(self.est["timers"]); self.est["timers"].remove(x); self.t = x[0]
            if x[2] == "cena_fim": self.fim_cena()
            elif x[2] == "cena_aviso": self.sai("Cena_Terminou", "Cena_Terminou")
            else: self.sai(x[2], "delayed_trigger")
        self.t = t

    def entra(self, olha=True):
        if self.est["zona"]: self.sai("FC_Zona", "on_entered")
        if olha: self.olha()

    def olha(self):
        if self.est["olhar"]: self.sai("FC_Olhar", "enter")

    def recarrega(self, salvo, modo):
        """O que o checkpoint devolve é desconhecido, então testa os quatro casos."""
        ping = self.est["ping"]; t0, est = copy.deepcopy(salvo)
        est["timers"] = [] if "sem_timers" in modo else [(a - t0 + self.t, b, c) for a, b, c in est["timers"]]
        if "ping_orfao" in modo: est["ping"] = ping or est["ping"]
        self.est = est; self.fim_cena()  # a cena tem limpeza própria e sempre avisa depois de restaurar
        self.sai("FC_Restaurado", "restored")


MODOS = [(), ("sem_timers",), ("ping_orfao",), ("sem_timers", "ping_orfao")]


def sem(grafo, ent):
    g = copy.deepcopy(grafo); g["links"] = [l for l in g["links"] if l["from"] != ent]; return g


def com_cena():
    g = copy.deepcopy(GRAFO); next(e for e in g["entities"] if e["ref"] == "FC_Sorteio")["parameters"]["Weighting_06"] = .3; return g


def fuzz(semente, rearme, modo, grafo=GRAFO):
    s = Sim(semente, rearme, grafo); r = random.Random(semente + 1); salvo = (0.0, copy.deepcopy(s.est))
    for _ in range(60):
        s.ate(s.t + r.choice([.1, 1, 3, 5, 15, 40, 100]))
        a = r.random()
        if a < .45: s.entra()
        elif a < .50: s.entra(olha=False)
        elif a < .55: s.olha()
        elif a < .63:
            if s.est["vigia"]: s.sai("FC_Vigia", r.choice(["Suspicious", "Aware", "Unaware"]))
        elif a < .70: s.sai("FC_Vigia_Alien", r.choice(["Attack_set", "Search_set", "Backstage_set"]))
        elif a < .85: salvo = (s.t, copy.deepcopy(s.est))
        else: s.recarrega(salvo, modo)
    s.sai("FC_Vigia", "Unaware"); s.sai("FC_Vigia_Alien", "Backstage_set"); s.ate(s.t + 200)
    return s


class Ritmo(unittest.TestCase):
    def test_grafo_bem_formado(self):
        refs = {e["ref"] for e in GRAFO["entities"]}
        self.assertEqual(len(refs), len(GRAFO["entities"]))
        for l in GRAFO["links"]: self.assertLessEqual({l["from"], l["to"]}, refs)
        usados = {l["param"] for l in GRAFO["links"] if l["from"] == "FC_Sorteio"}
        pesos = {f"Random_{int(k[-2:])}" for k, v in Sim().par["FC_Sorteio"].items() if k.startswith("Weighting") and v}
        self.assertGreaterEqual(usados, pesos, "saída com peso e sem link deixaria a trava fechada para sempre")
        self.assertEqual(pesos, {f"Random_{i + 1}" for i in range(len(pesos))}, "peso zero no meio corta as saídas seguintes")

    def test_versao_de_teste(self):
        """Isolar a saída 3: com zeros a trava morre, como no jogo; com 0,0001 funciona."""
        for outros, vivo in ((0, False), (0.0001, True)):
            s = Sim(1); s.par["FC_Espera"] = {"Sec": 5}
            s.par["FC_Sorteio"] = dict({f"Weighting_0{i}": outros for i in (1, 2, 4, 5)}, Weighting_03=1, allow_same_pin_in_succession=True)
            for _ in range(3): s.entra(); s.ate(s.t + 30)
            self.assertEqual([x[2] for x in s.log if x[1] == "sorteio"], [3, 3, 3] if vivo else [])
            self.assertEqual(bool(s.est["trava"]["FC_Trava"]), not vivo)

    def test_perigo_nao_apaga_o_contato_mas_impede_outro(self):
        for vigia, pino, fim in (("FC_Vigia_Alien", "Attack_set", "Backstage_set"), ("FC_Vigia", "Aware", "Unaware")):
            s = Sim(1); s.est["trava"]["FC_Trava"] = True; s.sai("FC_Sorteio", "Random_3"); s.ate(1); self.assertTrue(s.est["ping"])
            s.sai(vigia, pino); s.ate(5.9); self.assertTrue(s.est["ping"], "o ponto que sobra entregaria o verdadeiro")
            s.ate(6.1); self.assertFalse(s.est["ping"]); s.ate(100); n = len(s.log); s.entra(); self.assertEqual(len(s.log), n, "começou durante a caçada")
            s.sai(vigia, fim); s.entra(); self.assertGreater(len(s.log), n)

    def test_nada_corta_a_cena_em_andamento(self):
        for real in (False, True):
            s = Sim(1); s.est["trava"]["FC_Trava"] = True; s.sai("FC_Sorteio", "Random_6"); s.ate(1)
            if real: s.sai("FC_Vigia_Alien", "Attack_set")
            self.assertTrue(s.est["cena"])
            s.ate(200); self.assertFalse(s.est["trava"]["FC_Trava"]); self.assertTrue(s.est["vigia"])

    def test_nunca_prende_nem_sobrepoe(self):
        for grafo, rearme, modo in itertools.product((GRAFO, com_cena()), ("reinicia", "paralelo"), MODOS):
            for i in range(600):
                with self.subTest(rearme=rearme, modo=modo, semente=i, cena=grafo is not GRAFO):
                    s = fuzz(i, rearme, modo, grafo)
                    self.assertFalse(s.est["ping"], "ping preso")
                    self.assertFalse(s.est["trava"].get("FC_Trava"), "trava morta")
                    self.assertTrue(s.est["zona"], "zona desligada")
                    self.assertNotIn("sobreposto", [x[1] for x in s.log])
                    self.assertFalse([x for x in s.log if x[1] in ("ping", "cena", "FC_Som_Plausivel") and x[2]],
                                     "contato novo durante perigo")

    def test_sem_limpeza_o_ping_prende(self):
        """Confere que a simulação enxerga o defeito que a limpeza corrige."""
        g = sem(GRAFO, "FC_Restaurado")
        self.assertTrue(any(fuzz(i, "reinicia", ("sem_timers", "ping_orfao"), g).est["ping"] for i in range(400)))

    def test_so_dispara_na_zona_e_olhando(self):
        sorteou = lambda s: any(x[1] == "sorteio" for x in s.log)
        s = Sim(3); s.olha(); self.assertFalse(sorteou(s), "olhou de fora da zona")
        s.entra(olha=False); self.assertFalse(sorteou(s), "entrou de costas")
        s.sai("FC_Zona", "on_exited"); s.olha(); self.assertFalse(sorteou(s), "olhou depois de sair")
        s.entra(olha=False); s.sai("Cancelar", "Cancelar"); s.olha(); self.assertFalse(sorteou(s), "a limpeza não desligou o olhar")
        s.ate(30); s.entra(); self.assertTrue(sorteou(s))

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
