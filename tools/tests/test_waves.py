"""Prüft Wellenplan und IDs (#24): Abstände, Grenzen und die Zuordnung der Tore zur Karte."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pdx_script import parse  # noqa: E402

GATES = {1: "utopia", 2: "karanes", 3: "trost", 4: "krolva"}
WAVES = {
    1: {"titan_packs": 2},
    2: {"titan_packs": 2, "charging_hordes": 1},
    3: {"charging_hordes": 2, "abnormal_packs": 1},
    4: {"heavy_packs": 2, "charging_hordes": 1},
    5: {"charging_hordes": 3, "heavy_packs": 1},
    6: {"heavy_packs": 2, "charging_hordes": 2, "abnormal_packs": 1},
}
LAST_WARNING = 608  # 1. September 1937
DISTANCE = 91


def load(path):
    return {n.key: n.value for n in parse((ROOT / path).read_text(encoding="utf-8-sig"))}


def find(nodes, key):
    """Alle Knoten mit diesem Schlüssel, in jeder Tiefe"""
    for node in nodes:
        if node.key == key:
            yield node
        if node.is_block:
            yield from find(node.value, key)


def branches(nodes, variable):
    """Zweige einer if/else_if-Kette, nach dem Wert der Variable"""
    result = {}
    for node in nodes:
        if node.key in ("if", "else_if"):
            for check in find(node.value, "check_variable"):
                if check.value[0].key == variable:
                    result[int(check.value[0].value)] = node.value
    return result


class WavesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = load("common/scripted_effects/aot_wave_effects.txt")
        cls.triggers = load("common/scripted_triggers/aot_wave_triggers.txt")
        cls.map = {}
        text = (ROOT / "docs/PARADIS_MAP.md").read_text(encoding="utf-8")
        for number, key in GATES.items():
            row = re.search(rf"\| `{key}` \| rose \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", text)
            cls.map[number] = dict(zip(("state", "city", "gate", "inside", "outside"), row.groups()))

    def schedule(self):
        plan = {}
        for number, body in branches(self.effects["aot_calculate_wave_due"], "aot_wave_number").items():
            values = {n.value[0].key: int(n.value[0].value) for n in find(body, "set_temp_variable")}
            plan[number + 1] = (values["aot_wave_due"], values["aot_wave_max_delay"])
        return plan

    def run_schedule(self, pressure):
        warnings, clock, last = [], 0, 0
        for due, delay in self.schedule().values():
            target = due + min((50 - pressure) * 0.9, delay)
            while clock < target or clock < last + DISTANCE:
                clock += 7
            warnings.append(clock)
            last = clock
        return warnings

    def test_every_pressure_leaves_room_for_five_waves(self):
        for pressure in range(0, 101):
            warnings = self.run_schedule(pressure)
            with self.subTest(pressure=pressure):
                self.assertEqual(len(warnings), 5)
                self.assertLessEqual(warnings[-1], LAST_WARNING)

    def test_script_uses_the_same_limits(self):
        clock = [n.value[0] for n in find(self.effects["aot_titans_weekly"], "check_variable")
                 if n.value[0].key == "aot_wave_clock" and n.value[0].value.isdigit()]
        self.assertEqual([int(n.value) for n in clock], [LAST_WARNING + 1])
        added = next(find(self.triggers["aot_wave_distance_kept"], "add_to_temp_variable"))
        self.assertEqual(int(added.value[0].value), DISTANCE)

    def test_composition(self):
        chain = branches(self.effects["aot_spawn_wave_here"], "TTN.aot_wave_number")
        self.assertEqual(set(chain), set(WAVES))
        for wave, body in chain.items():
            with self.subTest(wave=wave):
                counts = [int(n.value[0].value) for n in find(body, "set_temp_variable")]
                kinds = [n.key.removeprefix("aot_spawn_") for n in body if n.key.startswith("aot_spawn_")]
                self.assertEqual(dict(zip(kinds, counts)), WAVES[wave])

    def test_gates_match_the_map(self):
        for number, ids in self.map.items():
            with self.subTest(gate=GATES[number]):
                gather = branches(self.effects["aot_announce_titan_wave"], "aot_wave_gate")[number]
                self.assertTrue(any(find(gather, ids["outside"])))
                self.assertEqual(next(find(gather, "set_country_flag")).value, f"aot_titan_gather_{GATES[number]}")

                clear = branches(self.effects["aot_clear_gate"], "aot_gate_to_clear")[number]
                self.assertEqual({n.value for n in find(clear, "set_province_controller")},
                                 {ids["gate"], ids["city"]})
                self.assertEqual({n.value for n in find(clear, "to_state")}, {ids["outside"]})
                self.assertTrue(any(find(clear, ids["state"])))
                quarter = next(find(clear, ids["inside"])).value
                self.assertTrue(any(find(quarter, "teleport_armies")))
                self.assertEqual(next(find(quarter, "set_state_controller_to")).value, "PDS")

                sweep = next(n.value for n in self.effects["aot_sweep_stray_titans"]
                             if any(c.value[0].value == str(number) for c in find(n.value, "set_temp_variable")))
                self.assertTrue(any(find(sweep, ids["state"])))
                self.assertTrue(any(find(sweep, ids["inside"])))
                self.assertTrue(any(find(sweep, "aot_clear_gate")))

                exhaust = branches(self.effects["aot_exhaust_titans_at_gate"], "aot_wave_gate")[number]
                self.assertEqual({n.value for n in find(exhaust, "state")}, {ids["state"], ids["outside"]})

                copied = next(find(self.effects["aot_apply_titan_pressure"], ids["inside"])).value
                source = next(find(copied, "aot_titan_pressure")).value
                self.assertEqual(source, f"{ids['state']}.aot_titan_pressure")

    def test_ai_gathers_at_the_right_state(self):
        strategies = load("common/ai_strategy/aot_titan_waves.txt")
        for number, ids in self.map.items():
            with self.subTest(gate=GATES[number]):
                body = strategies[f"aot_titans_gather_{GATES[number]}"]
                self.assertEqual(next(find(body, "state")).value, ids["state"])


if __name__ == "__main__":
    unittest.main()
