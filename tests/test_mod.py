"""Testes do mod.ps1 em Linux/macOS: jogo falso + OpenCAGE.MCP falso.
Uso: PWSH=/caminho/pwsh python3 tests/test_mod.py
Não prova compatibilidade com o OpenCAGE real nem com o PowerShell 5.1."""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PWSH = os.environ.get("PWSH", "pwsh")
FAKE = r'''#!%s
import json, os, sys, hashlib
D = os.path.dirname(os.path.abspath(__file__)); S = D + "/state.json"
st = json.load(open(S))
def ok(o): return {"content": [{"type": "text", "text": json.dumps(o)}], "isError": False}
def err(t): return {"content": [{"type": "text", "text": "[refused] " + t}], "isError": True}
def mods(a):
    act = a.get("action", "list"); M = st["mods"]
    st["log"].append(a)
    if act == "list": return ok({"total": len(M), "mods": M})
    if act == "import":
        p = json.load(open(a["path"])); M[:] = [m for m in M if m["id"] != p["id"]] + [dict(p, status="disabled")]
        return ok({"imported": p["id"]})
    if act == "apply":
        if a.get("dry_run"): return ok(dict({"dry_run": True, "conflicts": []}, **st.get("plan", {})))
        if st.get("fail_apply"): return err("Apply failed")
        for m in M: m["status"] = "active" if m["id"] in a["enabled"] else "disabled"
        return ok({"applied": a["enabled"]})
    if act == "remove":
        m = [m for m in M if m["id"] == a["id"]][0]
        if m["status"] != "disabled": return err("is enabled")
        M.remove(m); return ok({"removed": a["id"]})
    if act == "export":
        json.dump({"id": hashlib.md5(a["path"].encode()).hexdigest(), "name": a["name"], "author": a["author"], "version": a["version"]}, open(a["path"], "w"))
        return ok({"path": a["path"]})
for line in sys.stdin:
    r = json.loads(line)
    if "id" not in r: continue
    if r["method"] == "initialize": res = {"protocolVersion": "2025-06-18"}
    else:
        print(json.dumps({"jsonrpc": "2.0", "method": "notifications/progress", "params": {}}), flush=True)
        n, a = r["params"]["name"], r["params"]["arguments"]
        res = ok({"installs": [{"path": st["game"], "open_now": True}]}) if n == "game_directories" else mods(a)
        json.dump(st, open(S, "w"))
    print(json.dumps({"jsonrpc": "2.0", "id": r["id"], "result": res}), flush=True)
''' % sys.executable

