"""Command-line interface.

    ptconcrete run MODEL.toml [-o report.html]      analyse a model and write the HTML report
    ptconcrete verify [--markdown FILE]             run the verification suite
    ptconcrete manual [user|theory|verification]    print a manual chapter
    ptconcrete strands                              list strand presets
    ptconcrete gui [--port N] [--no-browser]        start the graphical user interface
    ptconcrete example [NAME]                       list bundled examples / print one as TOML
"""

from __future__ import annotations

import argparse
import sys
from importlib import resources
from pathlib import Path


def _cmd_run(args) -> int:
    from .analysis.run import analyse
    from .model import load_model
    from .report.html import build_report
    from .verification import run_all

    model = load_model(args.model)
    res = analyse(model)
    out = Path(args.output or Path(args.model).with_suffix(".html").name)
    out.write_text(build_report(res, run_all()), encoding="utf-8")
    n_fail = sum(c.status == "fail" for c in res.checks)
    n_warn = sum(c.status == "warn" for c in res.checks)
    print(f"{model.title}")
    print(f"  precompression P/A = {res.precompression:.2f} MPa, long-term loss = {res.loss_lt:.0f} MPa")
    print(f"  checks: {len(res.checks) - n_fail - n_warn}/{len(res.checks)} pass, {n_fail} fail, {n_warn} advisory")
    for c in res.checks:
        if not c.ok:
            tag = "WARN" if c.advisory else "FAIL"
            print(f"   {tag} {c.name} ({c.location}): {c.demand:.2f} vs {c.limit:.2f} {c.unit} [{c.clause}]")
    print(f"  report written to {out}")
    return 0


def _cmd_verify(args) -> int:
    from .verification import PLANNED, run_all, to_markdown

    results = run_all()
    for r in results:
        print(f"{r.id}  {'PASS' if r.passed else 'FAIL'}  {r.title}")
        for c in r.comparisons:
            if not c.passed or args.verbose:
                print(f"      {'ok  ' if c.passed else 'FAIL'} {c.quantity}: expected {c.expected:.6g}, "
                      f"got {c.computed:.6g} {c.unit} (tol {c.tol:g})")
    n = sum(r.passed for r in results)
    print(f"\n{n}/{len(results)} verification cases pass")
    if args.markdown:
        Path(args.markdown).write_text(to_markdown(results, PLANNED), encoding="utf-8")
        print(f"results written to {args.markdown}")
    return 0 if n == len(results) else 1


def _cmd_manual(args) -> int:
    name = {"user": "user_manual.md", "theory": "theory.md", "verification": "verification.md"}[args.chapter]
    print(resources.files("ptconcrete").joinpath("docs", name).read_text(encoding="utf-8"))
    return 0


def _cmd_strands(_args) -> int:
    from .materials import STRANDS

    for key, s in STRANDS.items():
        print(f"{key:15s} {s.name:28s} A = {s.area:6.1f} mm2  fpk = {s.fpk:.0f}  fp0.1k = {s.fp01k:.0f}  Ep = {s.Ep:.0f} MPa")
    return 0


def _cmd_gui(args) -> int:
    from .gui import serve

    serve(args.port, not args.no_browser)
    return 0


def _cmd_example(args) -> int:
    from . import examples

    if not args.name:
        print("\n".join(examples.names()))
    else:
        print(examples.text(args.name), end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ptconcrete", description="Post-tensioned concrete design toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="analyse a model file and write the HTML report")
    r.add_argument("model")
    r.add_argument("-o", "--output")
    r.set_defaults(func=_cmd_run)
    v = sub.add_parser("verify", help="run the verification suite")
    v.add_argument("--markdown", help="write results as Markdown to this file")
    v.add_argument("-v", "--verbose", action="store_true")
    v.set_defaults(func=_cmd_verify)
    m = sub.add_parser("manual", help="print a manual chapter")
    m.add_argument("chapter", nargs="?", default="user", choices=["user", "theory", "verification"])
    m.set_defaults(func=_cmd_manual)
    s = sub.add_parser("strands", help="list strand presets")
    s.set_defaults(func=_cmd_strands)
    g = sub.add_parser("gui", help="start the graphical user interface in the browser")
    g.add_argument("--port", type=int, default=8765)
    g.add_argument("--no-browser", action="store_true", help="do not open a browser window")
    g.set_defaults(func=_cmd_gui)
    e = sub.add_parser("example", help="list bundled example models or print one as TOML")
    e.add_argument("name", nargs="?")
    e.set_defaults(func=_cmd_example)
    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
