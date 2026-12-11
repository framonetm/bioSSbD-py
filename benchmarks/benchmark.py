"""Benchmark the core workflow of bioSSbD-py on the bundled AcoD example.

Usage:  python benchmarks/benchmark.py [--repeat 20] [--json results.json]

Reports wall-clock time (median of ``--repeat`` runs) for each step of the
workflow, cold-start times for the package and the command-line dossier, peak
Python memory (tracemalloc) and peak resident memory of the process, and the
size of the example input files. Only the core dependencies are needed.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path


def _median_ms(fn, repeat):
    t = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        t.append((time.perf_counter() - t0) * 1000)
    return round(statistics.median(t), 2)


def _cold(cmd, repeat=5):
    t = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        subprocess.run(cmd, check=True, capture_output=True)
        t.append(time.perf_counter() - t0)
    return round(statistics.median(t), 2)


def _peak_rss_mb():
    try:
        import resource
        r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return round(r / 1024 / (1024 if sys.platform == "darwin" else 1), 1)
    except ImportError:  # Windows
        try:
            import psutil
            return round(psutil.Process().memory_info().peak_wset / 2**20, 1)
        except Exception:
            return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=20)
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)

    import biossbd
    from biossbd import Evaluation, load_system, receptor_matrix, safety_matrix, scoping_gaps
    from biossbd.dossier import build_dossier
    from biossbd.examples import acod_path, tea_presets_path
    from biossbd.safety.assess import safety_kpis

    path = acod_path()
    system = load_system(path)
    alts = system.alternative_names
    ev = Evaluation.from_system(system)

    steps = {
        "load and validate YAML": lambda: load_system(path),
        "safety and receptor matrices (all alternatives)":
            lambda: [(safety_matrix(system, x), receptor_matrix(system, x)) for x in alts],
        "scoping gaps": lambda: scoping_gaps(system),
        "safety KPIs incl. ISI (all alternatives)": lambda: [safety_kpis(system, x) for x in alts],
        "dimension scores, Pareto front, trade-offs":
            lambda: (Evaluation.from_system(system).dimension_scores((1, 5)), ev.pareto_front(), ev.tradeoffs()),
        "five aggregation rules": lambda: ev.compare_methods(),
        "Monte Carlo robustness, 10,000 runs": lambda: ev.robustness(n=10_000),
        "full dossier (2,000 Monte Carlo runs)": lambda: build_dossier(system, robustness_runs=2000),
    }
    times = {k: _median_ms(f, a.repeat) for k, f in steps.items()}

    tracemalloc.start()
    build_dossier(load_system(path), robustness_runs=10_000)
    peak_py = round(tracemalloc.get_traced_memory()[1] / 2**20, 1)
    tracemalloc.stop()

    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "dossier.md")
        cold_import = _cold([sys.executable, "-c", "import biossbd"])
        cold_cli = _cold([sys.executable, "-m", "biossbd.cli", "dossier", str(path), "-o", out])

    res = {
        "biossbd": biossbd.__version__,
        "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.machine()}",
        "processor": platform.processor() or "n/a",
        "cpu_count": os.cpu_count(),
        "input_files_kB": {Path(path).name: round(Path(path).stat().st_size / 1024, 1),
                           Path(tea_presets_path()).name: round(Path(tea_presets_path()).stat().st_size / 1024, 1)},
        "system_size": {"stages": len(system.stages), "units": len(system.units)
                        + sum(len(x.units) for x in system.alternatives),
                        "substances": len(system.substances) + sum(len(x.substances) for x in system.alternatives),
                        "alternatives": len(alts), "indicators": ev.values.shape[1]},
        "median_ms": times,
        "cold_start_s": {"import biossbd": cold_import, "biossbd dossier (CLI, end to end)": cold_cli},
        "peak_python_memory_MB (dossier, 10,000 runs)": peak_py,
        "peak_process_RSS_MB": _peak_rss_mb(),
    }
    print(json.dumps(res, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