class ModTests(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.t)
        self.repo = self.t / "repo com espaço"; self.repo.mkdir()
        [shutil.copy(REPO / f, self.repo) for f in ("mod.ps1", "Find-Game.ps1")]; shutil.copytree(REPO / "mods", self.repo / "mods")
        self.rel = self.repo / "mods/false-contact/releases"
        for f in self.rel.glob("*"): f.unlink()
        self.game = self.t / "Epic/AlienIsolation"; self.level = self.game / "DATA/ENV/PRODUCTION/HUB"
        (self.level / "WORLD").mkdir(parents=True)
        (self.level / "WORLD/COMMANDS.PAK").write_text("original")
        (self.game / "AI.exe").write_text("exe original"); (self.game / "EOSSDK-Win32-Shipping.dll").touch()
        home = self.t / "home"; self.saves = home / ".local/share/The Creative Assembly/Alien Isolation"
        self.saves.mkdir(parents=True); (self.saves / "s1.sav").write_text("save1")
        self.epic = self.t / "epic"  # CommonApplicationData é fixo em Linux: detecção Epic testada à parte
        self.cage = self.t / "OpenCAGE"; self.cage.mkdir()
        exe = self.cage / "OpenCAGE.MCP.exe"; exe.write_text(FAKE); exe.chmod(0o755)
        self.set(game=str(self.game), mods=[], log=[])
        self.env = dict(os.environ, HOME=str(home), DOTNET_SYSTEM_GLOBALIZATION_INVARIANT="1")
        for k in list(self.env):
            if k.startswith("XDG_"): del self.env[k]
        self.bk = self.t / "backups"
    def set(self, **k):
        f = self.cage / "state.json"; s = json.loads(f.read_text()) if f.exists() else {}
        s.update(k); f.write_text(json.dumps(s))
    def state(self): return json.loads((self.cage / "state.json").read_text())
    def run_mod(self, *a, ok=True, force=True, stdin=""):
        cmd = [PWSH, "-NoProfile", "-File", str(self.repo / "mod.ps1"), *a, "-BackupRoot", str(self.bk)] + (["-Force"] if force else [])
        r = subprocess.run(cmd, env=self.env, capture_output=True, text=True, input=stdin, timeout=60)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr); return r.stdout
    def first(self): return self.run_mod("status", "-GamePath", str(self.game), "-OpenCagePath", str(self.cage))
    def omp(self, v, name="False Contact"):
        (self.rel / f"false-contact-{v}.omp").write_text(json.dumps({"id": "id" + v, "name": name, "author": "Gabryel-lima", "version": v}))

    def test_status_remembers_path_and_warns(self):
        self.assertIn("EPIC_GAMES_STORE", self.first())
        (self.game / "OpenCAGE.RuntimeUtils.ini").write_text("[RuntimeUtils]\nDontWriteSaves=1\n")
        self.assertIn("LIGADO", self.run_mod("status"))
    def test_bad_path(self): self.run_mod("status", "-GamePath", str(self.t), ok=False)
    def test_update_replaces_version_keeps_other_mods(self):
        self.first(); self.set(mods=[{"id": "x", "name": "Outro", "author": "z", "status": "active"}, {"id": "off", "name": "Off", "author": "z", "status": "disabled"}])
        self.omp("0.9.0"); self.run_mod("install")
        self.assertEqual(len(list(self.bk.iterdir())), 1)
        self.omp("0.10.0"); self.run_mod("install")
        self.assertEqual({m["id"]: m["status"] for m in self.state()["mods"]}, {"x": "active", "off": "disabled", "id0.10.0": "active"})
        self.run_mod("install")
        self.run_mod("uninstall")
        self.assertEqual({m["id"]: m["status"] for m in self.state()["mods"]}, {"x": "active", "off": "disabled"})
    def test_uninstall_only_mod(self):
        self.first(); self.omp("0.1.0"); self.run_mod("install"); self.run_mod("uninstall")
        self.assertEqual(self.state()["mods"], []); self.assertEqual([l["enabled"] for l in self.state()["log"] if l["action"] == "apply"][-1], [])
    def test_setup_registers_game(self):
        f = self.cage / "OpenCAGE Settings.json"; f.write_text(json.dumps({"Tema": 1, "Lista": ["a"], "GameDirectories": ["/velho"]}))
        a = ("setup", "-GamePath", str(self.game), "-OpenCagePath", str(self.cage))
        self.run_mod(*a); j = json.loads(f.read_text())
        self.assertEqual(j, {"Tema": 1, "Lista": ["a"], "GameDirectories": [str(self.game), "/velho"]})
        before = f.read_bytes(); self.run_mod(*a); self.assertEqual(f.read_bytes(), before)
        self.assertEqual(len(list(self.bk.iterdir())), 1)
    def test_setup_without_settings_file(self):
        self.run_mod("setup", "-GamePath", str(self.game), "-OpenCagePath", str(self.cage))
        self.assertEqual(json.loads((self.cage / "OpenCAGE Settings.json").read_text()), {"GameDirectories": [str(self.game)]})
    def test_failed_apply_keeps_old(self):
        self.first(); self.omp("0.1.0"); self.run_mod("install"); self.omp("0.2.0"); self.set(fail_apply=True)
        self.run_mod("install", ok=False)
        self.assertEqual({m["id"]: m["status"] for m in self.state()["mods"]}["id0.1.0"], "active")
    def test_edited_and_own_changes_stop(self):
        self.first(); self.omp("0.1.0"); self.set(plan={"edited_since_installed": ["A.PAK"]}); self.run_mod("install", ok=False)
        self.set(plan={"own_changes_combined": ["A.PAK"]}); self.assertIn("mudanças suas", self.run_mod("install", ok=False, force=False, stdin="S\nN\n"))
        self.assertFalse([l for l in self.state()["log"] if l["action"] == "apply" and not l.get("dry_run")])
    def other(self, v=None):
        d = self.repo / "mods/outro-mod"; (d / "releases").mkdir(parents=True, exist_ok=True)
        (d / "mod.json").write_text(json.dumps({"name": "Outro Mod", "author": "Gabryel-lima", "description": "d", "levels": []}))
        if v: (d / f"releases/outro-mod-{v}.omp").write_text(json.dumps({"id": "ot" + v, "name": "Outro Mod", "author": "Gabryel-lima", "version": v}))
    def ids(self): return {m["id"]: m["status"] for m in self.state()["mods"]}
    def applies(self): return [l["enabled"] for l in self.state()["log"] if l["action"] == "apply" and not l.get("dry_run")]
    def test_menu_installs_several_at_once(self):
        self.first(); self.omp("0.1.0"); self.other("0.2.0")
        out = self.run_mod("install", stdin="9\n1,2\n"); self.assertIn("números de 1 a 2", out)
        self.assertEqual(self.ids(), {"id0.1.0": "active", "ot0.2.0": "active"}); self.assertEqual(len(self.applies()), 1)
        self.omp("0.3.0"); self.run_mod("install", "-Mod", "false-contact,outro-mod")
        self.assertEqual(self.applies()[-1], ["id0.3.0", "ot0.2.0"])
        self.run_mod("uninstall", stdin="1\n"); self.assertEqual(self.ids(), {"ot0.2.0": "active"})
        self.run_mod("uninstall", "-Mod", "todos"); self.assertEqual(self.ids(), {})
    def test_menu_cancel_and_install_one(self):
        self.first(); self.omp("0.1.0"); self.other("0.2.0"); self.run_mod("install", ok=False, stdin="\n")
        self.assertEqual(self.state()["log"], [])
        self.run_mod("install", "-Mod", "outro-mod"); self.assertEqual(self.ids(), {"ot0.2.0": "active"})
    def test_mod_without_package(self):
        self.first(); self.omp("0.1.0"); self.other()
        self.assertIn("outro-mod", self.run_mod("install", "-Mod", "false-contact,outro-mod", ok=False)); self.assertEqual(self.state()["log"], [])
        self.run_mod("install", "-Mod", "todos"); self.assertEqual(self.ids(), {"id0.1.0": "active"})
    def test_install_asks_first(self):
        self.first(); self.omp("0.1.0"); self.run_mod("install", ok=False, force=False, stdin="N\n")
        self.assertEqual(self.state()["log"], []); self.assertFalse(self.bk.exists())
    def test_find(self):
        self.assertIn(str(self.game), self.run_mod("find", "-GamePath", str(self.game))); self.assertIn(str(self.game), self.run_mod("status"))
    def test_search(self):
        r = subprocess.run([PWSH, "-NoProfile", "-File", str(REPO / "tests/Find-Game.Tests.ps1")], env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("testes ok", r.stdout)
    def test_every_mod_has_installer(self):
        for j in (REPO / "mods").glob("*/mod.json"):
            for f in ("install.cmd", "uninstall.cmd"):
                self.assertEqual((j.parent / f).read_bytes(), (REPO / "mods/false-contact" / f).read_bytes())
    def test_wrong_install_refused(self):
        self.first(); self.omp("0.1.0"); self.set(game="/outro"); self.run_mod("install", ok=False)
        self.assertEqual(self.state()["log"], [])
    def test_backup_restore(self):
        self.first(); self.run_mod("backup", "-Level", "PRODUCTION/HUB")
        (self.game / "AI.exe").write_text("alterado"); (self.level / "WORLD/COMMANDS.PAK").write_text("editado")
        (self.level / "novo.bin").touch(); (self.saves / "s1.sav").write_text("save2")
        self.run_mod("restore", "-Item", "Exe"); self.run_mod("restore", "-Item", "Level", "-Level", r"PRODUCTION\HUB")
        self.assertEqual((self.game / "AI.exe").read_text(), "exe original")
        self.assertEqual((self.level / "WORLD/COMMANDS.PAK").read_text(), "original"); self.assertFalse((self.level / "novo.bin").exists())
        self.assertEqual((self.saves / "s1.sav").read_text(), "save2")
    def test_restore_saves(self):
        self.first(); self.run_mod("backup"); (self.saves / "s1.sav").write_text("ruim")
        self.run_mod("restore", "-Item", "Saves"); self.assertEqual((self.saves / "s1.sav").read_text(), "save1")
    def test_level_traversal(self): self.first(); self.run_mod("backup", "-Level", "../..", ok=False); self.assertFalse(self.bk.exists())
    def test_export(self):
        f = self.repo / "mods/false-contact/mod.json"; j = json.loads(f.read_text())
        j["levels"] = []; f.write_text(json.dumps(j)); self.first(); self.run_mod("export", "-Version", "0.1.0", ok=False)
        j["levels"] = ["PRODUCTION/HUB"]; f.write_text(json.dumps(j))
        self.run_mod("export", "-Version", "0.1.0"); self.assertEqual(self.state()["log"][-1]["levels"], ["PRODUCTION/HUB"])
        self.run_mod("export", "-Version", "0.1.0", ok=False); self.run_mod("install")
    def test_update_pulls_then_installs(self):
        self.first()
        g = lambda *a, d=self.repo: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], cwd=d, check=True, capture_output=True)
        g("init", "-b", "main"); (self.repo / ".gitignore").write_text("config.local.json\nlogs/\n"); g("add", "."); g("commit", "-m", "a")
        g("clone", "--bare", str(self.repo), str(self.t / "r.git")); g("remote", "add", "origin", str(self.t / "r.git")); g("fetch"); g("branch", "-u", "origin/main")
        self.assertIn("Ainda não há pacote", self.run_mod("update"))
        g("clone", str(self.t / "r.git"), str(self.t / "c2")); self.rel.mkdir(exist_ok=True); (self.t / "c2/mods/false-contact/releases").mkdir(parents=True, exist_ok=True); r2 = self.t / "c2/mods/false-contact/releases/false-contact-0.2.0.omp"
        r2.write_text(json.dumps({"id": "novo", "name": "False Contact", "author": "Gabryel-lima", "version": "0.2.0"}))
        g("add", ".", d=self.t / "c2"); g("commit", "-m", "b", d=self.t / "c2"); g("push", d=self.t / "c2")
        self.run_mod("update"); self.assertEqual([m["id"] for m in self.state()["mods"]], ["novo"])

if __name__ == "__main__": unittest.main()
