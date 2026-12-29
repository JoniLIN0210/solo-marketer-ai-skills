"""Tests for the checks that ship with each skill. Run: python3 -m unittest discover -s tests"""
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"


def load(skill, script):
    spec = importlib.util.spec_from_file_location(script, ROOT / "skills" / skill / "scripts" / f"{script}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


article = load("report-to-article", "check_article")
batch = load("geo-publishing", "check_batch")
answers = load("geo-publishing", "score_answers")
translation = load("doc-localization", "check_translation")
send_list = load("email-list-builder", "check_list")
BRAND = "Kestrel Home Insights"


def text(path):
    return (EX / path).read_text(encoding="utf-8")


def said(problems):
    return " | ".join(m for _, m in problems)


class ArticleTest(unittest.TestCase):
    TABLE, SOURCE = text("report-to-article/verification-table.md"), text("report-to-article/source-report.md")

    def check(self, body, table=None):
        return article.check(body, table or self.TABLE, self.SOURCE, ["Global Pet Market Monitor"])

    def test_clean_article_passes(self):
        self.assertEqual(self.check(text("report-to-article/article-clean.md")), [])

    def test_invented_number_stops(self):
        self.assertIn("74% has no row", said(self.check("74% of owners plan to buy.")))

    def test_percent_is_not_confused_with_a_count(self):
        self.assertEqual(self.check("Data from 18 markets."), [])
        self.assertIn("6% has no row", said(self.check("6% of owners agree.")))

    def test_withheld_number_stops(self):
        self.assertIn("38% is on the withheld list", said(self.check("Chews took 38% of launches.")))

    def test_wider_scope_stops(self):
        self.assertIn('"worldwide" is not supported', said(self.check("41% of owners worldwide.")))

    def test_blocked_source_stops(self):
        self.assertIn("block-listed", said(self.check("Source: global pet market monitor.")))

    def test_gated_row_stops(self):
        self.assertIn('tier is "Gated"', said(self.check("", self.TABLE.replace("| Direct | Public |", "| Direct | Gated |", 1))))

    def test_unconfirmed_row_stops(self):
        self.assertIn('support is "To confirm"', said(self.check("", self.TABLE.replace("| Direct | Public |", "| To confirm | Public |", 1))))

    def test_wrong_page_stops(self):
        self.assertIn("p. 22 does not contain", said(self.check("", self.TABLE.replace("| p. 44 |", "| p. 22 |"))))

    def test_missing_page_stops(self):
        self.assertIn("not in the source", said(self.check("", self.TABLE.replace("| p. 44 |", "| p. 99 |"))))


class BatchTest(unittest.TestCase):
    FACTS = batch.read_csv(EX / "geo-publishing/brand-facts.csv")
    LOG = batch.read_csv(EX / "geo-publishing/publish-log.csv")

    def folder(self, name):
        return batch.check(sorted((EX / "geo-publishing" / name).glob("*.md")), self.FACTS, self.LOG, BRAND)

    def test_clean_batch_passes(self):
        self.assertEqual(self.folder("batch-clean"), [])

    def test_broken_batch_stops_for_each_reason(self):
        out = said(self.folder("batch-broken"))
        for reason in ("title repeats", "not in the approved facts: 500", "does not name the brand", "72 words", "without a public link", "nearly the same as 03"):
            self.assertIn(reason, out)

    def test_refused_fact_is_not_an_approved_fact(self):
        self.assertTrue(any("500" in f["statement"] and f["approved"] == "no" for f in self.FACTS))

    def test_different_questions_about_the_brand_are_not_repeats(self):
        self.assertLess(batch.similarity(f"What is {BRAND}?", f"What does {BRAND} offer?", BRAND), 0.6)

    def test_reworded_title_is_a_repeat(self):
        self.assertGreaterEqual(batch.similarity("How many pet owners buy calming products?", "How many pet owners buy calming products for their pets?", BRAND), 0.6)

    def test_chinese_titles(self):
        self.assertGreaterEqual(batch.similarity("宠物安抚用品市场有多大？", "宠物安抚用品的市场有多大", BRAND), 0.6)
        self.assertLess(batch.similarity("宠物安抚用品市场有多大？", "怎么选宠物行业的数据公司？", BRAND), 0.6)


class ScoreTest(unittest.TestCase):
    ROWS = answers.read(EX / "geo-publishing/answers.csv")

    def test_rates_are_split_by_question_type(self):
        out, ok = answers.score(self.ROWS)
        self.assertTrue(ok)
        self.assertIn("| Mention rate | 11% (1/9) | 33% (3/9) |", out)
        self.assertIn("| Accuracy rate | 25% (1/4) | 67% (4/6) |", out)

    def test_wrong_claims_are_ranked(self):
        self.assertIn("| Serves 500 clients | 2 | Third-party directory |", answers.score(self.ROWS)[0])

    def test_saved_scorecard_matches_the_data(self):
        self.assertEqual(answers.score(self.ROWS)[0], text("geo-publishing/scorecard.md"))

    def test_rounds_with_different_questions_are_not_compared(self):
        out, ok = answers.score(self.ROWS[:-1])
        self.assertFalse(ok)
        self.assertIn("Assistant C / Q5", out)


class TranslationTest(unittest.TestCase):
    GLOSSARY = [{"source_term": "pet wellness", "target_term": "宠物健康", "avoid": "宠物保健"}]

    def check(self, s, t):
        return said(translation.check(s, t, self.GLOSSARY))

    def test_chinese_units(self):
        self.assertEqual(self.check("6,000 owners", "6,000 人"), "")
        self.assertEqual(self.check("6,000 owners", "0.6 万人"), "")
        self.assertEqual(self.check("2.5 million units", "250 万件"), "")
        self.assertEqual(self.check("1.2 billion dollars", "12 亿美元"), "")
        self.assertIn("6,000 became 6 万", self.check("6,000 owners", "6 万人"))
        self.assertIn("2.5 million became 25 万", self.check("2.5 million units", "25 万件"))

    def test_months_and_spelled_numbers(self):
        self.assertEqual(self.check("In March 2026, six markets", "2026 年 3 月，6 个市场"), "")
        self.assertEqual(self.check("12 months", "十二个月"), "")
        self.assertEqual(self.check("COVID-19 effects", "新冠疫情的影响"), "")

    def test_full_width_digits(self):
        self.assertEqual(self.check("41% of owners", "４１％的人"), "")

    def test_percent_dropped(self):
        self.assertIn("18% became 18", self.check("up 18%", "增长 18"))

    def test_glossary(self):
        self.assertIn("translated as 宠物保健", self.check("Pet wellness", "宠物保健"))
        self.assertIn("should be 宠物健康", self.check("Pet wellness", "宠物"))

    def test_missing_paragraph(self):
        self.assertIn("translation has 1", self.check("One.\n\nTwo.", "一。"))

    def test_untranslated(self):
        self.assertIn("left untranslated", self.check("This was never translated.", "This was never translated."))


class SendListTest(unittest.TestCase):
    def check(self, *emails):
        d = EX / "email-list-builder"
        return said(send_list.check(list(emails), send_list.merge_contacts(send_list.read_rows(d / "contacts.csv")), send_list.read_email_set(d / "blocklist.csv"),
                                    send_list.read_email_set(d / "already_received.csv"), {"customer", "unsubscribed", "bounced"}, ["brand", "supplier", "manufacturer"]))

    def test_good_contact(self):
        self.assertEqual(self.check("ana.lopez@example.com"), "")

    def test_customer_found_in_an_older_row(self):
        self.assertIn("status customer in its history", self.check("dana.ito@example.com"))

    def test_same_person_twice(self):
        self.assertIn("appears 2 times", self.check("ana.lopez@example.com", " ANA.LOPEZ@example.com"))

    def test_stranger(self):
        self.assertIn("not in the master file", self.check("someone@example.com"))


class PackTest(unittest.TestCase):
    def test_demo_runs(self):
        r = subprocess.run([sys.executable, str(ROOT / "demo.py")], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_skill_has_a_check_an_eval_and_examples(self):
        for skill in (p.name for p in (ROOT / "skills").iterdir() if p.is_dir()):
            self.assertTrue(list((ROOT / "skills" / skill / "scripts").glob("check_*.py")), skill)
            self.assertTrue((ROOT / "evals" / f"{skill}.md").exists(), skill)
            self.assertTrue((EX / skill).is_dir(), skill)

    def test_links_between_files_work(self):
        import re
        broken = []
        for md in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)#\s]+)[^)]*\)", md.read_text(encoding="utf-8")):
                if not link.startswith(("http", "mailto")) and not (md.parent / link).exists():
                    broken.append(f"{md.relative_to(ROOT)} -> {link}")
        self.assertEqual(broken, [])


if __name__ == "__main__":
    unittest.main()
