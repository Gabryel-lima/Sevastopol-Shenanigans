"""Testes do audio.ps1 em Linux/macOS, com ffmpeg de verdade.
Uso: PWSH=/caminho/pwsh python3 tests/test_audio.py
Não prova compatibilidade com o PowerShell 5.1."""
import array, json, math, os, shutil, subprocess, tempfile, unittest, wave
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PWSH = os.environ.get("PWSH", "pwsh")

class Audio(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.t)
        self.mod = self.t / "com espaço/mods/false-contact"; self.mod.mkdir(parents=True)
        self.root = self.t / "com espaço"
        shutil.copy(REPO / "audio.ps1", self.root); (self.mod / "mod.json").write_text("{}")
        self.src = self.mod / "audio/originais"; self.src.mkdir(parents=True); self.out = self.mod / "audio/prontos"
    def tone(self, name, expr="0.1*sin(880*PI*t)", d=1, layout="stereo", *extra):
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"aevalsrc='{expr}':d={d}:s=44100:c=mono",
                        "-af", f"aformat=channel_layouts={layout}", *extra, str(self.src / name)], check=True)
    def run_audio(self, ok=True, *a):
        r = subprocess.run([PWSH, "-NoProfile", "-File", str(self.root / "audio.ps1"), *a], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr); return r.stdout
    def read(self, name):
        raw = (self.out / name).read_bytes(); self.assertEqual(raw[36:40], b"data")
        with wave.open(str(self.out / name)) as w:
            self.assertEqual((w.getnchannels(), w.getframerate(), w.getsampwidth(), w.getcomptype()), (1, 48000, 2, "NONE"))
            return array.array("h", w.readframes(w.getnframes()))

    def test_empty_folder_creates_and_explains(self):
        shutil.rmtree(self.mod / "audio"); self.assertIn("Coloque cada som", self.run_audio()); self.assertTrue(self.src.is_dir())
    def test_formats_and_names(self):
        for n in ("Risada do Zé (1).mp3", "fc_grito.ogg", "é[x] & 100%.flac"): self.tone(n)
        before = {f.name: f.read_bytes() for f in self.src.iterdir()}
        self.run_audio()
        self.assertEqual({f.name for f in self.out.iterdir()}, {"FC_RISADA_DO_ZE_1.wav", "FC_GRITO.wav", "FC_E_X_100.wav"})
        for f in self.out.iterdir(): self.read(f.name)
        self.assertEqual(before, {f.name: f.read_bytes() for f in self.src.iterdir()})
    def test_scenes(self):
        shutil.copy(REPO / "mods/false-contact/audio/cenas.json", self.mod / "audio")
        self.run_audio(); self.assertTrue((self.src / "falso-ataque/fuga").is_dir()); self.assertTrue((self.src / "duto").is_dir())
        (self.src / "Outra Cena").mkdir()
        for n in ("falso-ataque/fuga/risada.wav", "duto/risada.wav", "Outra Cena/a.wav", "solto.wav"): self.tone(n)
        o = self.run_audio()
        self.assertEqual({f.relative_to(self.out).as_posix() for f in self.out.rglob("*.wav")}, {
            "falso-ataque/fuga/FC_FALSO_ATAQUE_FUGA_RISADA.wav", "duto/FC_DUTO_RISADA.wav", "Outra Cena/FC_OUTRA_CENA_A.wav", "FC_SOLTO.wav"})
        self.assertEqual(o.count("Fora das cenas"), 2)
        vazias = o.split("Cenas ainda sem som:")[1].splitlines()[0]; self.assertIn("elevador", vazias); self.assertNotIn("duto", vazias)
        (self.src / "duto/risada.wav").unlink(); self.assertIn("FC_DUTO_RISADA.wav é de um original", self.run_audio())
    def test_scene_duration_warning(self):
        shutil.copy(REPO / "mods/false-contact/audio/cenas.json", self.mod / "audio"); self.run_audio()
        self.tone("falso-ataque/bote/a.wav", d=4); self.tone("falso-ataque/fuga/a.wav", d=4)
        o = self.run_audio(); self.assertEqual(o.count("Longo:"), 1); self.assertIn("a@0-2.wav", o)
    def test_swap_list(self):
        shutil.copy(REPO / "mods/false-contact/audio/cenas.json", self.mod / "audio")
        self.assertIn("radar/absurdo (até 3.5 s): ", self.run_audio())
        swaps = lambda: json.loads((self.out / "trocas.json").read_text("utf-8"))["trocas"]
        self.tone("radar/plausivel/batida.wav"); self.tone("radar/absurdo/a.wav"); self.tone("radar/absurdo/b.wav"); self.tone("duto/x.wav")
        o = self.run_audio(); self.assertIn("radar/absurdo: 2 sons", o); self.assertIn("duto: convertido, mas", o)
        [t] = swaps(); r = t["replace_sound"]; self.assertEqual((t["pasta"], t["entidade"]), ("radar/plausivel", "FC_Som_Plausivel"))
        self.assertTrue(Path(r["wav_path"]).is_file()); self.assertTrue(Path(r["wav_path"]).is_absolute())
        self.assertEqual({k: v for k, v in r.items() if k != "wav_path"}, {"event": "play_computer_android_comms_on_left", "variations": "all", "level_only": True})
        (self.src / "radar/absurdo/b.wav").rename(self.src / "radar/absurdo/_b.wav")
        self.assertIn("_b.wav: guardado", self.run_audio()); self.assertEqual([t["pasta"] for t in swaps()], ["radar/plausivel", "radar/absurdo"])
        for f in self.src.rglob("*.wav"): f.rename(f.with_name("_" + f.name.lstrip("_")))
        self.run_audio(); self.assertEqual(swaps(), [])
    def test_video(self):
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=d=1:s=64x64", "-f", "lavfi", "-i", "sine=d=1", str(self.src / "v.mp4")], check=True)
        self.run_audio(); self.assertTrue(self.read("FC_V.wav"))
    def test_cut_and_silence(self):
        self.tone("a@1-1.5.wav", d=3); self.tone("b.wav", "if(between(t,1,2),0.3*sin(880*PI*t),0)", 4)
        self.run_audio()
        self.assertAlmostEqual(len(self.read("FC_A.wav")) / 48000, 0.5, delta=0.02)
        self.assertAlmostEqual(len(self.read("FC_B.wav")) / 48000, 1.0, delta=0.05)
    def test_same_loudness_without_clipping(self):
        self.tone("baixo.wav", "0.01*sin(880*PI*t)", 2); self.tone("alto.wav", "0.9*sin(880*PI*t)", 2); self.tone("curto.wav", "0.01*sin(880*PI*t)", 0.2)
        self.run_audio()
        rms = lambda s: 20 * math.log10(math.sqrt(sum(x * x for x in s) / len(s)) / 32768)
        self.assertAlmostEqual(rms(self.read("FC_BAIXO.wav")), rms(self.read("FC_ALTO.wav")), delta=0.5)
        for n in ("BAIXO", "ALTO", "CURTO"): self.assertLess(max(map(abs, self.read(f"FC_{n}.wav"))), 32000)
        self.assertGreater(max(map(abs, self.read("FC_CURTO.wav"))), 20000)
    def test_bad_files_do_not_stop_the_good_ones(self):
        self.tone("bom.wav"); self.tone("mudo.wav", "0"); (self.src / "ruim.mp3").write_text("x"); (self.src / "nota.txt").write_text("x")
        self.tone("x@5-2.wav"); self.tone("igual.wav"); self.tone("igual.mp3")
        o = self.run_audio(False)
        self.assertEqual({f.name for f in self.out.iterdir()}, {"FC_BOM.wav", "FC_IGUAL.wav"})
        for s in ("mudo.wav: não há som", "ruim.mp3: o ffmpeg", "nota.txt: ignorado", "x@5-2.wav: o fim", "mesmo nome"): self.assertIn(s, o)
    def test_provisional_sounds_are_valid(self):
        files = list((REPO / "mods/false-contact/audio/provisorios").glob("*.wav")); self.assertTrue(files)
        self.out.mkdir()
        for f in files: shutil.copy(f, self.out); self.assertTrue(self.read(f.name))

if __name__ == "__main__": unittest.main()
