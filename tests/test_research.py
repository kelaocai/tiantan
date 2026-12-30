"""Offline contracts for evidence, model references, issue drafts and the reader."""

import copy
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import atlas, research


class ResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = research.read(atlas.ATLAS / "catalog.json")
        cls.plates = {p["id"]: p for p in cls.catalog["items"]}
        cls.motifs = {r["id"] for r in research.read(atlas.ATLAS / "motifs/notes.json")["items"]}
        cls.questions = {p.stem: research.read(p) for p in sorted(research.RESEARCH.glob("questions/*.json"))}
        cls.refs = research.references(atlas.PRIVATE)
        cls.parts = research.hall_parts()
        cls.profile, cls.dims = research.model_tables()

    def validate(self, records):
        with patch.object(research, "hall_parts", return_value=self.parts):
            return research.validate(records, self.plates, self.motifs, self.refs, atlas.PRIVATE, self.dims)

    def test_evidence_and_translations(self):
        slots = self.validate(self.questions)
        self.assertTrue({f"QN-{n:03d}" for n in range(1, 7)} <= self.questions.keys())
        statuses = {c["status"] for q in self.questions.values() for c in q["claims"]}
        self.assertEqual(statuses, research.STATUS.keys())
        for key, q in self.questions.items():
            self.assertTrue(all(1 <= slots[s] <= 91 for s in q["shots"]))
            self.assertEqual(q["id"], key)
            self.assertIn(q["status"], {c["status"] for c in q["claims"]})
            pairs = [q[field] for field in ("short", "title", "summary", "model", "period")]
            pairs += [c[field] for c in q["claims"] for field in ("heading", "text")]
            pairs += q["needs"] + [h["note"] for h in q["history"]]
            for zh, en in pairs:
                self.assertRegex(zh, r"[\u3400-\u9fff]")
                self.assertRegex(en, "[A-Za-z]")
        self.assertEqual(
            research.STATUS.keys(),
            set(research.read(research.RESEARCH / "schema.json")["$defs"]["status"]["enum"]),
        )

    def test_terraces_steps_floor_and_tip_are_distinct(self):
        d = self.questions["QN-001"]["dimensions"]
        level = sum(d["tiers"])
        self.assertAlmostEqual(level, 5.2)
        self.assertAlmostEqual(d["floor"] - level, 0.52)
        self.assertAlmostEqual(level + 3 * d["step"] - d["floor"], 0.002)
        self.assertAlmostEqual(d["tip"] - level, 31.6)
        self.assertEqual(self.profile["altar"], [45.15, 39.65, 34.10])
        self.assertEqual(d["floor"], self.dims["QN-001"]["floor"])
        self.assertIn("STEPS", self.refs)
        self.assertIn("HALL", self.refs)

    def test_source_links_still_point_to_the_documented_operations(self):
        # These expressions live inside scene functions, outside the literal tables.
        # Moving the code should also prompt a review of the line references.
        def fragment(key):
            anchor = self.refs[key]["url"].split("/blob/main/")[1]
            name, start, end = re.fullmatch(r"(.+)#L(\d+)-L(\d+)", anchor).groups()
            lines = (research.ROOT / name).read_text(encoding="utf-8").splitlines()
            return re.sub(r"\s+", "", "".join(lines[int(start) - 1 : int(end)]))

        levels = self.questions["QN-001"]["dimensions"]
        self.assertIn("forjinrange(3)", fragment("STEPS"))
        self.assertRegex(fragment("STEPS"), r"z\+j\*0?\.174\),[^,]+,0?\.174,")
        self.assertIn("H=5.72", fragment("HALL"))
        self.assertIn("(34.10,1.82)", fragment("TREAD"))
        self.assertIn("q.box((0,0,.058),(r*2.68,r*2.68,.116)", fragment("POST"))
        self.assertIn("z+.526", fragment("STEPS"))
        self.assertIn("(0,2.237)", fragment("FINIAL"))
        self.assertIn("T(0,0,28.59)@S(1,1,2.49/2.237)", fragment("TIP"))
        self.assertAlmostEqual(levels["floor"] + 28.59 + 2.49, levels["tip"])
        self.assertIn(".39*u+.61*max(0,u)**p", fragment("ROOF"))
        self.assertIn("water(2ifkind==\"yuan\"elsestyle)", fragment("OUTLET"))

    def test_distinguish_transcriptions_from_interpretation(self):
        q = self.questions
        self.assertEqual(q["QN-001"]["status"], "conflict")
        self.assertIn("open", {c["status"] for c in q["QN-001"]["claims"]})
        for pair, tokens in [
            (q["QN-002"]["claims"][0]["text"], ["2006", "30–31"]),
            (q["QN-004"]["claims"][0]["text"], ["00000745", "116", "117"]),
            (q["QN-006"]["claims"][0]["text"], ["JS04-069", "Estimated Date"]),
        ]:
            for text in pair:
                for token in tokens:
                    self.assertIn(token, text)
        self.assertIn("A01", q["QN-003"]["claims"][0]["refs"])
        self.assertEqual(self.plates["A01"]["image"]["origin"], "E125")
        self.assertEqual(self.refs["T07PAGE"]["url"], self.plates["T07"]["document"])

    def test_catalogues_are_locators_and_ambiguous_heights_stay_out_of_the_sum(self):
        for key, locator, token in [
            ("QN-002", "GAZETTEER", "7200054925"),
            ("QN-003", "SURVEYBOOK", "9787112245604"),
        ]:
            claims = self.questions[key]["claims"]
            row = next(c for c in claims if locator in c["refs"])
            self.assertTrue(all(token in lang for lang in row["text"]))
        q = self.questions["QN-001"]
        april = next(c for c in q["claims"] if "APRIL" in c["refs"])
        self.assertEqual(april["status"], "conflict")
        readings = research.read(research.RESEARCH / "readings.json")[q["id"]]
        self.assertNotIn("APRIL", [r["source"] for r in readings if r["span"] == "ground.tip"])

    def test_historical_locators_do_not_become_metric_survey_data(self):
        # File sequence and printed page numbers differ in both bound editions.
        scans = {
            "BP10": ("NLC416-01jh000981-15", 171),
            "BP11": ("NLC416-01jh000981-15", 172),
            "REPRINT": ("SSID-12418200", 187),
            "EDICT": ("SSID-10096037", 91),
            "QING1": ("CADAL02088210", 19),
            "QING3": ("CADAL02088210", 71),
        }
        for key, (scan, image) in scans.items():
            url = self.refs[key]["url"]
            self.assertIn("File:" + scan + "_", url)
            self.assertTrue(url.endswith(f"?page={image}"), key)
        for name in ("QING-REBUILD.md", "QING-REBUILD.en.md"):
            text = (atlas.ATLAS / name).read_text(encoding="utf-8")
            for key in (*scans, "FIG18", "PRESS05", "PRESS25", "SCAN23", "SCAN24"):
                self.assertIn(self.refs[key]["url"], text)
        readings = research.read(research.RESEARCH / "readings.json")
        non_metric = {*scans, "M05", "FIG18", "PRESS05", "PRESS24", "PRESS25", "SCAN23", "SCAN24"}
        for rows in readings.values():
            self.assertFalse(non_metric.intersection(r["source"] for r in rows))

    def test_reproductions_and_conflicting_exhibit_reports_stay_together(self):
        def claims(i):
            return self.questions[f"QN-{i:03}"]["claims"]

        for i in (1, 5):
            table = next(c for c in claims(i) if "BP11" in c["refs"])
            self.assertIn("REPRINT", table["refs"])
        reports = next(c for c in claims(4) if "PRESS24" in c["refs"])
        self.assertIn("PRESS25", reports["refs"])
        self.assertEqual(reports["status"], "conflict")
        for i in (3, 4):
            question = self.questions[f"QN-{i:03}"]
            self.assertIn("M05", question["plates"][2:])
            self.assertEqual(question["status"], "inferred")

    def test_hall_elevation_is_one_link_only_plate_with_two_open_readings(self):
        plate = self.plates["M06"]
        self.assertEqual(plate["source"], "https://mp.weixin.qq.com/s/d2IigO335K_fsxJxx6OWyQ")
        self.assertEqual(plate["size"], [1280, 960])
        self.assertNotIn("image", plate)
        self.assertFalse(plate["date"])  # The publication dates do not date the drawing.
        self.assertTrue(all("057" in title for title in plate["title"]))
        self.assertNotEqual(plate["source"], self.plates["M01"]["source"])
        index = research.read(research.RESEARCH / "locators.json")
        guides = research.source_locators(self.questions, self.plates, index, atlas.PRIVATE)
        linked = {key for key, q in self.questions.items() if "M06" in q["plates"]}
        self.assertEqual(linked, {"QN-001", "QN-003"})
        for key, slug, value in (("QN-001", "levels-057", "0.480"), ("QN-003", "width-057", "30882")):
            q = self.questions[key]
            self.assertIn("M06", q["plates"][2:])
            entry, = (r for r in guides[key] if "M06" in r["refs"])
            self.assertEqual(entry["id"], slug)
            self.assertEqual(entry["refs"], ["M06", "SURVEYBOOK"])
            self.assertEqual(q["claims"][entry["claim"]]["status"], "open")
            for i in (0, 1):
                self.assertIn(value, entry["finding"][i])
                self.assertIn("057", entry["where"][i])
                self.assertTrue(entry["limit"][i])
        readings = research.read(research.RESEARCH / "readings.json")
        for rows in readings.values():
            self.assertFalse({"M06", "SURVEYBOOK"} & {r["source"] for r in rows})
        for name in ("QING-REBUILD.md", "QING-REBUILD.en.md"):
            note = (atlas.ATLAS / name).read_text(encoding="utf-8")
            self.assertIn(plate["source"], note)
            self.assertIn(self.refs["SURVEYBOOK"]["url"], note)
            self.assertIn("9787112245604", note)
            self.assertIn("0.480", note)
            self.assertIn("30882", note)

    def test_mound_and_roof_numbers(self):
        mound = self.questions["QN-002"]["dimensions"]
        self.assertAlmostEqual(sum(mound["tiers"]), 5.17)
        self.assertEqual(mound["reported"], 5.71)
        self.assertEqual(self.profile["mound"], [54.91 / 2, 39.31 / 2, 23.65 / 2])
        self.assertEqual(
            self.questions["QN-003"]["dimensions"]["radii"], [r[0] for r in self.profile["roofs"]]
        )

    def test_model_comparisons_use_whole_millimetres(self):
        readings = research.read(research.RESEARCH / "readings.json")
        result = research.comparisons(self.questions, self.refs, readings)
        hall = result["QN-001"]["levels"]
        self.assertEqual(
            hall,
            {
                "ground": 0,
                "lower": 1690,
                "middle": 3380,
                "upper": 5200,
                "floor": 5720,
                "tread": 5722,
                "tip": 36800,
            },
        )
        self.assertEqual(hall["tread"] - hall["floor"], 2)
        self.assertEqual(hall["tip"] - hall["upper"], 31600)
        self.assertEqual(
            result["QN-002"]["levels"],
            {"ground": 0, "lower": 1670, "middle": 3300, "upper": 5170},
        )
        self.assertEqual(
            result["QN-003"]["radii"],
            {
                "lower": [16360, 14390],
                "middle": [13630, 12390],
                "upper": [10380, 9302],
            },
        )
        self.assertEqual(set(result), {"QN-001", "QN-002", "QN-003"})
        raw = (atlas.ATLAS / "research/records.js").read_text(encoding="utf-8")
        self.assertEqual(
            json.loads(raw.split(" = ", 1)[1].rstrip(";\n"))["comparisons"], result
        )

    def test_publications_keep_their_precision_and_scope(self):
        records = research.read(research.RESEARCH / "readings.json")

        def rows(key, span):
            return [
                (r["source"], r["metres"], r["type"])
                for r in records[key]
                if r["span"] == span
            ]

        self.assertEqual(
            rows("QN-001", "ground.upper"),
            [
                ("A", "5.2", "published"),
                ("F", "6", "published"),
                ("TRAVEL", "5.6", "published"),
            ],
        )
        self.assertEqual(
            rows("QN-001", "ground.tip"),
            [
                ("A", "36.8", "published"),
                ("PARK", "38", "approximate"),
            ],
        )
        self.assertEqual(rows("QN-001", "upper.tip"), [("A", "31.6", "published")])
        self.assertFalse(rows("QN-001", "upper.floor"))
        self.assertFalse(rows("QN-001", "floor.tread"))
        self.assertEqual(
            rows("QN-002", "ground.upper"),
            [
                ("Y", "5.17", "published"),
                ("M", "5.71", "quotation"),
            ],
        )
        for span, value in zip(
            ("ground.lower", "lower.middle", "middle.upper"), ("1.67", "1.63", "1.87")
        ):
            self.assertEqual(rows("QN-002", span), [("Y", value, "published")])

    def test_invalid_comparisons_do_not_reach_the_reader(self):
        for key, idx, field, value in [
            ("QN-001", 0, "metres", 5.2),
            ("QN-001", 0, "metres", "5.2000"),
            ("QN-001", 1, "source", "A"),
            ("QN-001", 1, "source", "Y"),
            ("QN-001", 1, "scope", ["部位", ""]),
            ("QN-001", 4, "type", "published"),
            ("QN-002", 1, "type", "published"),
            ("QN-002", 1, "metres", "5.17"),
            ("QN-002", 0, "span", "ground.tip"),
            ("QN-002", 0, "span", "upper.ground"),
            ("QN-002", 0, "span", "upper.upper"),
        ]:
            with (
                self.subTest(key=key, field=field, value=value),
                self.assertRaises(ValueError),
            ):
                readings = research.read(research.RESEARCH / "readings.json")
                readings[key][idx][field] = value
                research.comparisons(self.questions, self.refs, readings)

    def test_reject_unreviewed_model_drift(self):
        for key, update in [
            ("QN-001", {"unit": "cm"}),
            ("QN-001", {"step": 0.173}),
            ("QN-001", {"floor": 5.20}),
            ("QN-001", {"tip": 38}),
            ("QN-002", {"tiers": [1.67, 1.63, 2.41]}),
            ("QN-002", {"reported": 5.17}),
            ("QN-003", {"radii": [10.38, 13.63, 16.36]}),
            ("QN-004", {"unit": "m"}),
        ]:
            with self.subTest(key=key, update=update), self.assertRaises(ValueError):
                d = self.questions[key].get("dimensions", {}) | update
                research.validate_dimensions(key, d, self.dims)

    def test_reject_incomplete_or_private_evidence(self):
        for field, value in [
            ("title", ["祈年殿", ""]),
            ("period", ["仅中文"]),
            ("needs", []),
            ("model", ["本地图片", "file:///tmp/photo.tif"]),
            ("claims", []),
            ("status", "certain"),
            ("history", []),
            ("shots", ["unknown"]),
            ("motifs", ["X.99"]),
            ("plates", ["E117", "E117"]),
            ("issue", True),
            ("id", "QN-100"),
            ("extra", "unreviewed"),
        ]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.validate(self.questions | {"QN-001": self.questions["QN-001"] | {field: value}})
        d = copy.deepcopy(self.questions)
        d["QN-001"]["claims"][0]["refs"] = ["UNKNOWN"]
        with self.assertRaisesRegex(ValueError, "evidence"):
            self.validate(d)
        d = copy.deepcopy(self.questions)
        d["QN-002"]["history"] *= 2
        d["QN-002"]["history"][0] = {"date": "2099-01-01", "note": ["原始", "Original"]}
        with self.assertRaisesRegex(ValueError, "chronology"):
            self.validate(d)

    def test_never_preview_a_link_only_plate(self):
        self.assertNotIn("image", self.plates["C33"])
        self.assertIn("C33", self.questions["QN-006"]["plates"][2:])
        for plates in ([], ["I007"], ["C33", "I007"], ["I008", "C34"]):
            q = self.questions["QN-006"] | {"plates": plates}
            with self.subTest(plates=plates), self.assertRaisesRegex(ValueError, "preview rights"):
                self.validate(self.questions | {"QN-006": q})

    def test_model_links_resolve_to_the_correct_part(self):
        self.assertEqual(len(self.parts), 39294)
        self.assertEqual(self.parts[self.questions["QN-001"]["studio"]["part"]][1], "殿前踏跺")
        d = copy.deepcopy(self.questions)
        d["QN-003"]["studio"]["part"] = d["QN-004"]["studio"]["part"]
        with self.assertRaisesRegex(ValueError, "part"):
            self.validate(d)
        d["QN-003"]["studio"]["part"] = "p-00000000000000-00"
        with self.assertRaises(ValueError):
            self.validate(d)

    def test_drafts_and_explicit_discussion_switch(self):
        slots = self.validate(self.questions)
        details = research.read(research.RESEARCH / "details.json")
        for question in self.questions.values():
            draft = research.draft(question | {"issue": None}, self.refs, self.plates, slots, details)
            self.assertIn("Discussion pending review", draft)
            self.assertNotIn("/issues/", draft)
            self.assertNotIn("&region=", draft)
            self.assertNotIn("&compare=", draft)
            self.assertNotRegex(draft, atlas.PRIVATE)
            self.assertIn(question["title"][1], draft)
            self.assertIn(question["title"][0], draft)
            linked = research.draft(question | {"issue": 113}, self.refs, self.plates, slots, details)
            self.assertIn(research.REPO + "/issues/113)", linked)
            for lang in ("en", "zh"):
                link = f"{research.WEB}research/?lang={lang}#{question['id']}"
                self.assertIn(link, linked)
                self.assertNotIn(link, draft)
            self.assertNotIn("pending review", linked)
        repeated = {k: v | {"issue": 113} for k, v in self.questions.items()}
        with self.assertRaisesRegex(ValueError, "discussion"):
            self.validate(repeated)

    def test_active_topics_match_both_directories(self):
        for lang, page in [("zh", "README.zh-CN.md"), ("en", "README.md")]:
            text = (research.RESEARCH / page).read_text(encoding="utf-8")
            for key, q in self.questions.items():
                if q["issue"] is None:
                    continue
                with self.subTest(lang=lang, topic=key):
                    rows = [row for row in text.splitlines() if row.startswith(f"| [{key}]")]
                    self.assertEqual(len(rows), 1)
                    self.assertIn(f"({research.WEB}research/?lang={lang}#{key})", rows[0])
                    self.assertIn(f"[#{q['issue']}]({research.REPO}/issues/{q['issue']})", rows[0])
                    self.assertIn(q["title"][int(lang == "en")], rows[0])

    def test_examples_in_guides_and_published_discussions_match_the_previews(self):
        details = research.read(research.RESEARCH / "details.json")
        for lang, page in [("zh", "README.zh-CN.md"), ("en", "README.md")]:
            guide = (research.RESEARCH / page).read_text(encoding="utf-8")
            home = (research.ROOT / ("README.md" if lang == "zh" else "README.en.md")).read_text(encoding="utf-8")
            for key, q in self.questions.items():
                if not q["issue"]:
                    continue
                issue = (research.RESEARCH / "issues" / (key + ".md")).read_text(encoding="utf-8")
                if key in ("QN-001", "QN-002", "QN-003"):
                    self.assertIn(f"?lang={lang}&compare=", issue)
                    continue
                if key not in ("QN-004", "QN-005", "QN-006"):
                    continue
                plate = q["plates"][0]
                item = details[plate]
                area = ".".join([plate, item["version"], *map(str, item["box"])])
                target = f"{research.WEB}research/?lang={lang}&region={area}#{key}"
                self.assertIn(target, issue)
                self.assertIn(target, guide)
                if key == "QN-005":
                    self.assertIn(target, home)

    def test_citable_details_are_pinned_to_credited_previews(self):
        areas = research.read(research.RESEARCH / "details.json")
        selected = research.photo_details(self.questions, self.plates, areas, atlas.PRIVATE)
        self.assertTrue({"E117", "E119", "E125", "E171", "F120", "F126", "F127", "I007", "I008"} <= set(selected))
        for key, area in selected.items():
            image = self.plates[key]["image"]
            self.assertEqual(area["version"], image["imagesHash"][:12])
            self.assertNotEqual(area["version"], image["thumbsHash"][:12])
            self.assertTrue(image["licenseUrl"] and image["author"])
        self.assertNotIn("C33", selected)
        self.assertNotIn("C34", selected)

    def test_detail_rejects_foreign_images_stale_versions_and_invalid_coordinates(self):
        row = research.read(research.RESEARCH / "details.json")["F127"]

        def checked(item, key="F127"):
            return research.photo_details(self.questions, self.plates, {key: item}, atlas.PRIVATE)

        for key in ("C33", "F125", "I006", "../I007"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                checked(row, key)
        for box in ([True, 0, 96, 72], [0, 1.5, 96, 72], [-1, 0, 96, 72], [0, -1, 96, 72],
                    [0, 0, 96, 71], [0, 0, 4, 3], [0, 0, 9600, 7200],
                    [1953, 0, 96, 72], [0, 1465, 96, 72], [96, 72]):
            with self.subTest(box=box), self.assertRaises(ValueError):
                checked(row | {"box": box})
        checked(row | {"box": [1952, 1464, 96, 72]})
        for invalid in ({"version": "000000000000"}, {"label": ["缺英文", ""]},
                        {"label": ["<b>", "test"]}, {"origin": "unreviewed"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                checked(row | invalid)

    def test_guides_follow_the_cited_claim_and_preserve_open_questions(self):
        rows = research.read(research.RESEARCH / "locators.json")
        guides = research.source_locators(self.questions, self.plates, rows, atlas.PRIVATE)
        self.assertEqual(guides.keys(), self.questions.keys())
        slots = self.validate(self.questions)
        for key, entries in guides.items():
            q = self.questions[key]
            for row in entries:
                claim = q["claims"][row["claim"]]
                self.assertLessEqual(set(row["refs"]), set(claim["refs"]))
                self.assertNotIn("status", row)
            draft = research.draft(q | {"issue": None}, self.refs, self.plates, slots, locators=entries)
            self.assertNotIn("&entry=", draft)
            if q["issue"]:
                issue = (research.RESEARCH / "issues" / f"{key}.md").read_text(encoding="utf-8")
                for lang in ("en", "zh"):
                    link = f"{research.WEB}research/?lang={lang}&entry={entries[0]['id']}#{key}"
                    self.assertIn(link, issue)

        bracket = {e["id"]: e for e in guides["QN-004"]}
        self.assertEqual([bracket[k]["columns"] for k in ("lower", "middle", "upper")],
                         [[4, 5], [5], [5, 6]])
        claims = self.questions["QN-004"]["claims"]
        self.assertEqual(claims[bracket["labels"]["claim"]]["refs"], ["WOOD"])
        self.assertEqual(claims[bracket["exhibit"]["claim"]]["status"], "conflict")
        for key, status in (("QN-001", "verified"), ("QN-005", "open")):
            table = next(r for r in guides[key] if "BP11" in r["refs"])
            self.assertEqual(self.questions[key]["claims"][table["claim"]]["status"], status)
        self.assertEqual(guides["QN-006"][0]["refs"], ["C33"])

    def test_published_source_links_resolve_in_the_requested_language(self):
        guides = research.read(research.RESEARCH / "locators.json")
        valid = {key: {r["id"] for r in entries} for key, entries in guides.items()}
        root = research.RESEARCH.parent
        targets = set()
        for lang, suffix, atlas_suffix in (("zh", ".zh-CN", ""), ("en", "", ".en")):
            seen = set()
            for page in (root / f"README{atlas_suffix}.md", research.RESEARCH / f"README{suffix}.md",
                         atlas.ATLAS / f"QING-REBUILD{atlas_suffix}.md"):
                data = page.read_text(encoding="utf-8")
                matches = re.findall(r"research/\?lang=(\w+)&entry=([^#)]+)#(QN-\d{3})", data)
                self.assertTrue(matches, page)
                for locale, entry, key in matches:
                    self.assertEqual(lang, locale, page)
                    self.assertIn(entry, valid[key], page)
                    seen.add((key, entry))
            if targets:
                self.assertEqual(seen, targets)
            targets = seen

    def test_design_role_and_repair_lead_do_not_become_measurements(self):
        self.assertTrue(self.refs["LEI"]["url"].endswith("u5de202f76fc9d.pdf#page=11"))
        self.assertEqual(self.refs["N"]["url"], research.read(research.ROOT / "sources.json")["N"]["url"])
        for name in ("QING-REBUILD.md", "QING-REBUILD.en.md"):
            supplement = (atlas.ATLAS / name).read_text(encoding="utf-8")
            for source in ("N", "LEI"):
                self.assertIn(self.refs[source]["url"], supplement)
        readings = research.read(research.RESEARCH / "readings.json")
        self.assertFalse({"N", "LEI"} & {r["source"] for records in readings.values() for r in records})
        for key, source, state in (("QN-001", "N", "open"), ("QN-004", "LEI", "verified")):
            claim = next(c for c in self.questions[key]["claims"] if c["refs"] == [source])
            self.assertEqual(claim["status"], state)

    def test_guides_reject_ambiguous_or_unrelated_sources(self):
        row = research.read(research.RESEARCH / "locators.json")["QN-001"][0]
        for bad in ({"wrong": [row]}, {"QN-001": []}, {"QN-001": [row, row]}, {"QN-004": [row]}):
            with self.assertRaises(ValueError):
                research.source_locators(self.questions, self.plates, bad, atlas.PRIVATE)
        for change in ({"refs": []}, {"refs": ["BP11", "BP11"]}, {"refs": ["BP11", "SCAN23"]},
                       {"label": ["缺译文"]}, {"where": ["<a>", "locator"]}, {"id": "x&lang=zh"},
                       {"limit": ["其一", ""]}, {"finding": ["私有", "file:///private/photo"]},
                       {"status": "verified"}, {"url": "https://example.com"}, {"columns": [1]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                research.source_locators(self.questions, self.plates, {"QN-001": [row | change]}, atlas.PRIVATE)
        q = copy.deepcopy(self.questions["QN-001"])
        q["claims"].extend([{"refs": row["refs"]}, {"refs": row["refs"]}])
        with self.assertRaisesRegex(ValueError, "one claim"):
            research.source_locators({q["id"]: q}, self.plates, {q["id"]: [row]}, atlas.PRIVATE)

    def test_guides_reject_uncredited_pairs_and_impossible_columns(self):
        raw = research.read(research.RESEARCH / "locators.json")
        row = next(e for e in raw["QN-003"] if "pair" in e)
        for ids in (["A02"], ["A02", "A02"], ["J6352", "M05"], ["J6352", "E119"]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                failed = {"QN-003": [row | {"pair": ids}]}
                research.source_locators(self.questions, self.plates, failed, atlas.PRIVATE)
        bad = copy.deepcopy(self.plates)
        bad["J6352"]["image"].pop("licenseUrl")
        with self.assertRaises(ValueError):
            research.source_locators(self.questions, bad, raw, atlas.PRIVATE)
        row = raw["QN-004"][0]
        for cols in ([], [0], [10], [True], [4.0], [4, 4], [4, 6], [5, 4]):
            with self.subTest(cols=cols), self.assertRaises(ValueError):
                failed = {"QN-004": [row | {"columns": cols}]}
                research.source_locators(self.questions, self.plates, failed, atlas.PRIVATE)

    def test_public_bundle_is_offline_and_in_sync(self):
        files = research.build(self.catalog, True, atlas.PRIVATE)
        self.assertEqual(set(files), {"research/" + x for x in (*research.STATIC, "records.js")})
        page = (atlas.ATLAS / "research/index.html").read_text(encoding="utf-8")
        self.assertIn("form-action 'none'", page)
        self.assertNotRegex(page, r'<(?:script|link|img) [^>]*(?:src|href)="https?:')
        self.assertNotIn("<form", page)
        raw = (atlas.ATLAS / "research/records.js").read_text(encoding="utf-8")
        self.assertNotRegex(raw, atlas.PRIVATE)
        payload = json.loads(raw.removeprefix("window.OPEN_RESEARCH = ").strip().removesuffix(";"))
        self.assertEqual(payload["questions"], list(self.questions.values()))
        self.assertEqual(payload["details"], research.read(research.RESEARCH / "details.json"))
        self.assertIn('src="detail.js"', page)
        self.assertLess(page.index('src="locator.js"'), page.index('src="research.js"'))
        self.assertEqual(payload["locators"], research.source_locators(
            self.questions, self.plates, research.read(research.RESEARCH / "locators.json"), atlas.PRIVATE
        ))
        studio = (research.STUDIO / "index.html").read_text(encoding="utf-8")
        topics = json.loads(
            re.search(r'id="research-links" type="application/json">(.*?)</script>', studio)[1]
        )
        self.assertEqual([r["id"] for r in topics], [k for k, v in self.questions.items() if "studio" in v])

    def test_duplicate_keys_and_stale_drafts_are_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.json"
            path.write_text('{"issue": null, "issue": 1}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                research.read(path)
            with self.assertRaises(ValueError):
                research.emit(path, "unrelated", True)
            self.assertIn("null", path.read_text(encoding="utf-8"))
