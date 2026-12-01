import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def tables():
    text = (ROOT / "references/interaction-tables.md").read_text(encoding="utf-8")
    result = []
    for block in text.split("\n\n"):
        lines = block.splitlines()
        if lines and lines[0].startswith("| Rule ID |"):
            cells = lambda line: [v.strip() for v in line.strip("|").split("|")]
            header = cells(lines[0])
            rows = []
            for line in lines[2:]:
                values = cells(line)
                assert len(values) == len(header)
                rows.append(dict(zip(header, values)))
            result.append((header, rows))
    return result


def render(header, rows):
    return "\n".join(
        ["| " + " | ".join(header) + " |", "| " + " | ".join(["---"] * len(header)) + " |"]
        + ["| " + " | ".join(row[h] for h in header) + " |" for row in rows]
    )


def load_indexer():
    spec = importlib.util.spec_from_file_location("idx", ROOT / "scripts/script_index.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class HandoffTables(unittest.TestCase):
    def check_variant(self, ids):
        (rh, rules), (sh, steps) = tables()
        self.assertIn("Wait seconds", sh)
        rules = [dict(r) for r in rules if r["Rule ID"] in ids]
        steps = [dict(s) for s in steps if s["Rule ID"] in ids]
        for n, rule in enumerate(rules, 1):
            rule["Order"] = str(n)
            self.assertEqual(rule["Enabled"], "true")
            self.assertEqual(rule["Event"], "Comments")
            self.assertEqual(rule["Cooldown seconds"], "1")
            self.assertEqual(rule["Expiry seconds"], "EMPTY")
            linked = [s for s in steps if s["Rule ID"] == rule["Rule ID"]]
            self.assertTrue(1 <= len(linked) <= 8)
            self.assertEqual([int(s["Step"]) for s in linked], list(range(1, len(linked) + 1)))
            total_wait = sum(int(s["Wait seconds"]) for s in linked)
            self.assertLessEqual(total_wait, 1200)
        self.assertEqual({s["Rule ID"] for s in steps}, set(ids))
        for row in rules + steps:
            self.assertTrue(all(row.values()))
        for s in steps:
            wait = int(s["Wait seconds"])
            self.assertTrue(0 <= wait <= 300)
            if s["Action"] == "Switch template":
                self.assertEqual(s["Template mode"], "Fixed category")
                self.assertEqual(s["Switch trigger"], "N/A")
                self.assertEqual(s["Required switch"], "true")
            else:
                self.assertEqual(s["Action"], "Generate reply")
                self.assertEqual(s["Spoken language"], "English")
                self.assertTrue(len(s["Text or prompt"]) > 10)
        for header, rows in ((rh, rules), (sh, steps)):
            output = render(header, rows)
            self.assertEqual(len(output.splitlines()), len(rows) + 2)
            for line in output.splitlines():
                self.assertEqual(len(line.strip("|").split("|")), len(header))
        return rules, steps

    def test_quiz_tarot_and_chat_variants(self):
        rules, _ = self.check_variant(["R01", "R02", "R03"])
        self.assertEqual([r["Rule ID"] for r in rules], ["R01", "R02", "R03"])
        self.assertNotEqual(rules[0]["Acknowledgement"], "EMPTY")
        self.assertNotEqual(rules[1]["Acknowledgement"], "EMPTY")
        self.assertEqual(rules[2]["Acknowledgement"], "EMPTY")

    def test_quiz_only(self):
        _, steps = self.check_variant(["R01"])
        self.assertEqual([int(s["Wait seconds"]) for s in steps], [20, 20, 20, 0])

    def test_tarot_only_no_builtin_tarot_read(self):
        _, steps = self.check_variant(["R02"])
        self.assertEqual(steps[0]["Action"], "Switch template")
        self.assertEqual(steps[0]["Template category"], "demo_draw")
        self.assertEqual([int(s["Wait seconds"]) for s in steps], [0, 20, 0])
        self.assertNotIn("tarot.read", [s["Capability"] for s in steps])

    def test_chat_only(self):
        _, steps = self.check_variant(["R03"])
        self.assertEqual([int(s["Wait seconds"]) for s in steps], [0])

    def test_none(self):
        self.check_variant([])

    def test_substring_not_exact(self):
        actual = {x: "quiz" in x for x in ["quiz", "quiz1", "myquiz", "hello"]}
        self.assertEqual(actual, {"quiz": True, "quiz1": True, "myquiz": True, "hello": False})

    def test_indexer_spoken_detail_hash_and_inline_emotion_rejection(self):
        mod = load_indexer()
        en = mod.index_script("Hello.\nAgain.\n[Configuration | U01 end] END")
        zh = mod.index_script("你好。\n【配置说明｜U01结束】结束")
        self.assertEqual(en["status"], "OK")
        self.assertEqual(zh["status"], "OK")
        self.assertEqual(en["sections"][0]["spoken_end"], 2)
        self.assertEqual(zh["sections"][0]["spoken_end"], 1)
        self.assertEqual([d["line_number"] for d in en["spoken_lines_detail"]], [1, 2])
        self.assertEqual([d["unit"] for d in en["spoken_lines_detail"]], ["U01", "U01"])
        self.assertEqual(len(en["source_hash"]), 64)

        bad = mod.index_script("Hello [happy]\n[Configuration | U01 end] END")
        self.assertEqual(bad["status"], "ERROR")

        pro = mod.index_script("Welcome tonight.\nStay awhile.", prologue=True)
        self.assertEqual(pro["status"], "OK")
        self.assertEqual(pro["spoken_lines"], 2)
        bad_pro = mod.index_script("Welcome.\n[Configuration | U01 end] END", prologue=True)
        self.assertEqual(bad_pro["status"], "ERROR")


if __name__ == "__main__":
    unittest.main()
