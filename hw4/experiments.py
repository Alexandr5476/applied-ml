"""Settings for the saved Codex runs and optional re-labeling."""

from pathlib import Path

from codex_cli import HEADER, RESULTS, experiment, load_run
from native import NATIVE
from prompts import EN, SHORT

MODELS = {"Luna": "gpt-6-luna", "Terra": "gpt-6.1-terra",
          "Sol": "gpt-6.2-sol", "Astra": "gpt-6.3-astra"}

# The file stem and the label used in the results table.
RUNS = {
    ("Luna", "medium"): {
        "Обычная": "luna",
        "GEPA для Luna": "luna_gepa",
        "Английский": "luna_en",
        "Один проход": "luna_short",
        "По 4": "luna_4",
    },
    ("Luna", "xhigh"): {"Обычная": "luna_xhigh"},
    ("Terra", "medium"): {
        "Обычная": "terra",
        "GEPA для Luna": "terra_gepa",
    },
    ("Terra", "high"): {"Обычная": "terra_high"},
    ("Terra", "xhigh"): {
        "Обычная": "terra_xhigh",
        "GEPA для Luna": "terra_xhigh_gepa",
        "GEPA для Terra": "terra_xhigh_own",
        "Английский": "terra_en",
        "Один проход": "terra_short",
        "По 4": "terra_4",
    },
    ("Sol", "medium"): {"Обычная": "sol", "По 4": "sol_4"},
    ("Astra", "medium"): {"Обычная": "astra", "По 4": "astra_4"},
}


def collect(cases: list[tuple], videos: list[str], rules: str,
            headers: dict, root: Path, run_cli: bool = False,
            run_astra: bool = False) -> dict:
    """Run or load only the variants requested in the current cell."""
    english = Path("rules_en.md").read_text(encoding="utf-8")
    prompts = {**headers, "Английский": EN, "По 4": HEADER,
               "Один проход": HEADER + "\n\n" + SHORT}
    results = {}
    for name, effort, variant in cases:
        stem = RUNS[name, effort][variant]
        native = name == "Astra"
        launch = run_astra if native else run_cli
        model = MODELS[name]
        size = 4 if variant == "По 4" else 1
        header = NATIVE if native else prompts[variant]
        guide = english if variant == "Английский" else rules
        if launch:
            run = experiment(videos, model, effort, guide, size, 5,
                             header, root if native else None)
        else:
            run = load_run(RESULTS / f"{stem}.json", model, effort,
                           guide, size, 5, header)
        results[name, effort, variant] = run
    return results
