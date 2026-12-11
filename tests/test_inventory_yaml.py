"""Life-cycle inventory stored per alternative in the system YAML (new in 0.3.0)."""
from biossbd import lca_inventory as inv
from biossbd.gui.tables import system_to_tables, tables_to_system
from conftest import CA, L

ITEM = {"category": "transport", "process": "Transport, combination truck; diesel powered",
        "process_id": "711ab26a", "amount": 30.0, "unit": "t*km", "source": "haulage records 2024"}


def _with_inventory(acod):
    d = acod.model_dump()
    for a in d["alternatives"]:
        if a["name"] == L:
            a["inventory"] = [ITEM, {**ITEM, "category": "energy", "process_id": "abc", "source": ""}]
    return type(acod).model_validate(d)


def test_inventory_lines_from_system(acod):
    s = _with_inventory(acod)
    lines = inv.lines_from_system(s)
    assert [ln.alternative for ln in lines] == [L, L]
    assert lines[0].process_id == "711ab26a" and not lines[0].is_assumption
    assert lines[1].is_assumption
    assert inv.items_for(lines, CA) == []


def test_inventory_survives_table_round_trip(acod):
    s = _with_inventory(acod)
    t = system_to_tables(s)
    assert len(t["inventory"]) == 2
    s2 = tables_to_system(t)
    assert [i.model_dump() for i in s2.get_alternative(L).inventory] == \
           [i.model_dump() for i in s.get_alternative(L).inventory]
    assert s2.sensitivity_cases == s.sensitivity_cases
