"""Recria ou confere um ambiente de teste no OpenCAGE, a partir da receita.

Uso, com o OpenCAGE aberto e o jogo fechado:
  python montar.py conferir fc_teste.json --opencage "<pasta do OpenCAGE>"
  python montar.py montar   fc_teste.json --opencage "<pasta do OpenCAGE>" --sons "<pasta com os WAV>"

"conferir" so le. "montar" cria a copia do nivel, e por isso o jogo ganha uns 730 MB
e tem o MAIN.PKG e o LEVEL_TEXT_DATABASES.XML atualizados: faca backup antes.
"""
import argparse
import json
import subprocess
import sys
import threading
from pathlib import Path


class Mcp:
    def __init__(self, pasta):
        self.p = subprocess.Popen([str(Path(pasta) / "OpenCAGE.MCP.exe")], cwd=pasta, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        threading.Thread(target=lambda: [None for _ in self.p.stderr], daemon=True).start()
        self.n = 0
        self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                "clientInfo": {"name": "montar.py", "version": "1"}})
        self._envia({"method": "notifications/initialized"})

    def _envia(self, m):
        m["jsonrpc"] = "2.0"
        self.p.stdin.write((json.dumps(m) + "\n").encode())
        self.p.stdin.flush()

    def rpc(self, metodo, params):
        self.n += 1
        self._envia({"id": self.n, "method": metodo, "params": params})
        for linha in self.p.stdout:
            if linha.strip():
                r = json.loads(linha.decode("utf-8-sig"))
                if r.get("id") == self.n and "method" not in r:
                    return r
        raise SystemExit("O OpenCAGE encerrou a conexao.")

    def ler(self, nome, **a):
        t = self.rpc("tools/call", {"name": nome, "arguments": a}).get("result", {}).get("content", [{}])[0].get("text", "")
        try:
            return json.loads(t)
        except ValueError:
            return {"err": t}

    def fazer(self, nome, **a):
        r = self.ler(nome, **a)
        if r.get("err"):
            raise SystemExit(f"{nome} falhou: {r['err'][:400]}")
        return r


def pecas(receita, pasta):
    """Todas as pecas da receita, na ordem em que entram no nivel."""
    lista = [dict(p) for p in receita["pecas"]]
    for c in receita["cenas"]:
        lista.append({**json.loads((pasta / c["arquivo"]).read_text(encoding="utf-8")), "position": c["position"]})
    return lista


def igual(a, b):
    if isinstance(b, dict):
        return isinstance(a, dict) and all(igual(a.get(k), v) for k, v in b.items())
    if isinstance(b, list):
        return isinstance(a, list) and len(a) == len(b) and all(map(igual, a, b))
    if isinstance(b, (int, float)) and not isinstance(b, bool) and isinstance(a, (int, float)):
        return abs(a - b) < 0.002 or abs(abs(a - b) - 360) < 0.002
    return a == b


def conferir(m, receita, pasta):
    erros = []
    def params(c, e, quer):
        d = m.ler("describe_entity", composite=c, entity=e)
        if d.get("err"):
            erros.append(f"falta {c} / {e}")
            return d
        for k, v in quer.items():
            if not igual(d.get("parameters", {}).get(k), v):
                erros.append(f"{c} / {e}.{k}: tem {d.get('parameters', {}).get(k)}, a receita pede {v}")
        return d
    for p in receita["parametros"]:
        params(p["composite"], p["entity"], p["parameters"])
    for p in pecas(receita, pasta):
        tem = set()
        for e in p["entities"]:
            d = params(p["path"], e["ref"], e.get("parameters", {}))
            tem |= {(e["ref"], l["param"], l["to_name"], l["to_param"]) for l in d.get("links_out") or []}
        quer = {(l["from"], l["param"], l["to"], l["to_param"]) for l in p["links"]}
        erros += [f"{p['path']}: falta a ligacao {x}" for x in sorted(quer - tem)]
        erros += [f"{p['path']}: ligacao fora da receita {x}" for x in sorted(tem - quer)]
    return erros


def montar(m, receita, pasta, sons):
    m.fazer("duplicate_level", source=receita["origem"], name=receita["nome"])
    if m.ler("get_editor_state").get("level", {}).get("name") != receita["nome"]:
        m.fazer("load_level", level=receita["nome"])
    for s in receita["sons"]:
        m.fazer("replace_sound", event=s["evento"], wav_path=str((Path(sons) / s["arquivo"]).resolve()), level_only=True)
    for p in receita["parametros"]:
        m.fazer("set_parameters", composite=p["composite"], entity=p["entity"], parameters=p["parameters"])
    for p in pecas(receita, pasta):
        m.fazer("create_composite", place_in="root", **p)
    m.fazer("save_level", build=True)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("acao", choices=["conferir", "montar"])
    a.add_argument("receita")
    a.add_argument("--opencage", required=True)
    a.add_argument("--sons")
    o = a.parse_args()
    arq = Path(o.receita).resolve()
    receita = json.loads(arq.read_text(encoding="utf-8"))
    if o.acao == "montar" and not (o.sons and all((Path(o.sons) / s["arquivo"]).is_file() for s in receita["sons"])):
        raise SystemExit("Informe --sons com a pasta dos WAV ja nivelados.")
    m = Mcp(o.opencage)
    try:
        st = m.ler("get_editor_state")
        if st.get("game", {}).get("running"):
            raise SystemExit("Feche o jogo antes.")
        if o.acao == "montar":
            montar(m, receita, arq.parent, o.sons)
        elif st.get("level", {}).get("name") != receita["nome"]:
            raise SystemExit(f"Abra o nivel {receita['nome']} no OpenCAGE antes.")
        erros = conferir(m, receita, arq.parent)
    finally:
        m.p.terminate()
    print("\n".join(erros[:40]) or "Nivel igual a receita.")
    sys.exit(bool(erros))


if __name__ == "__main__":
    main()
