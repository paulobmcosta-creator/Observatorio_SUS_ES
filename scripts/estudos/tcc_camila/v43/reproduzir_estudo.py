"""Orquestrar a reprodução histórica com dependências explicitadas por papel."""

import argparse
from hashlib import file_digest
import json
import os
from pathlib import Path
import subprocess
from time import monotonic
import sys

ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = ROOT / "scripts"
TCC = SCRIPTS / "estudos/tcc_camila"


def sha(path):
    """Calcular o SHA-256 de um arquivo sem carregá-lo em memória."""
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read(path):
    """Ler um manifesto de configuração em UTF-8."""
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, value):
    """Gravar um recibo JSON em UTF-8."""
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def verify_projections(base, receipt_2025):
    """Conferir cobertura e saídas seladas dos cubos PA e RD-ES."""
    result = []
    calendar = {f"{y}{m:02}" for y in range(2014, 2025) for m in range(1, 13)}
    for family, expected in (("RD", calendar), ("PA", calendar | {f"2025{m:02}" for m in range(1, 13)})):
        entries = dict((p.parent.name, p) for p in (base/"projecoes"/family).glob("*/recibo.json"))
        if set(entries) != expected:
            raise ValueError(f"Cobertura da projeção {family}: {sorted(expected - entries.keys())}")
        for month, path in sorted(entries.items()):
            data = read(path)
            for name, digest in data["saidas"].items():
                if sha(path.parent / name) != digest:
                    raise ValueError(f"Saída da projeção {family}/{month}/{name} divergente")
            if month.startswith("2025"):
                raw = receipt_2025 / month / data["arquivo"]
                if not raw.is_file() or sha(raw) != data["origem"]:
                    raise ValueError(f"Original PA {month} ausente ou divergente")
            result.append({"familia": family, "competencia": month, "original_sha256": data["origem"],
                           "recibo_sha256": sha(path)})
    return result


