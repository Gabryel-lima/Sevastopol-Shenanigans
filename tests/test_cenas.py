"""Simula mods/false-contact/cenas/*.json: em todo final possível o falso Alien some e a cena rearma.
Uso: python3 tests/test_cenas.py
O comportamento de cada entidade é uma SUPOSIÇÃO tirada dos nomes dos pinos.
Prova que a lógica é coerente, não que o jogo a execute assim, nem que o Alien não ataque."""
import copy, heapq, json, random, unittest
from collections import defaultdict
from pathlib import Path

PASSAGEM = json.loads((Path(__file__).resolve().parent.parent / "mods/false-contact/cenas/passagem.json").read_text("utf-8"))


class Sim:
    """corrida: 'succeeded', 'failed' ou None (o comando nunca termina). nasce: False se o Alien não aparecer."""

    def __init__(self, grafo=PASSAGEM, corrida="succeeded", nasce=True, avisa_sumico=True, semente=0):
        self.rng = random.Random(semente); self.t = 0.0; self.n = 0; self.fila = []; self.log = []
        self.corrida, self.nasce, self.avisa = corrida, nasce, avisa_sumico
        self.tipo = {e["ref"]: e.get("function") or ("Alien" if "composite" in e else "Pino") for e in grafo["entities"]}
        self.par = {e["ref"]: e.get("parameters", {}) for e in grafo["entities"]}
        self.saidas = defaultdict(list)
        for l in grafo["links"]: self.saidas[l["from"], l["param"]].append((l["to"], l["to_param"]))
        self.trava, self.timer = {}, {}
        self.olhando = False
        self.vivo, self.nasceu_antes, self.vida = False, False, 0

    def sai(self, ent, pino):
        alvos = list(self.saidas[ent, pino]); self.rng.shuffle(alvos)  # a ordem dos links não é garantida
        for a, p in alvos: self.chama(a, p)

    def agenda(self, dt, f):
        self.n += 1; heapq.heappush(self.fila, (self.t + dt, self.n, f))

    def chama(self, ent, m):
        T = self.tipo[ent]
        if T == "Pino": self.log.append((self.t, ent)); self.sai(ent, m)
        elif T == "LogicOnce":
            if m == "reset": self.trava[ent] = False
            elif not self.trava.get(ent): self.trava[ent] = True; self.sai(ent, "on_success")
        elif T == "TriggerDelay":
            self.timer[ent] = marca = object()  # disparar de novo reinicia; abort cancela
            if m == "trigger":
                self.agenda(self.par[ent]["Sec"], lambda: self.timer[ent] is marca and self.sai(ent, "delayed_trigger"))
        elif T == "Alien":
            if m == "spawn_npc" and self.nasce and not self.vivo:
                self.vivo = True; self.vida += 1; self.log.append((self.t, "nasce"))
                pino = "finished respawning" if self.nasceu_antes else "finished_spawning"
                self.nasceu_antes = True; self.agenda(0.1, lambda: self.vivo and self.sai(ent, pino))
            elif m == "despawn_npc" and self.vivo:
                self.vivo = False; self.log.append((self.t, "some"))
                if self.avisa: self.sai(ent, "despawned")
        elif T == "CMD_GoTo":
            assert self.vivo; self.log.append((self.t, "corre")); self.sai(ent, "command_started")
            vida = self.vida
            if self.corrida: self.agenda(3, lambda: self.vivo and self.vida == vida and self.sai(ent, self.corrida))
        elif T == "TriggerCameraViewCone": self.olhando = m == "start"
        else: self.log.append((self.t, ent + "." + m))

    def anda(self, dt):
        fim = self.t + dt
        while self.fila and self.fila[0][0] <= fim:
            self.t, _, f = heapq.heappop(self.fila); f()
        self.t = fim

    def olha(self):
        if self.olhando: self.sai("FA_Olhar", "enter")

    def conta(self, que): return sum(1 for x in self.log if x[1] == que)


