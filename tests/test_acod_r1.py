"""Regression tests against the revised AcoD screening study (version R1).

Ramonet, F., Cabeza, C., Vance, C., Cabeza, I. Safe-and-Sustainable-by-Design screening of
anaerobic co-digestion of dairy, cocoa and coffee residues with manure. Bioresource
Technology Reports (R1). Values from Tables 11, 14 and 15, Section 3.6 and
Supplementary Material S2 (20,000 Monte Carlo runs).

The Monte Carlo draws of the toolbox and of S2 use different random streams, so shares
of runs are compared within a tolerance of 0.5 percentage points (the Monte Carlo
standard error at 20,000 runs is about 0.16 points for a share near 95%).
"""
import pytest

from biossbd import Evaluation, load_system
from biossbd.scoping import SSbDSystem
from conftest import CA, CO, EXAMPLE, L

ENV = "Environmental context"
#: within-dimension weight scheme of S2: risk and reliability centred on the base weights
#: (concentration 20), the other dimensions flat
S2_WEIGHTS = {"Risk & reliability": 20.0}
N = 20_000


@pytest.fixture(scope="module")
def ev(acod):
    return Evaluation.from_system(acod)


@pytest.fixture(scope="module")
def ev_conseq(acod):
    return Evaluation.from_system(acod, case="consequential")


def test_overall_index_table14(ev):
    assert ev.mcda().round(2).tolist() == pytest.approx([4.32, 3.42, 1.99], abs=0.005)


def test_feedstock_specific_index_table14(ev):
    """Mean of the four dimensions that do not depend on the country (environmental context excluded)."""
    fs = ev.mcda(dimension_weights={ENV: 0.0})
    assert fs.tolist() == pytest.approx([4.40, 3.15, 2.11], abs=0.005)
    assert list(fs.sort_values(ascending=False).index) == [L, CA, CO]


def test_consequential_model_table11(ev_conseq):
    env = ev_conseq.dimension_scores((1, 5))[ENV]
    assert env.tolist() == pytest.approx([4.0, 2.5, 3.5])
    assert ev_conseq.mcda().tolist() == pytest.approx([4.32, 3.02, 2.39], abs=0.005)


def test_consequential_case_leaves_base_untouched(acod, ev):
    assert acod.get_alternative(CA).indicators["GHG score (grid intensity)"].value == 5
    assert ev.dimension_scores((1, 5)).loc[CA, ENV] == pytest.approx(4.5)


def test_with_values_equals_case(acod, ev, ev_conseq):
    case = acod.get_sensitivity_case("consequential").values
    assert ev.with_values(case).mcda().tolist() == pytest.approx(ev_conseq.mcda().tolist())


def test_unknown_case_and_bad_case_rejected(acod):
    with pytest.raises(KeyError):
        Evaluation.from_system(acod, case="nonexistent")
    d = acod.model_dump()
    d["sensitivity_cases"] = [{"name": "x", "values": {"No such alternative": {"Workers": 1}}}]
    with pytest.raises(ValueError):
        SSbDSystem.model_validate(d)


def test_robustness_scores_pm1(ev):
    """Analysis (i): ranking kept in 100% of runs; percentile intervals of Table 14."""
    r = ev.robustness(n=N, perturb_scores=True, perturb_weights=False, within_concentration=S2_WEIGHTS)
    assert r.p_order(L, CA, CO) == pytest.approx(1.0, abs=0.001)
    assert r.summary["p2.5"].round(1).tolist() == [3.9, 3.1, 1.7]
    assert r.summary["p97.5"].round(1).tolist() == [4.5, 3.7, 2.3]


def test_robustness_random_weights(ev):
    """Analysis (ii): 96.5% of runs keep the ranking (S2: 96.46%)."""
    r = ev.robustness(n=N, perturb_scores=False, perturb_weights=True, within_concentration=S2_WEIGHTS)
    assert r.p_order(L, CA, CO) == pytest.approx(0.9646, abs=0.005)


def test_robustness_scores_and_weights(ev):
    """Analysis (iii): 94.5% of runs keep the ranking (S2: 94.46%), coffee last in at least 99.8%."""
    r = ev.robustness(n=N, perturb_scores=True, perturb_weights=True, within_concentration=S2_WEIGHTS)
    assert r.p_order(L, CA, CO) == pytest.approx(0.9446, abs=0.005)
    assert r.rank_acceptability.loc[CO, "rank 3"] >= 0.998


def test_robustness_consequential(ev_conseq):
    """Analysis (vi): consequential model, scores +-1: 99.9% of runs keep the ranking (S2: 99.88%)."""
    r = ev_conseq.robustness(n=N, seed=7)
    assert r.p_order(L, CA, CO) == pytest.approx(0.9988, abs=0.003)


def test_example_copies_identical():
    from biossbd.examples import acod_path
    assert EXAMPLE.read_bytes() == acod_path().read_bytes()
    assert load_system(acod_path()).sensitivity_cases[0].name == "consequential"


def test_cli_and_dossier_show_sensitivity_case(tmp_path, capsys):
    from biossbd.cli import main
    assert main(["evaluate", str(EXAMPLE), "--case", "consequential"]) == 0
    assert "Sensitivity case: consequential" in capsys.readouterr().out
    out = tmp_path / "d.md"
    assert main(["dossier", str(EXAMPLE), "-o", str(out), "--runs", "200"]) == 0
    text = out.read_text(encoding="utf-8")
    assert "3.6 Sensitivity cases" in text and "consequential" in text
