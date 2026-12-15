"""CLI do ARA 583 Segurança Patrimonial."""
import argparse
import json
import sys

from . import core, server


def _imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara583",
        description="ARA 583 Segurança Patrimonial — rondas, câmeras (desenhadas), "
                    "acessos e ocorrências, 100% local. Registro organizacional, "
                    "não é sistema de vigilância.")
    p.add_argument("--version", action="version", version=f"ara583 {core.VERSAO}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera o SVG de rondas visitas × meta")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="sobe a guarita web local")
    s.add_argument("--porta", type=int, default=server.PORTA)
    pl = sub.add_parser("plantao", help="analisa um plantão em JSON")
    pl.add_argument("arquivo", help="JSON com pontos, registros_ronda, acessos, ocorrencias")
    pl.add_argument("--agora", default=None, help="AAAA-MM-DDTHH:MM (padrão: o do arquivo)")
    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            _imprimir(core.demo())
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico gravado em {args.arquivo}")
        elif args.comando == "serve":
            server.servir(args.porta)
        elif args.comando == "plantao":
            _imprimir(core.analisar_plantao(core.carregar_json(args.arquivo), args.agora))
    except (core.ErroSeguranca, OSError, KeyError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