def execute(args):
    """Executar todas as etapas solicitadas, registrando falhas e dependências."""
    config_path = args.config.resolve()
    config = read(config_path)
    sources = {role: (config_path.parent / value).resolve() for role, value in config.items()}
    output = args.saida.resolve()
    if output.is_relative_to(ROOT) or any(output == value or value.is_relative_to(output)
                                          for value in sources.values()):
        raise ValueError("Separe o diretório de saída do checkout e dos insumos")
    output.mkdir(parents=True, exist_ok=True)
    logs = output / "logs"
    logs.mkdir(exist_ok=True)
    env = os.environ.copy()
    env.update(PYTHONPATH=os.pathsep.join(map(str, (ROOT/"python", SCRIPTS, SCRIPTS/"camila_v33", SCRIPTS/"integracao_estabelecimentos"))),
               MPLCONFIGDIR=str(output/"matplotlib"), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    old = TCC / "v34"
    new = TCC / "v341"
    targets = set(args.etapas.split(","))
    if targets - {"tabular","visual","complementos","sobreposicoes","controles","aberto","estatistica"}:
        raise ValueError("Etapa desconhecida")
    states = {}

    def run(id_, script, parameters=(), requires=(), executable=sys.executable):
        """Gravar código, tempo e estado de um processo isolado."""
        if any(states.get(key, {}).get("estado") != "executado" for key in requires):
            states[id_] = {"estado": "dependência não executada", "dependencias": requires}
            return
        start = monotonic()
        with (logs/f"{id_}.log").open("wb") as log:
            prefix = [str(executable)] + (["--vanilla"] if script.suffix == ".R" else [])
            result = subprocess.run([*prefix, str(script), *map(str, parameters)],
                                    cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
        states[id_] = {"estado": "executado" if not result.returncode else "falha",
                       "codigo": result.returncode, "segundos": round(monotonic()-start, 2),
                       "script": script.relative_to(ROOT).as_posix() if script.is_relative_to(ROOT) else script.name,
                       "script_sha256": sha(script), "log": f"logs/{id_}.log"}
        print(id_, states[id_]["estado"], flush=True)
        save(output/"execucao.json", states)

    if "tabular" in targets or "visual" in targets:
        run("academico_historico", Path(__file__).with_name("gerar_academico.py"), (args.config, output))
    if "complementos" in targets:
        operational = sources["edicao_operacional"]
        auth = verify_projections(operational, operational/"originais-assistencia/PA/ES")
        save(output/"projecoes_verificadas.json", auth)
        roles = {k: str(p) for k, p in sources.items()}
        roles["saida"] = str(output/"v34")
        roles["referencia_sih"] = str(output/"academico/02_TABELAS/fluxos/T28.csv.gz") if \
            (output/"academico/02_TABELAS/fluxos/T28.csv.gz").is_file() else roles["referencia_sih"]
        role_file = output/"v34_papeis.local.json"
        save(role_file, roles)
        run("integracao_v34", old/"integrar.py", (role_file,))
        run("ambulatorio_v34", old/"ambulatorio.py", (role_file,), ("integracao_v34",))
        run("mortalidade_v34", old/"mortalidade.py", (role_file,))
        roles.update(trabalho=str(output/"v341"), integracao=str(output/"v34/INTEGRACAO"))
        role_file = output/"v341_papeis.local.json"
        save(role_file, roles)
        run("pertencimento_v341", new/"qualificar.py", (role_file,), ("integracao_v34",))
        options = ("--trabalho", output/"v341", "--integracao", output/"v34/INTEGRACAO")
        run("intersecoes_v341", new/"intersecoes.py", options, ("pertencimento_v341",))
        run("figuras_v341", new/"figuras.py", options, ("intersecoes_v341",))
        run("contraprova_v341", new/"contraprova.py", options, ("intersecoes_v341",))
        run("documentacao_v341", Path(__file__).with_name("gerar_documentacao_intersecoes.py"),
            (args.config, output), ("figuras_v341",))
    if "sobreposicoes" in targets and "complementos" not in targets:
        options = ("--trabalho", output/"v341", "--integracao", output/"v34/INTEGRACAO")
        run("intersecoes_v341", new/"intersecoes.py", options)
        run("figuras_v341", new/"figuras.py", options, ("intersecoes_v341",))
        run("contraprova_v341", new/"contraprova.py", options, ("intersecoes_v341",))
        run("documentacao_v341", Path(__file__).with_name("gerar_documentacao_intersecoes.py"),
            (args.config, output), ("figuras_v341",))
    if "controles" in targets or "complementos" in targets:
        prerequisites = ("integracao_v34","ambulatorio_v34","mortalidade_v34") if "complementos" in targets else ()
        run("controles_historicos", Path(__file__).with_name("gerar_controles_historicos.py"),
            (args.config, output), prerequisites)
    if "complementos" in targets:
        run("metadados_historicos", Path(__file__).with_name("gerar_metadados.py"), (args.config, output))
    if "aberto" in targets:
        run("aberto_selecionado", Path(__file__).with_name("gerar_aberto.py"), (output,))
    if "estatistica" in targets:
        stats = output/"estatistica"
        run("insumos_estatistica", TCC/"v42/preparar_insumos.py", ("--saida", stats))
        if not args.rscript:
            states["modelos_v42"] = {"estado": "Rscript não indicado"}
        else:
            rscript = args.rscript.resolve()
            env.update(LC_ALL="Portuguese_Brazil.utf8" if os.name == "nt" else "C.UTF-8",
                       R_USER=str(output), R_LIBS_USER=str(output/"bibliotecas-r"))
            run("modelos_v42", TCC/"v42/modelos.R", (stats,), ("insumos_estatistica",), executable=rscript)
    save(output/"execucao.json", states)
    return 0 if all(s["estado"] == "executado" for s in states.values()) else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modo", choices=["historico"], default="historico")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    parser.add_argument("--rscript", type=Path)
    parser.add_argument("--etapas", default="tabular,visual,complementos,aberto,estatistica")
    sys.exit(execute(parser.parse_args()))
