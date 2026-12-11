# Changelog

## 0.3.0 – revised AcoD study, sensitivity cases, inventory in YAML (2026-12-11)
- Worked example aligned with the revised AcoD screening study (Bioresource Technology Reports, R1):
  the fourth dimension is renamed **Environmental context** (an ordinal screening of grid carbon intensity
  and water stress, not an ISO 14040/44 LCA); sources point to the R1 tables (4, 7, 9, 11, 12, 13)
- Sensitivity cases in the system file (`sensitivity_cases:`, `SensitivityCase`): named sets of indicator
  values that replace the base values; the example ships the consequential LCA model of the study.
  `Evaluation.from_system(system, case=...)`, `Evaluation.with_values(...)`, `biossbd evaluate --case`,
  and a dossier section that compares the cases
- `Evaluation.robustness(within_concentration=...)` accepts a mapping per dimension; dimensions not in it
  get a flat Dirichlet, which reproduces the weight scheme of the study's Supplementary Material S2
- New regression tests (`tests/test_acod_r1.py`): overall and feedstock-specific index (4.40/3.15/2.11),
  consequential model (4.32/3.02/2.39) and the Monte Carlo shares of S2 at 20,000 runs (100%, 96.5%, 94.5%,
  99.9%) within 0.5 percentage points
- Life-cycle inventory stored per alternative in the system YAML (`inventory:`), kept through the GUI tables
- `benchmarks/benchmark.py`: timings, cold-start and memory of the core workflow on the example


## 0.2.0 – openLCA climate-change example (2026-11-17)
- Worked example: real climate-change LCA with openLCA 2 and USLCI (`examples/acod/lca_openlca.py`,
  results in `examples/acod/acod_lca_results.yaml`): IPCC AR6 GWP100 mapped to FEDEFL flows, truck delivery,
  fugitive methane and country grid credit (Ember via OWID)
- Worked example: steam-explosion pretreatment for coffee husk, so the Inherent Safety Index separates the
  alternatives (18, 18, 20); regression test added
- `biossbd.lca_inventory`: inventory per alternative (materials, transport in t*km, energy) from background
  processes; totals are linear sums of amount × unit impact, with provenance per line (unsourced = ASSUMPTION)
- openLCA connector: `unit_impacts` (process target, falls back to a product system), `reference` (reference
  flow and unit), impact method passed with an explicit ref type
- GUI step 5 (openLCA): process search, inventory table with CSV load/save, contribution chart, attach GHG
  (or other) totals to every alternative

## 0.1.0 – step-by-step interface and connectors (2026-11-13)
- GUI rebuilt as a guided assessment (Start → Scoping → Hazard identification → Risk → Inherent safety →
  Environmental → Socio-economic → Evaluation → Robustness → PDCA → Dossier) with a method/tool choice per step
- `biossbd.registry`: methods, libraries, applications and databases per step with licence and live status
- `biossbd.connectors`: PubChem (search, GHS statements with notification shares, flash point, explosive and
  exposure limits), openLCA 2 via IPC, Brightway 2.5, Our World in Data (electricity carbon intensity)
- `biossbd.economics`: screening cash-flow model (NPV, IRR, payback, levelised cost, benefit-cost ratio)
- Indicators added from any tool keep their source and evidence type

## 0.1.0 – graphical interface (2026-11-13)
- Streamlit GUI (`biossbd gui`) with seven tabs: overview, scoping, safety, evaluation, robustness, PDCA, dossier
- Editable tables with live validation and YAML download
- `biossbd.gui.plots`: safety heatmaps, risk matrix, dimension bars, radar, rank acceptability
- Monte Carlo robustness vectorised (10,000 runs in well under a second)
- Example system bundled in the package (`biossbd.examples.acod()`)

## 0.1.0 (2026-11-13)
First public version.
- Scoping analysis: YAML-defined SSbD system, life-cycle safety and receptor matrices, scoping-gap check
- Hazard libraries: GHS hazard statements, common biorefinery substances, biological and process hazards
- Safety: risk matrix and FMEA, Heikkilä Inherent Safety Index, hazardous inventory KPIs
- Evaluation: dimension-level dashboard, Pareto dominance, trade-offs, decision criteria;
  MCDA (weighted sum, geometric mean, TOPSIS, PROMETHEE II, maximin) and Monte Carlo robustness
- PDCA iteration tracking with the Check gate
- Markdown SSbD dossier and command-line interface
- Experimental adapters for QSDsan/BioSTEAM and Brightway 2.5
- Worked example (anaerobic co-digestion) reproducing a published screening study; five tutorial notebooks
