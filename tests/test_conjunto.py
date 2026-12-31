"""Roda ritmo.json e cenas/passagem.json juntos, ligados pelo cenas/ligar-passagem.json, no mesmo relógio.
Uso: python3 tests/test_conjunto.py
Os outros testes simulam cada grafo sozinho, com o outro lado imaginado. Aqui os dois são os arquivos de verdade.
O comportamento de cada entidade continua sendo uma SUPOSIÇÃO: prova a lógica, não o jogo."""
import copy, json, random, unittest
from pathlib import Path

import test_cenas, test_ritmo

LIGAR = json.loads((Path(__file__).resolve().parent.parent / "mods/false-contact/cenas/ligar-passagem.json").read_text("utf-8"))


def ligado(grafo, peso=None):
    """O grafo com as mudanças do ligar-passagem.json; peso troca só o da cena, para ela sair mais vezes."""
    g = copy.deepcopy(grafo); nos = {e.get("name"): e for e in g["entities"]}
    for m in LIGAR["steps"][0]["arguments"]["changes"]:
        if m["composite"] == g["path"]: nos[m["entity"]]["parameters"].update(m["parameters"])
    if peso and "FC_Sorteio" in nos: nos["FC_Sorteio"]["parameters"]["Weighting_06"] = peso
    return g


class Cena(test_cenas.Sim):
    def __init__(self, ritmo, links, **k):
        super().__init__(ligado(test_cenas.PASSAGEM), **k); self.ritmo, self.links = ritmo, links

    def chama(self, ent, m):
        super().chama(ent, m)
        if ("FA_Passagem", ent) in self.links: self.ritmo.sai(self.links["FA_Passagem", ent], self.links["FA_Passagem", ent])
        # Pior caso: o vigia geral conta o falso Alien como ameaça
        if ent == "FA_Alien" and m == "spawn_npc" and self.vivo and self.ritmo.est["vigia"]: self.ritmo.sai("FC_Vigia", "Aware")


class Conjunto(test_ritmo.Sim):
    def __init__(self, semente=0, rearme="reinicia", peso=None, sem_link=None, **cena):
        super().__init__(semente, rearme, ligado(test_ritmo.GRAFO, peso))
        self.links = {(l["from"], l["param"]): l["to_param"] for l in LIGAR["steps"][1]["arguments"]["links"] if l["param"] != sem_link}
        self.cena = Cena(self, self.links, semente=semente, **cena)

    def chama(self, ent, m):
        if ent not in ("Cena", "Cena_Cancelar", "Cena_Desarmar"):
            if self.tipo[ent] == "MotionTrackerPing" and m == "start_ping" and self.cena.vivo: self.log.append((self.t, "sobreposto"))
            return super().chama(ent, m)
        alvo = self.links.get(("FC_Contato_Falso", ent))
        if alvo:
            if ent == "Cena": self.log.append((self.t, "cena", self.perigo()))
            self.cena.t = self.t; self.cena.sai(alvo, alvo)

    def ate(self, t):
        while True:
            a = min(self.est["timers"])[0] if self.est["timers"] else t + 1; b = self.cena.fila[0][0] if self.cena.fila else t + 1
            if min(a, b) > t: break
            if a <= b: self.cena.t = a; super().ate(a)
            else: self.t = b; self.cena.anda(b - self.cena.t)
        self.t = self.cena.t = t

    def recarrega(self, salvo, modo):
        super().recarrega(salvo, modo)
        self.cena.t = self.t; self.cena.sai("FA_Restaurado", "restored")

    def fim_cena(self): pass  # quem avisa aqui é a cena de verdade


CENAS = [dict(corrida=c, nasce=n, avisa_sumico=a) for c in ("succeeded", "failed", None) for n in (True, False) for a in (True, False)]


class Juntos(unittest.TestCase):
    def test_cena_sorteada_corre_e_devolve_o_ritmo(self):
        for k in CENAS:
            for olha in (True, False):
                with self.subTest(olha=olha, **k):
                    s = Conjunto(1, **k); s.est["trava"]["FC_Trava"] = True; s.sai("FC_Sorteio", "Random_6"); s.ate(1)
                    if olha: s.cena.olha()
                    s.ate(1.2); self.assertEqual(s.cena.vivo, olha and k["nasce"], "a cena se cancelou, ou nasceu sem o olhar")
                    self.assertFalse(s.perigo()); s.ate(200)
                    self.assertFalse(s.cena.vivo); self.assertFalse(s.est["trava"]["FC_Trava"]); self.assertTrue(s.est["vigia"])

    def test_cacada_deixa_terminar_mas_nao_deixa_comecar(self):
        for correndo in (True, False):
            s = Conjunto(1); s.est["trava"]["FC_Trava"] = True; s.sai("FC_Sorteio", "Random_6"); s.ate(1)
            if correndo: s.cena.olha(); s.ate(1.5)
            s.sai("FC_Vigia_Alien", "Attack_set"); s.cena.olha(); s.ate(1.7); self.assertEqual(s.cena.vivo, correndo)
            s.ate(200); self.assertFalse(s.cena.vivo); self.assertFalse(s.est["trava"]["FC_Trava"]); self.assertTrue(s.est["vigia"])

    def test_a_cena_nao_comeca_sozinha(self):
        zona = next(e for e in ligado(test_cenas.PASSAGEM)["entities"] if e["ref"] == "FA_Zona")
        self.assertFalse(zona["parameters"]["enable_on_reset"])

    def roda(self, i, rearme="reinicia", modo=(), **k):
        s = Conjunto(i, rearme, peso=.5, **k); r = random.Random(i + 1); salvo = (0.0, copy.deepcopy(s.est))
        for _ in range(60):
            s.ate(s.t + r.choice([.1, 1, 3, 5, 15, 40, 100])); a = r.random()
            if a < .45: s.entra()
            elif a < .65: s.cena.olha()
            elif a < .72: s.sai("FC_Vigia_Alien", r.choice(["Attack_set", "Backstage_set"]))
            elif a < .86: salvo = (s.t, copy.deepcopy(s.est))
            elif a < .93: s.recarrega(salvo, modo)
            else: s.sai("Cancelar", "Cancelar")
        s.sai("FC_Vigia_Alien", "Backstage_set"); s.ate(s.t + 200); return s

    def test_sequencias_ao_acaso(self):
        cenas = nasceu = 0
        for i in range(1200):
            k = CENAS[i % len(CENAS)]; modo = test_ritmo.MODOS[i // 12 % 4]; rearme = ("reinicia", "paralelo")[i // 48 % 2]
            with self.subTest(semente=i, modo=modo, rearme=rearme, **k):
                s = self.roda(i, rearme, modo, **k); nomes = [x[1] for x in s.log]
                self.assertFalse(s.est["ping"], "ping preso"); self.assertFalse(s.cena.vivo, "falso Alien solto")
                self.assertFalse(s.est["trava"].get("FC_Trava"), "trava morta"); self.assertTrue(s.est["vigia"], "vigia desligado")
                self.assertNotIn("sobreposto", nomes); cenas += nomes.count("cena"); nasceu += s.cena.conta("nasce")
        self.assertGreater(cenas, 1000); self.assertGreater(nasceu, 100)  # o teste exercita mesmo a cena

    def test_sem_o_terminou_a_trava_morre(self):
        """Confere que a simulação enxerga o link que falta."""
        self.assertTrue(any(self.roda(i, sem_link="Terminou").est["trava"].get("FC_Trava") for i in range(40)))


if __name__ == "__main__": unittest.main()