class Passagem(unittest.TestCase):
    def test_links_ligam_nos_existentes(self):
        refs = {e["ref"] for e in PASSAGEM["entities"]}
        for l in PASSAGEM["links"]: self.assertTrue({l["from"], l["to"]} <= refs, l)

    def test_todo_final_some_e_rearma(self):
        for corrida in ("succeeded", "failed", None):
            for nasce in (True, False):
                for avisa in (True, False):
                    for semente in range(10):
                        with self.subTest(corrida=corrida, nasce=nasce, avisa=avisa, semente=semente):
                            s = Sim(corrida=corrida, nasce=nasce, avisa_sumico=avisa, semente=semente)
                            for vez in (1, 2):
                                s.sai("FA_Olhar", "enter"); s.anda(8.01); self.assertFalse(s.vivo)
                                s.anda(20); self.assertEqual(s.conta("Terminou"), vez)
                                self.assertEqual(s.conta("nasce"), vez if nasce else 0)
                                self.assertEqual(s.conta("corre"), vez if nasce else 0)

    def test_nao_dispara_duas_vezes(self):
        s = Sim()
        for _ in range(5): s.sai("FA_Olhar", "enter"); s.anda(1)
        self.assertEqual(s.conta("nasce"), 1)

    def test_checkpoint_e_cancelar_no_meio(self):
        for ent, pino in (("FA_Restaurado", "restored"), ("Cancelar", "Cancelar")):
            for quando in (0.05, 1, 2.9):
                with self.subTest(pino=pino, quando=quando):
                    s = Sim(); s.sai("FA_Olhar", "enter"); s.anda(quando); s.sai(ent, pino)
                    self.assertFalse(s.vivo); s.anda(20); s.sai("FA_Olhar", "enter"); s.anda(1); self.assertTrue(s.vivo)

    def test_disparar_aceito_sempre_termina(self):
        """O ritmo só volta com Terminou, que deve chegar menos de 20 s depois de Cancelar."""
        for corrida in ("succeeded", "failed", None):
            for nasce in (True, False):
                for avisa in (True, False):
                    for corte in (None, ("Cancelar", "Cancelar"), ("FA_Restaurado", "restored")):
                        for quando in (0.05, 1, 7.9, 12):
                            with self.subTest(corrida=corrida, nasce=nasce, avisa=avisa, corte=corte, quando=quando):
                                s = Sim(corrida=corrida, nasce=nasce, avisa_sumico=avisa)
                                s.sai("Disparar", "Disparar"); s.anda(quando)
                                if corte: s.log.clear(); s.sai(*corte); s.anda(19.9)
                                else: s.anda(40)
                                self.assertGreaterEqual(s.conta("Terminou"), 1); self.assertFalse(s.vivo)
                                s.log.clear(); s.anda(60); self.assertEqual(s.conta("Terminou"), 0)

    def test_armar(self):
        s = Sim(); s.sai("Armar", "Armar"); s.anda(9); self.assertEqual(s.conta("nasce"), 0)
        s.olha(); s.anda(30); self.assertEqual((s.conta("nasce"), s.conta("Terminou")), (1, 1))
        s = Sim(); s.sai("Armar", "Armar"); s.anda(10.1); self.assertEqual(s.conta("Terminou"), 1)
        s.olha(); s.anda(30); self.assertEqual((s.conta("nasce"), s.conta("Terminou")), (0, 1))
        for corte in (("Cancelar", "Cancelar"), ("FA_Restaurado", "restored")):
            s = Sim(); s.sai("Armar", "Armar"); s.anda(5); s.sai(*corte); s.olha(); s.anda(19.9)
            self.assertEqual((s.conta("nasce"), s.conta("Terminou")), (0, 1))

    def test_desarmar_so_impede_o_que_nao_comecou(self):
        s = Sim(); s.sai("Armar", "Armar"); s.anda(2); s.sai("Desarmar", "Desarmar"); s.olha(); s.anda(30)
        self.assertEqual((s.conta("nasce"), s.conta("Terminou")), (0, 1))
        s = Sim(); s.sai("Armar", "Armar"); s.olha(); s.anda(1); s.sai("Desarmar", "Desarmar"); self.assertTrue(s.vivo)
        s.anda(30); self.assertEqual((s.vivo, s.conta("Terminou")), (False, 1))

    def test_sem_o_limite_ele_ficaria_solto(self):
        g = copy.deepcopy(PASSAGEM); g["links"] = [l for l in g["links"] if l["from"] != "FA_Limite"]
        s = Sim(g, corrida=None); s.sai("FA_Olhar", "enter"); s.anda(60); self.assertTrue(s.vivo)

    def test_comando_domina_a_ia(self):
        p = {e["ref"]: e.get("parameters", {}) for e in PASSAGEM["entities"]}
        self.assertTrue(p["FA_Corre"]["override_all_ai"]); self.assertFalse(p["FA_Alien"]["spawn_on_reset"])


if __name__ == "__main__":
    unittest.main()
