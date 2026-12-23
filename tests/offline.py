"""Playwright checks of the standalone build. --story selects one flow; --file uses local HTML."""
import argparse
from datetime import datetime, date, timedelta
import json
import math
import tempfile
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET
import zipfile

HTML = Path(__file__).resolve().parents[1] / "dist/hyperactivitydisc.html"
# Representative browser flows, one TF per Story; the comprehensive exercise
# above stays the delivery regression. These checks are technical evidence,
# not a substitute for review or the human reading/acceptance tests.
STORY_CASES = {
    "US-010": "TF-025", "US-011": "TF-026", "US-012": "TF-031",
    "US-013": "TF-032", "US-014": "TF-054", "US-015": "TF-057",
    "US-016": "TF-037", "US-017": "TF-040", "US-018": "TF-042", "US-019": "TF-043",
    "US-020": "TF-045", "US-021": "TF-048", "US-022": "TF-038", "US-023": "TF-039",
    "US-024": "TF-046", "US-025": "TF-051", "US-026": "TF-088", "US-027": "TF-089", "US-028": "TF-090", "US-029": "TF-091", "US-030": "TF-092", "US-031": "TF-093",
}


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--file", action="store_true")
selection = parser.add_mutually_exclusive_group()
selection.add_argument("--story", choices=STORY_CASES)
selection.add_argument("--check", choices=["warning-geometry"])
parser.add_argument("--list-stories", action="store_true")
args = parser.parse_args()
FILE = args.file
URL = HTML.as_uri() if FILE else "http://localhost/"
NS = "{http://www.w3.org/2000/svg}"


def sample(n):
    return dict(schemaVersion=1,
                tracks=[dict(id=str(i), name=f"Spår {i}") for i in range(n)],
                actors=[dict(id=s, name=s) for s in ["X", "Y", "Z"]],
                activities=[dict(id=str(i), title=f"Plan <{i}> & test",
                                 startDate=f"2028-{1+i//5:02}-01",
                                 endDate=f"2028-{1+i//5:02}-20",
                                 priority="high", trackIds=[str(i % n)],
                                 actorIds=["X", "Y" if i % 2 else "Z"])
                            for i in range(50)],
                dependencies=[dict(id="link", fromId="0", toId="1")])


def exercise(p, allowed_navigation):
    def click(text):
        p.get_by_text(text, exact=True).first.click()

    def load(data):
        with p.expect_file_chooser() as picker:
            click("Öppna JSON")
        picker.value.set_files(dict(name="plan.json", mimeType="application/json",
                                    buffer=json.dumps(data).encode()))

    def save(confirm=True):
        with p.expect_download() as download:
            click("Spara JSON")
        saved = json.loads(download.value.path().read_text())
        if confirm and p.get_by_text("Bekräfta sparad fil", exact=True).count():
            click("Bekräfta sparad fil")
        return saved

    def export_svg(lines=None):
        click("Exportera SVG")
        if lines is not None:
            p.get_by_label("Visa samband i bilden", exact=True).set_checked(lines)
        with p.expect_download() as dl:
            click("Hämta SVG")
        raw = dl.value.path().read_text(encoding="utf-8")
        return raw, ET.fromstring(raw)

    def drag(selector, dx, dy, cancel=False):
        box = p.locator(selector).first.bounding_box()
        x, y = box["x"]+box["width"]/2, box["y"]+box["height"]/2
        p.mouse.move(x, y)
        p.mouse.down()
        p.mouse.move(x+dx, y+dy, steps=6)
        assert p.locator(".tooltip").is_visible()
        if cancel:
            p.keyboard.press("Escape")
        p.mouse.up()
        assert not p.locator("dialog").count()

    p.goto(URL)
    assert p.locator("#app").get_attribute("data-theme") == "dark"
    click("+ Nytt spår")
    p.get_by_label("Namn", exact=True).fill("Grupp A")
    click("Bekräfta")
    click("+ Ny aktivitet")
    p.locator("dialog input").first.fill('A <img> & "B"')
    p.get_by_placeholder("Ny aktör").fill("Kim")
    click("Bekräfta")
    click("☀ Ljust")
    p.get_by_label("Palett").select_option("coast")
    p.get_by_label("Typsnitt").select_option("georgia")
    light_raw, light_svg = export_svg()
    assert "Georgia" in light_svg.attrib.get("font-family", "")
    stripped_raw = light_raw.replace("http://www.w3.org/2000/svg", "")
    assert "http://" not in stripped_raw and "https://" not in stripped_raw
    assert not light_svg.findall(".//img") and not light_svg.findall(f".//{NS}img")
    light_bg = light_svg.find(f"{NS}rect").attrib.get("fill")
    assert '1   A <img> & "B"' in {node.text for node in light_svg.findall(f"{NS}text")}
    original = save(confirm=False)
    assert original["presentation"] == dict(themeMode="light", fontId="georgia", paletteId="coast")
    messages = []

    def dismiss(d):
        messages.append(d.message)
        d.dismiss()

    p.on("dialog", dismiss)
    # AVV-001 / TF-035: unconfirmed download must still protect unsaved work.
    load(sample(5))
    p.wait_for_timeout(100)
    assert p.locator(".activity").count() == 1 and messages and "Ersätt" in messages[-1]
    click("Bekräfta sparad fil")
    p.reload()
    load(original)
    p.locator(".edit-activity").first.click()
    p.locator("dialog input").first.fill("Fel")
    click("Avbryt")
    assert save() == original
    click("☾ Mörkt")
    _, dark_svg = export_svg()
    assert dark_svg.find(f"{NS}rect").attrib.get("fill") != light_bg
    messages.clear()
    bad = [sample(5) for _ in range(3)]
    bad[0]["activities"][1]["id"] = "0"
    bad[1]["activities"][1]["startDate"] = "2028-04-31"
    bad[2]["activities"][1]["trackIds"] = ["missing"]
    for invalid in [{"schemaVersion": 3}, {}, *bad, sample(5)]:
        load(invalid)
        p.wait_for_timeout(100)
        assert p.locator(".activity").count() == 1
    assert len(messages) == 6 and "Ersätt" in messages[-1]
    save()
    for n in (5, 10):
        data = sample(n)
        load(data)
        p.locator('[data-number="50"]').wait_for()
        assert p.locator("[data-number]").count() == 50
        assert p.locator("img").count() == 0
        assert "Datumavvikelse" in p.locator("aside").inner_text()
        click("Maj")
        assert p.locator("[data-number]").count() == 5
        click("Tillbaka")
        p.get_by_label("Period", exact=True).select_option("2")
        assert p.locator("[data-number]").count() == 15
        p.get_by_label("Period", exact=True).select_option("0")
        click("Exportera SVG")
        click("Avbryt")
        for shown, lines in [(True, False), (True, True), (False, True), (False, False)]:
            if shown != bool(p.locator("[marker-end]").count()):
                click("Visa samband" if shown else "Dölj samband")
            click("Exportera SVG")
            p.get_by_label("Visa samband i bilden", exact=True).set_checked(lines)
            with p.expect_download() as dl:
                click("Hämta SVG")
            svg = ET.parse(dl.value.path()).getroot()
            assert sorted(int(g.attrib["data-number"]) for g in svg.findall(f".//{NS}g[@data-number]")) == list(range(1, 51))
            assert bool(svg.findall(".//*[@marker-end]")) == lines
            labels = {node.text for node in svg.findall(f"{NS}text")}
            for i, a in enumerate(data["activities"]):
                assert f"{i+1}   "+a["title"] in labels
            assert bool(p.locator("[marker-end]").count()) == shown
        click("Visa samband")
        p.get_by_label("Period", exact=True).select_option("2")
        click("Exportera SVG")
        with p.expect_download() as dl:
            click("Hämta SVG")
        assert sorted(int(g.attrib["data-number"]) for g in ET.parse(dl.value.path()).getroot().findall(f".//{NS}g[@data-number]")) == list(range(16, 31))
        p.get_by_label("Period", exact=True).select_option("0")
        click("Gantt")
        assert p.locator("[data-number]").count() == 50
        click("Årshjul")
        print(f"50 activities, {n} tracks, both views and SVG variants OK")
    for mode in ["Årshjul", "Gantt"]:
        click(mode)
        selector = '[data-number="1"]'
        before = save()
        drag(selector+" > text", 24, 0, True)
        assert save() == before
        drag(selector+" > text", 24, 0)
        after = save()
        assert before["activities"][0]["startDate"] != after["activities"][0]["startDate"]
        assert before["activities"][1:] == after["activities"][1:]
        drag(selector+' [data-handle="end"]', 16, 0)
        assert save()["activities"][0]["endDate"] != after["activities"][0]["endDate"]
        resized = save()
        drag(selector+' [data-handle="start"]', 8, 0)
        assert save()["activities"][0]["startDate"] != resized["activities"][0]["startDate"]
        # Drop onto the adjacent track, retaining duration.
        first = save()["activities"][0]
        if mode == "Gantt":
            drag(selector+" > text", 0, 42)
        else:
            dx, dy = p.locator(selector+" > text").evaluate("""label => {
              const svg = label.ownerSVGElement;
              const center = svg.viewBox.baseVal.width / 2;
              const angle = Math.atan2(label.y.baseVal[0].value-center,label.x.baseVal[0].value-center);
              const step = svg.getScreenCTM().a * 24;
              return [-Math.cos(angle)*step, -Math.sin(angle)*step];
            }""")
            drag(selector+" > text", dx, dy)
        assert save()["activities"][0]["trackIds"] != first["trackIds"]
        load(data)
        p.locator('[data-number="1"]').wait_for()
        expect(p.locator(".activity").first).to_contain_text("2028-01-01")
        print(mode, "drag, both handles, track change, Esc OK")
    # Same-track pause plus a cross-track handoff.
    pause = sample(5)
    pause["activities"] = pause["activities"][:3]
    for i, (start, end) in enumerate([("05-01", "05-10"), ("05-14", "05-18"), ("06-01", "06-02")]):
        pause["activities"][i].update(startDate="2028-"+start, endDate="2028-"+end)
    pause["activities"][2]["trackIds"] = ["0"]
    pause["dependencies"].append(dict(id="pause", fromId="0", toId="2"))
    load(pause)
    expect(p.locator(".activity")).to_have_count(3)
    p.locator(".edit-activity").first.click()
    p.get_by_label("Prioritet", exact=True).select_option("low")
    click("Bekräfta")
    saved_pause = save()
    assert saved_pause["activities"][0]["priority"] == "low"
    assert saved_pause["dependencies"] == pause["dependencies"]
    for mode in ["Årshjul", "Gantt"]:
        click(mode)
        assert p.locator("[marker-end]").count() == 2
        click("Dölj samband")
        assert p.locator("[marker-end]").count() == 0
        click("Visa samband")
        assert save()["dependencies"] == pause["dependencies"]
    check_actor_tracks(p, click, load, save)
    check_shared_svg(p, click, load, save, allowed_navigation)
    check_hierarchy(p, click, load, save, messages)
    check_period_comparison(p, click, load, save)
    assert p.evaluate("localStorage.length") == 0


def check_actor_tracks(p, click, load, save):
    click("Årshjul")
    for order in ["XYZ", "XZY"]:
        shared = sample(5)
        shared["actors"] = [dict(id=x, name=x) for x in order]
        shared["activities"] = shared["activities"][:2]
        shared["activities"][0]["actorIds"] = ["X", "Y"]
        shared["activities"][1]["actorIds"] = ["X"]
        shared["dependencies"] = []
        load(shared)
        expect(p.locator(".activity")).to_have_count(2)
        before = save()
        click("Visa aktörsspår")
        assert p.locator(".shared-arc").count() == int(order == "XYZ")
        assert p.locator('[data-actor="Z"]').count() == 0
        assert p.locator('[data-number="1"]').count() == 2
        assert p.locator('[data-actor="X"]').count() == 2
        for actor in ["X", "Y", "X"]:
            p.get_by_label("Aktörsfokus").select_option(actor)
            assert p.locator(f'[data-actor="{actor}"]').first.get_attribute("opacity") is None
        click("Visa spår")
        assert save() == before
    for order in ["XYZ", "XZY"]:
        for count in (2, 3):
            data = sample(5)
            data["actors"] = [dict(id=x, name=x) for x in order]
            data["activities"] = data["activities"][:count + 1]
            data["dependencies"] = []
            for idx, item in enumerate(data["activities"]):
                item["actorIds"] = ["X", "Y"] if idx < count else ["X"]
            load(data)
            expect(p.locator(".activity")).to_have_count(count + 1)
            before = save()
            click("Visa aktörsspår")
            expected_joins = count if order == "XYZ" else 0
            expect(p.locator(".shared-arc")).to_have_count(expected_joins)
            assert p.locator('[data-actor="Z"]').count() == 0
            for i in range(count):
                expect(p.locator(f'[data-shared-id="{i}"]')).to_have_count(int(order == "XYZ"))
            assert p.locator(f'[data-shared-id="{count}"]').count() == 0
            for actor in ["X", "Y", "X"]:
                p.get_by_label("Aktörsfokus").select_option(actor)
                assert p.locator(f'[data-actor="{actor}"]').first.get_attribute("opacity") is None
            click("Visa spår")
            assert save() == before
    print("TF-037/087 actor focus, parallel shared arcs and JSON OK")


def check_shared_svg(p, click, load, save, allowed_navigation):
    click("Årshjul")
    raw_name = 'Gemensam <img src="https://example.invalid/probe"> & "B"'
    for order in ["XYZ", "XZY"]:
        data = sample(5)
        data["actors"] = [dict(id=actor, name=actor) for actor in order]
        data["activities"] = data["activities"][:1]
        data["activities"][0].update(title=raw_name, actorIds=["X", "Y"])
        data["dependencies"] = []
        load(data)
        before = save()
        click("Visa aktörsspår")
        expect(p.locator("[data-number]")).to_have_count(2)
        assert p.locator(".shared-arc").count() == int(order == "XYZ")
        click("Exportera SVG")
        click("Avbryt")
        assert save() == before
        click("Exportera SVG")
        with p.expect_download() as downloaded:
            click("Hämta SVG")
        raw = downloaded.value.path().read_bytes()
        page = ET.fromstring(raw)
        legend = [node.text for node in page.findall(f"{NS}text")]
        assert legend.count("1   " + raw_name) == 1
        assert legend.count("2028-01-01 – 2028-01-20 · Spår 0 · X, Y") == 1
        assert "Aktörsspår utifrån och in · " + " · ".join(order) in legend
        groups = page.findall(f".//{NS}g[@data-number]")
        assert [(g.get("data-number"), g.get("data-actor")) for g in groups] == [("1", "X"), ("1", "Y")]
        bridges = page.findall(f".//*[@data-shared-id]")
        assert len(bridges) == int(order == "XYZ")
        if bridges:
            assert bridges[0].tag == f"{NS}path" and bridges[0].get("data-shared-id") == "0"
        assert any(node.text == "1 aktiviteter" for node in page.iter(f"{NS}text"))
        for node in page.iter():
            assert node.tag.split("}")[-1].lower() not in ("img", "image", "script", "iframe", "foreignobject")
            assert not any(key.lower().startswith("on") or "http://" in val or "https://" in val
                           for key, val in node.attrib.items())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "shared-wheel.svg"
            path.write_bytes(raw)
            allowed_navigation.add(path.as_uri())
            tab = p.context.new_page()
            try:
                tab.goto(path.as_uri())
                expect(tab.locator("svg text").filter(has_text=raw_name)).to_have_count(1)
                expect(tab.locator("svg text").filter(has_text="Spår 0 · X, Y")).to_have_count(1)
                expect(tab.locator("[data-number]")).to_have_count(2)
                expect(tab.locator(".shared-arc")).to_have_count(int(order == "XYZ"))
                expect(tab.locator("img, image, script, iframe, foreignObject")).to_have_count(0)
            finally:
                tab.close()
        click("Visa spår")
        assert save() == before
    print("TF-051/061 shared SVG geometry, identity and text OK")


def check_hierarchy(p, click, load, save, messages):
    family = sample(5)
    family["activities"] = family["activities"][:4]
    load(family)
    expect(p.locator(".activity")).to_have_count(4)
    for number in [3, 4]:
        p.get_by_role("button", name=f"Redigera aktivitet {number}", exact=True).click()
        parent = p.get_by_label("Huvudaktivitet", exact=True)
        if number == 4:
            assert parent.locator('option[value="2"]').count() == 0
        parent.select_option("0")
        click("Bekräfta")
    assert p.locator(".child").count() == 2
    p.locator(".edit-activity").first.click()
    assert p.get_by_label("Huvudaktivitet", exact=True).count() == 0
    click("Avbryt")
    click("Dölj delaktiviteter (2)")
    assert p.locator("[data-number]").count() == 2
    click("Gantt")
    assert p.locator("[data-number]").count() == 2
    saved = save()
    assert [a["parentId"] for a in saved["activities"]] == [None, None, "0", "0"]
    assert saved["dependencies"] == family["dependencies"]
    click("Visa delaktiviteter (2)")
    assert p.locator("[data-number]").count() == 4
    invalid = json.loads(json.dumps(saved))
    invalid["activities"][3]["parentId"] = "2"
    load(invalid)
    p.wait_for_timeout(200)
    assert "HIERARCHY_DEPTH_EXCEEDED" in messages[-1]
    assert save() == saved
    p.reload()
    load(saved)
    p.locator(".child").first.wait_for()
    assert save() == saved
    print("TF-040/078 hierarchy, collapse, invalid import and reload OK")


def check_period_comparison(p, click, load, save):
    dates = sample(5)
    dates["activities"] = dates["activities"][:2]
    dates["activities"][0].update(startDate="2027-12-20", endDate="2028-01-10")
    dates["activities"][1].update(startDate="2028-03-30", endDate="2028-04-02")
    load(dates)
    expect(p.locator(".year")).to_have_value("2027")
    original = save()
    click("Jämför två år")
    assert p.locator(".comparison svg").count() == 2
    assert p.locator('[data-number="1"]').count() == 2
    click("Tillbaka till ett år")
    click("Gantt")
    period = p.get_by_label("Ganttperiod", exact=True)
    period.select_option("24")
    assert p.locator('[data-number="1"]').count() == 1
    assert p.locator("svg text").filter(has_text="Jan").count() == 2
    p.get_by_title("Nästa år").click()
    for span, label, values in [("month", "Månad", ["3", "4"]), ("quarter", "Kvartal", ["1", "2"])]:
        period.select_option(span)
        for value in values:
            p.get_by_label(label, exact=True).select_option(value)
            assert p.locator('[data-number="2"]').count() == 1
    period.select_option("year")
    assert save() == original
    print("TF-041/042/062 year comparison and Gantt periods OK")


def exercise_story(p, story, allowed_navigation):
    def click(text):
        p.get_by_text(text, exact=True).first.click()

    def load(data):
        with p.expect_file_chooser() as picker:
            click("Öppna JSON")
        picker.value.set_files(dict(name="plan.json", mimeType="application/json",
                                    buffer=json.dumps(data).encode()))

    def save(confirm=True):
        with p.expect_download() as download:
            click("Spara JSON")
        result = json.loads(download.value.path().read_text())
        if confirm and p.get_by_text("Bekräfta sparad fil", exact=True).count():
            click("Bekräfta sparad fil")
        return result

    raw_name = 'A <img src="https://example.invalid/probe"> & "B"'
    data = sample(5)
    data["activities"] = data["activities"][:2]
    data["activities"][0].update(title="Möte", startDate="2028-05-01", endDate="2028-05-10")
    data["activities"][1].update(title="Möte", startDate="2028-05-05", endDate="2028-05-15", trackIds=["0"])
    if story == "US-011":
        data["activities"][0].update(startDate="2028-03-30", endDate="2028-04-02")
        data["activities"] = data["activities"][:1]
        data["dependencies"] = []
    if story in ("US-012", "US-013"):
        data["activities"][0]["title"] = "A"
        data["activities"][1]["title"] = "B"
    if story == "US-012":
        data["activities"][0]["actorIds"] = ["X", "Y"]
        data["activities"][1]["actorIds"] = ["X", "Z"]
    if story == "US-023":
        data["activities"][0].update(title="A", actorIds=["X"])
        data["activities"][1].update(title="B", actorIds=["X"], trackIds=["1"], startDate="2028-05-10")
        data["dependencies"] = []
    if story == "US-013":
        data["activities"][0]["actorIds"] = ["X"]
        data["activities"][1]["actorIds"] = ["Y"]
    if story == "US-024":
        data["activities"][0].update(title=raw_name, startDate="2028-01-01", endDate="2028-01-30")
        data["activities"][1].update(startDate="2028-01-05", endDate="2028-01-10", parentId="0")
        data["activities"].extend([
            dict(id="shared", title="Gemensam", startDate="2028-10-01", endDate="2028-10-10",
                 priority="high", trackIds=["0", "1"], actorIds=["X", "Y"]),
            dict(id="cross-year", title="Årsskifte", startDate="2028-12-29", endDate="2029-01-05",
                 priority="normal", trackIds=["1"], actorIds=[]),
        ])
    if story == "US-026":
        data = sample(5)
        data["activities"][3].update(title="Årsdel", parentId="2")
        data["activities"][5].update(title="Årsdel låg", priority="low")
    if story == "US-027":
        data["activities"][0].update(title="Nyår", startDate="2021-01-01", endDate="2021-01-10")
        data["activities"][1].update(title="Vår", startDate="2021-05-05", endDate="2021-05-15")
    if story == "US-028":
        data = appearance_plan(5)
    if story == "US-031":
        data = sample(5)
        data["activities"] = data["activities"][:6]
        for i, a in enumerate(data["activities"]):
            a.update(title=["Förstudie", "Beslut", "Utveckling", "Lansering", "Uppföljning", "Budget"][i],
                     startDate=f"2028-{i+1:02}-02", endDate=f"2028-{i+1:02}-24",
                     actorIds=[["X"], ["Y"], ["X"], [], ["Z"], ["Z"]][i])
        data["dependencies"] = [dict(id=f"d{i}", fromId=str(i), toId=str(i+1)) for i in range(3)]
    if story == "US-030":
        data["activities"] = data["activities"][:1]
        data["activities"][0].update(startDate="2028-12-20", endDate="2028-12-25")
        data["dependencies"] = []
        p.clock.install(time=datetime(2028, 5, 7, 12))
        p.clock.pause_at(datetime(2028, 5, 7, 12, 1))
    else:
        p.clock.set_fixed_time(datetime(2028, 5, 7, 12))
    p.goto(URL)
    if story == "US-029":
        add = p.get_by_role("button", name="+ Ny aktivitet", exact=True)
        track = p.get_by_role("button", name="+ Nytt spår", exact=True)
        expect(add).to_be_visible()
        expect(add).to_be_disabled()
        track.click()
        p.get_by_label("Namn", exact=True).fill("Första")
        click("Bekräfta")
        expect(track).to_be_enabled()
        expect(add).to_be_enabled()
        save()
        load(dict(schemaVersion=1, tracks=[], actors=[], activities=[], dependencies=[]))
        expect(add).to_be_disabled()
        expect(track).to_be_enabled()
        data = sample(5)
    load(data)
    expect(p.locator(".activity")).to_have_count(len(data["activities"]))
    original = save()
    for actual, fixture in zip(original["activities"], data["activities"], strict=True):
        assert all(actual[key] == value for key,value in fixture.items())

    if story == "US-010":
        for apply in (False, True):
            p.locator(".edit-activity").first.click()
            p.get_by_label("Start", exact=True).fill("2028-05-02")
            p.get_by_label("Y", exact=True).set_checked(True)
            p.get_by_label("Z", exact=True).set_checked(False)
            click("Bekräfta" if apply else "Avbryt")
            changed = save()
            expected = json.loads(json.dumps(original))
            if apply:
                expected["activities"][0].update(startDate="2028-05-02", actorIds=["X", "Y"])
            assert changed == expected
    elif story == "US-011":
        # Verify the actual rendered arc endpoints against the fixture's day
        # offsets, not just activity visibility or a separate date helper.
        p.get_by_title("Nästa år").click()
        expect(p.locator("[data-number]")).to_have_count(0)
        expect(p.locator('svg circle[fill="#ff7b71"]')).to_have_count(0)
        p.get_by_title("Föregående år").click()
        for period, offsets, day_count, today in [
            ("1", (89, 91), 91, False), ("2", (0, 2), 91, True),
            ("3", None, 92, False), ("4", None, 92, False), ("0", (89, 93), 366, True)
        ]:
            p.get_by_label("Period", exact=True).select_option(period)
            expect(p.locator("[data-number]")).to_have_count(int(offsets is not None))
            expect(p.locator('svg circle[fill="#ff7b71"]')).to_have_count(int(today))
            expect(p.locator(".activity").first).to_contain_text("2028-03-30 – 2028-04-02")
            if offsets is not None:
                # SVG is square, with its calendar January at the top.
                size = float(p.locator("svg.wheel").get_attribute("viewBox").split()[2])
                center = size / 2
                path = p.locator('[data-number="1"] > path').first.get_attribute("d").split()
                def assert_day(x, y, offset):
                    angle = math.atan2(x-center, center-y)
                    expected = 2*math.pi*offset/day_count
                    assert math.isclose(math.cos(angle), math.cos(expected), abs_tol=1e-8)
                    assert math.isclose(math.sin(angle), math.sin(expected), abs_tol=1e-8)

                for point, offset in zip((path[1], path[-1]), offsets):
                    assert_day(*map(float, point.split(",")), offset)
                if today:
                    marker = p.locator('svg circle[fill="#ff7b71"]')
                    assert_day(float(marker.get_attribute("cx")), float(marker.get_attribute("cy")),
                               36 if period=="2" else 127)
        assert save() == original
    elif story == "US-012":
        for mode in ("Årshjul", "Gantt", "Årshjul"):
            click(mode)
            expect(p.locator("[data-number]")).to_have_count(2)
            for i, activity in enumerate(original["activities"]):
                number = i+1
                item = p.locator(f'[data-number="{number}"]')
                expect(item).to_have_count(1)
                expect(item.locator("title")).to_have_text(f"{activity['title']} · Spår 0")
                row = p.locator(".activity").nth(i)
                expect(row).to_contain_text(f"{number}  {activity['title']}")
                expect(row).to_contain_text(f"{activity['startDate']} – {activity['endDate']}")
                expect(row).to_contain_text("Spår 0 · "+", ".join(activity["actorIds"]))
                p.locator(".edit-activity").nth(i).click()
                expect(p.get_by_label("Aktivitet", exact=True)).to_have_value(activity["title"])
                expect(p.get_by_label("Start", exact=True)).to_have_value(activity["startDate"])
                expect(p.get_by_label("Slut", exact=True)).to_have_value(activity["endDate"])
                for track in range(5):
                    assert p.get_by_label(f"Spår {track}", exact=True).is_checked() == (track==0)
                for actor in ("X", "Y", "Z"):
                    assert p.get_by_label(actor, exact=True).is_checked() == (actor in activity["actorIds"])
                click("Avbryt")
            assert save() == original
    elif story == "US-013":
        for start, end, warning in [
            ("2028-05-09", "2028-05-15", True), ("2028-05-10", "2028-05-15", False),
            ("2028-05-11", "2028-05-15", False), ("2028-04-01", "2028-04-20", True)
        ]:
            p.locator(".edit-activity").nth(1).click()
            p.get_by_label("Start", exact=True).fill(start)
            p.get_by_label("Slut", exact=True).fill(end)
            click("Bekräfta")
            expected = json.loads(json.dumps(original))
            expected["activities"][1].update(startDate=start, endDate=end)
            assert save() == expected
            for index in (0, 1):
                p.locator(".edit-activity").nth(index).click()
                dialog = p.locator("dialog")
                expect(dialog).to_contain_text("A → B")
                assert ("Datumavvikelse" in dialog.inner_text()) == warning
                if index == 1:
                    assert p.get_by_label("1 · A", exact=True).is_checked()
                else:
                    assert not p.get_by_label("2 · B", exact=True).is_checked()
                click("Avbryt")
    elif story in ("US-014", "US-015"):
        p.locator(".edit-activity").first.click()
        p.get_by_label("Aktivitet", exact=True).fill(raw_name)
        click("Bekräfta")
        expect(p.locator(".activity").first).to_contain_text(raw_name)
        expect(p.locator("img, iframe, object, embed, script[src]")).to_have_count(0)
        expected = json.loads(json.dumps(original))
        expected["activities"][0]["title"] = raw_name
        if story == "US-014":
            with p.expect_download() as downloaded:
                click("Spara JSON")
            path = downloaded.value.path()
            assert json.loads(path.read_text()) == expected
            if p.get_by_text("Bekräfta sparad fil", exact=True).count():
                click("Bekräfta sparad fil")
            p.reload()
            with p.expect_file_chooser() as picker:
                click("Öppna JSON")
            picker.value.set_files(dict(name="plan.json", mimeType="application/json", buffer=path.read_bytes()))
            expect(p.locator(".activity").first).to_contain_text(raw_name)
            expect(p.locator("img, iframe, object, embed, script[src]")).to_have_count(0)
            assert save() == expected
        else:
            click("Exportera SVG")
            with p.expect_download() as dl:
                click("Hämta SVG")
            raw = dl.value.path().read_text(encoding="utf-8")
            svg = ET.fromstring(raw)
            assert "1   "+raw_name in {node.text for node in svg.findall(f"{NS}text")}
            for node in svg.iter():
                assert node.tag.split("}")[-1].lower() not in ("img", "image", "script", "iframe", "foreignobject")
                assert not any(key.lower().startswith("on") or "http://" in val or "https://" in val
                               for key,val in node.attrib.items())
            # Open the actual downloaded SVG alone, in a real browser tab.
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder)/"year-wheel.svg"
                path.write_bytes(dl.value.path().read_bytes())
                allowed_navigation.add(path.as_uri())
                tab = p.context.new_page()
                try:
                    tab.goto(path.as_uri())
                    expect(tab.locator("svg text").filter(has_text=raw_name).first).to_have_text("1   "+raw_name)
                    expect(tab.locator("img, image, script, iframe, foreignObject")).to_have_count(0)
                finally:
                    tab.close()
            assert save() == expected
    elif story == "US-016":
        check_actor_tracks(p, click, load, save)
    elif story == "US-017":
        messages = []
        p.on("dialog", lambda d: (messages.append(d.message), d.dismiss()))
        check_hierarchy(p, click, load, save, messages)
    elif story == "US-018":
        check_period_comparison(p, click, load, save)
    elif story == "US-023":
        expect(p.locator("[data-actor-warning]")).to_have_count(2)
        expect(p.locator(".activity").first).to_contain_text("Aktörsvarning: X · B · 2028-05-10")
        expect(p.locator('[marker-end][stroke="#f1745c"]')).to_have_count(0)
        click("Dölj aktörsvarningar")
        expect(p.locator("[data-actor-warning]")).to_have_count(0)
        assert save() == original
        # Independently opt into the warning in a standalone SVG while hidden in the UI.
        for mode in ("Årshjul", "Gantt"):
            click(mode)
            click("Exportera SVG")
            p.get_by_label("Visa aktörsvarningar i bilden", exact=True).set_checked(True)
            with p.expect_download() as dl:
                click("Hämta SVG")
            exported = ET.fromstring(dl.value.path().read_bytes())
            assert len(exported.findall(f".//*[@data-actor-warning]")) == 2
            expect(p.locator("[data-actor-warning]")).to_have_count(0)
        click("Årshjul")
        click("Visa aktörsvarningar")
        p.locator(".edit-activity").nth(1).click()
        p.get_by_label("Start", exact=True).fill("2028-05-09")
        p.get_by_label("1 · A", exact=True).set_checked(True)
        click("Bekräfta")
        expect(p.locator("[data-actor-warning]")).to_have_count(2)
        expect(p.locator('[marker-end][stroke="#f1745c"]')).to_have_count(1)
        click("Dölj aktörsvarningar")
        expect(p.locator("[data-actor-warning]")).to_have_count(0)
        expect(p.locator('[marker-end][stroke="#f1745c"]')).to_have_count(1)
        expected = json.loads(json.dumps(original))
        expected["activities"][1]["startDate"] = "2028-05-09"
        changed = save()
        assert changed["activities"] == expected["activities"]
        assert [(d["fromId"], d["toId"]) for d in changed["dependencies"]] == [("0", "1")]
    elif story == "US-020":
        click("Gantt")
        p.get_by_label("Ganttperiod", exact=True).select_option("quarter")
        p.get_by_label("Kvartal", exact=True).select_option("2")
        expect(p.locator("[data-number]")).to_have_count(2)
        click("Exportera SVG")
        click("Avbryt")
        assert save() == original
        click("Exportera SVG")
        with p.expect_download() as dl:
            click("Hämta SVG")
        raw = dl.value.path().read_text(encoding="utf-8")
        svg = ET.fromstring(raw)
        texts = {node.text for node in svg.findall(f"{NS}text")}
        assert any("Gantt · Kvartal 2 2028" in (t or "") for t in texts)
        assert "1   Möte" in texts and "2   Möte" in texts
        assert "2028-05-01 – 2028-05-10 · Spår 0 · X, Z" in texts
        assert "2028-05-05 – 2028-05-15 · Spår 0 · X, Y" in texts
        assert len(svg.findall(f".//{NS}g[@data-number]")) == 2
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "gantt.svg"
            path.write_bytes(dl.value.path().read_bytes())
            allowed_navigation.add(path.as_uri())
            tab = p.context.new_page()
            try:
                tab.goto(path.as_uri())
                expect(tab.locator("svg text").filter(has_text="Gantt · Kvartal 2 2028")).to_have_count(1)
                expect(tab.locator("svg [data-number]")).to_have_count(2)
                expect(tab.locator("svg text").filter(has_text="X, Z")).to_have_count(1)
                expect(tab.locator("img, image, script, iframe, foreignObject")).to_have_count(0)
            finally:
                tab.close()
        assert save() == original
    elif story == "US-024":
        period = p.get_by_label("Period", exact=True)
        period.select_option("1")
        expect(p.locator('[data-number="3"], [data-number="4"]')).to_have_count(0)
        click("Dölj delaktiviteter (1)")
        click("Exportera tabell (SVG)")
        expect(p.locator("dialog")).to_contain_text("Hela planen")
        click("Avbryt")
        expect(p.locator("dialog")).to_have_count(0)
        expect(period).to_have_value("1")
        assert save() == original
        click("Exportera tabell (SVG)")
        with p.expect_download() as dl:
            click("Hämta SVG")
        raw = dl.value.path().read_text(encoding="utf-8")
        svg = ET.fromstring(raw)
        rows = svg.findall(f"{NS}g[@data-activity-id]")
        assert [row.attrib["data-activity-id"] for row in rows] == [a["id"] for a in original["activities"]]
        expected = [
            ["1", raw_name, "2028-01-01", "2028-01-30", "Spår 0", "X, Z", ""],
            ["2", "Möte", "2028-01-05", "2028-01-10", "Spår 0", "X, Y", "1"],
            ["3", "Gemensam", "2028-10-01", "2028-10-10", "Spår 0, Spår 1", "X, Y", ""],
            ["4", "Årsskifte", "2028-12-29", "2029-01-05", "Spår 1", "", ""],
        ]
        for row, values in zip(rows, expected, strict=True):
            assert [node.text or "" for node in row.findall(f"{NS}text")] == values
        for node in svg.iter():
            assert node.tag.split("}")[-1].lower() not in ("img", "image", "script", "iframe", "foreignobject")
            assert not any(key.lower().startswith("on") or "http://" in val or "https://" in val
                           for key, val in node.attrib.items())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "aktivitetstabell.svg"
            path.write_bytes(dl.value.path().read_bytes())
            allowed_navigation.add(path.as_uri())
            tab = p.context.new_page()
            try:
                tab.goto(path.as_uri())
                expect(tab.locator("svg [data-activity-id]")).to_have_count(len(expected))
                for activity in original["activities"]:
                    expect(tab.locator(f'[data-activity-id="{activity["id"]}"]')).to_have_count(1)
                expect(tab.locator("svg text").filter(has_text=raw_name)).to_have_count(1)
                expect(tab.locator("img, image, script, iframe, foreignObject")).to_have_count(0)
            finally:
                tab.close()
        expect(period).to_have_value("1")
        assert save() == original
    elif story == "US-022":
        data = sample(3)
        data["activities"] = data["activities"][:2]
        data["dependencies"] = []
        load(data)
        expect(p.locator('aside [data-actor-mode="roles"]')).to_have_count(1)
        # Cancel preserves previous setting.
        p.get_by_title("Aktörsinställningar").click()
        p.get_by_label("Arbetssätt för aktörer").select_option("roles-and-names")
        click("Avbryt")
        expect(p.locator('aside [data-actor-mode="roles"]')).to_have_count(1)
        # Confirm applies to both existing activities and a newly created 3rd activity.
        p.get_by_title("Aktörsinställningar").click()
        p.get_by_label("Arbetssätt för aktörer").select_option("roles-and-names")
        p.get_by_label("Standardroller (en per rad)").fill("Beställare\nUtförare")
        click("Bekräfta")
        expect(p.locator('aside [data-actor-mode="roles-and-names"]')).to_have_count(1)
        for idx in (0, 1):
            p.locator(".edit-activity").nth(idx).click()
            expect(p.locator('dialog fieldset[data-actor-mode="roles-and-names"]')).to_have_count(1)
            click("Avbryt")
        click("+ Ny aktivitet")
        expect(p.locator('dialog fieldset[data-actor-mode="roles-and-names"]')).to_have_count(1)
        p.get_by_label("Aktivitet", exact=True).fill("Tredje aktivitet")
        p.locator('dialog fieldset[data-actor-mode="roles-and-names"] input[type="checkbox"]').first.check()
        click("Bekräfta")
        saved = save()
        assert saved["meta"]["actorSettings"] == {"mode": "roles-and-names", "roles": ["Beställare", "Utförare"]}
        links_before = [(a["id"], a["actorIds"]) for a in saved["activities"]]
        assert len(links_before) == 3
        # Reload JSON confirms settings travel with JSON export/save (BES-031).
        load(saved)
        expect(p.locator('aside [data-actor-mode="roles-and-names"]')).to_have_count(1)
        # Reset restores defaults without losing any actor links across all 3 activities.
        p.get_by_title("Aktörsinställningar").click()
        click("Återställ standard")
        click("Bekräfta")
        expect(p.locator('aside [data-actor-mode="roles"]')).to_have_count(1)
        after = save()
        assert after["meta"]["actorSettings"]["mode"] == "roles"
        assert [(a["id"], a["actorIds"]) for a in after["activities"]] == links_before
    elif story == "US-019":
        # Clear any prior local copy and plant an unrelated storage entry (TF-044).
        p.evaluate('() => { localStorage.clear(); localStorage.setItem("unrelated.entry", "intact"); }')
        plan_a = sample(2)
        plan_a["meta"] = {"title": "Hemlig Plan A"}
        raw_title = 'Lokal <img src="https://example.invalid/probe"> & "A"'
        plan_a["activities"] = plan_a["activities"][:1]
        plan_a["activities"][0]["title"] = raw_title
        plan_a["dependencies"] = []
        load(plan_a)
        expect(p.get_by_text("Lokal lagring: av", exact=True)).to_have_count(1)
        click("Lokal lagring: av")
        expect(p.get_by_text("Lokal lagring: på", exact=True)).to_have_count(1)
        # Reload -> neutral offer without plan name/content; local saving starts OFF (TF-043).
        p.reload()
        expect(p.locator('[data-local-copy-offer="true"]')).to_have_count(1)
        assert "Hemlig Plan A" not in p.locator("body").inner_text()
        assert raw_title not in p.locator("body").inner_text()
        expect(p.get_by_text("Lokal lagring: av", exact=True)).to_have_count(1)
        # Open local copy -> exact special chars rendered as text, 0 active elements (TF-055).
        click("Öppna lokal kopia")
        expect(p.locator(".activity").first).to_contain_text(raw_title)
        expect(p.locator("img, iframe, object, embed, script[src]")).to_have_count(0)
        expect(p.get_by_text("Lokal lagring: av", exact=True)).to_have_count(1)
        # Switch to plan B via JSON -> local save stays off; declining overwrite keeps Plan A intact (TF-072).
        plan_b = sample(2)
        plan_b["meta"] = {"title": "Plan B"}
        plan_b["activities"] = plan_b["activities"][:1]
        plan_b["activities"][0]["title"] = "Aktivitet B"
        plan_b["dependencies"] = []
        load(plan_b)
        p.once("dialog", lambda d: d.dismiss())
        click("Lokal lagring: av")
        expect(p.get_by_text("Lokal lagring: av", exact=True)).to_have_count(1)
        # Reload and delete without opening -> unrelated entry preserved, no offer on next reload (TF-044).
        p.reload()
        expect(p.locator('[data-local-copy-offer="true"]')).to_have_count(1)
        click("Radera lokal kopia")
        expect(p.locator('[data-local-copy-offer="true"]')).to_have_count(0)
        p.reload()
        expect(p.locator('[data-local-copy-offer="true"]')).to_have_count(0)
        assert p.evaluate('() => localStorage.getItem("unrelated.entry")') == "intact"
        # Corrupt local copy -> open fails cleanly without partial load, JSON still loads (TF-079).
        p.evaluate('() => localStorage.setItem("hyperactivitydisc.localCopy.v1", "{corrupt")')
        p.reload()
        expect(p.locator('[data-local-copy-offer="true"]')).to_have_count(1)
        click("Öppna lokal kopia")
        expect(p.locator("footer")).to_contain_text("kunde inte läsas")
        load(plan_b)
        expect(p.locator(".activity").first).to_contain_text("Aktivitet B")
        p.evaluate('() => localStorage.clear()')
    elif story == "US-021":
        data = sample(5)
        raw_name = 'PPTX <img src="https://example.invalid/probe"> & "1"'
        data["activities"] = data["activities"][:15]
        data["activities"][0]["title"] = raw_name
        data["activities"][14].update(startDate="2028-11-01", endDate="2028-11-15", title="Utanför Q1")
        load(data)
        original = save()
        click("Gantt")
        p.get_by_label("Ganttperiod").select_option("quarter")
        click("Dölj samband")
        # Cancel export leaves plan and view unchanged.
        click("Exportera PowerPoint")
        click("Avbryt")
        assert save() == original
        # Export with relations ON while UI has them OFF (TF-067/068).
        click("Exportera PowerPoint")
        p.get_by_label("Visa samband i bilderna", exact=True).check()
        with p.expect_download() as dl:
            click("Hämta PowerPoint")
        pptx_path = dl.value.path()
        with zipfile.ZipFile(pptx_path, "r") as zf:
            assert zf.testzip() is None
            names = set(zf.namelist())
            assert {"[Content_Types].xml", "ppt/presentation.xml", "ppt/media/wheel.svg", "ppt/media/gantt.svg"} <= names
            wheel_svg = ET.fromstring(zf.read("ppt/media/wheel.svg"))
            gantt_svg = ET.fromstring(zf.read("ppt/media/gantt.svg"))
            assert any("marker-end" in el.attrib for el in wheel_svg.iter())
            assert any("marker-end" in el.attrib for el in gantt_svg.iter())
            # 15 activities with 12 rows/slide -> 2 table slides (slides 3 and 4).
            assert {"ppt/slides/slide3.xml", "ppt/slides/slide4.xml"} <= names
            a_ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
            table_texts = []
            for sname in ("ppt/slides/slide3.xml", "ppt/slides/slide4.xml"):
                sroot = ET.fromstring(zf.read(sname))
                assert sroot.find(f".//{a_ns}tbl") is not None
                table_texts.extend(t.text or "" for t in sroot.findall(f".//{a_ns}t"))
            assert table_texts.count(raw_name) == 1
            assert table_texts.count("Utanför Q1") == 1
            for xml_name in names:
                if xml_name.endswith(".xml") or xml_name.endswith(".svg"):
                    root = ET.fromstring(zf.read(xml_name))
                    for node in root.iter():
                        assert node.tag.split("}")[-1].lower() not in ("img", "script", "iframe", "foreignobject")
        assert save() == original
    elif story == "US-031":
        check_presentation(p, click, save, original)
    elif story == "US-030":
        check_year_drag(p, load, save, original)
    elif story == "US-029":
        check_studio(p, click, load, save, original)
    elif story == "US-028":
        check_appearance(p, click, load, save, original)
    elif story == "US-027":
        check_weeks(p, click, load)
    elif story == "US-026":
        check_focus(p, click, load, save, original)
    elif story == "US-025":
        check_shared_svg(p, click, load, save, allowed_navigation)
    print(story, STORY_CASES[story], "representative technical flow OK")


def check_presentation(p, click, save, original):
    def image_bytes(node):
        return node.evaluate("img=>decodeURIComponent(img.src.split(',')[1])").encode()

    def download(label):
        with p.expect_download() as result:
            click(label)
        return result.value.path()

    def lit(*numbers):
        actual = p.locator(".canvas [data-number].spotlight").evaluate_all(
            "nodes=>nodes.map(n=>Number(n.dataset.number)).sort()")
        assert actual == list(numbers), actual
        assert not p.locator("dialog").count()

    one = p.locator('.canvas [data-number="1"]')
    mode = p.get_by_label("Presentationsfokus")
    expect(p.get_by_role("button", name="Presentation", exact=True)).to_have_attribute("aria-pressed", "true")
    one.locator("text").first.click()
    lit(1)
    mode.select_option("connected")
    lit(1, 2, 3, 4)
    mode.select_option("actors")
    lit(1, 3)
    p.locator(".activity").nth(3).click()
    lit(4)
    p.locator(".activity").nth(3).click()
    lit()
    mode.select_option("single")
    one.press("Enter")
    one.press("ArrowRight")
    lit(2)
    p.keyboard.press("Escape")
    lit()
    line = p.locator('[data-id="d0"][data-from="0"][data-to="1"]')
    midpoint = line.locator("path").first.evaluate("""path=>{
        const pt=path.getPointAtLength(path.getTotalLength()/2).matrixTransform(path.getScreenCTM());
        return [pt.x,pt.y];
    }""")
    p.mouse.move(*midpoint)
    lit(1, 2)
    p.mouse.move(1, 1)
    lit()
    line.focus()
    lit(1, 2)
    line.press("Enter")
    expect(line).to_have_attribute("aria-pressed", "true")
    p.locator("svg.wheel").click(position={"x": 12, "y": 12})
    lit()
    p.locator(".edit-activity").first.click()
    expect(p.get_by_label("Aktivitet", exact=True)).to_have_value("Förstudie")
    click("Avbryt")
    # A cancelled drag must not also select or edit the card.
    box = one.locator("text").first.bounding_box()
    x, y = box["x"]+box["width"]/2, box["y"]+box["height"]/2
    p.mouse.move(x, y)
    p.mouse.down()
    p.mouse.move(x+32, y, steps=4)
    expect(p.locator(".drag-ghost")).to_be_visible()
    p.keyboard.press("Escape")
    p.mouse.up()
    lit()
    click("Gantt")
    one.locator("text").first.click()
    lit(1)
    p.get_by_label("Sök aktivitet").fill("Beslut")
    p.keyboard.press("Escape")
    lit()
    expect(p.locator(".canvas .subdued")).to_have_count(5)
    click("Visa veckonummer")
    click("Årshjul")
    one.press("Enter")
    click("Exportläge")
    static = p.locator(".canvas > img")
    expected = image_bytes(static)
    assert download("Hämta visad SVG").read_bytes() == expected
    assert b"data-week" in expected and b"marker-end" in expected
    assert not any(key in expected for key in (b"spotlight", b"subdued", b"dimmed", b"data-handle"))
    assert len(ET.fromstring(expected).findall(".//*[@data-number]")) == 6
    click("Exportera PowerPoint")
    slides = p.locator(".deck .slide")
    expect(slides).to_have_count(3)
    for slide in slides.all():
        box = slide.bounding_box()
        assert abs(box["height"]-box["width"]*9/16) < 1
    assert image_bytes(slides.first.locator("img")) == expected
    gantt = image_bytes(slides.nth(1).locator("img"))
    expect(slides.last.locator("tr")).to_have_count(7)
    with zipfile.ZipFile(download("Hämta PowerPoint")) as z:
        assert z.read("ppt/media/wheel.svg") == expected
        assert z.read("ppt/media/gantt.svg") == gantt
    click("Gantt")
    assert image_bytes(static) == gantt
    click("Presentation")
    click("Årshjul")
    p.locator(".month").first.click()
    click("Exportläge")
    month = image_bytes(static)
    assert len(ET.fromstring(month).findall(".//*[@data-number]")) == 1
    click("Exportera SVG")
    expect(p.locator("dialog h2")).to_contain_text("Jan 2028")
    assert image_bytes(p.locator("dialog img")) == download("Hämta SVG").read_bytes() == month
    click("Jämför två år")
    expect(static).to_have_count(0)
    expect(p.locator(".preview-note")).to_contain_text("kan inte exporteras")
    assert save() == original

    click("Presentation")
    click("Tillbaka till ett år")
    click("Tillbaka")
    click("Återställ urval")
    line.press("Enter")
    expect(line).to_have_attribute("aria-pressed", "true")
    p.get_by_role("button", name="Redigera aktivitet 2", exact=True).click()
    p.get_by_label("1 · Förstudie", exact=True).uncheck()
    click("Bekräfta")
    expect(line).to_have_count(0)
    expect(p.get_by_role("button", name="Rensa fokus")).to_be_disabled()
    lit()
    assert save()["dependencies"] == original["dependencies"][1:]


def check_year_drag(p, load, save, original):
    year = p.get_by_label("År", exact=True)
    tip = p.locator(".tooltip")
    ghost = p.locator(".drag-ghost")
    wheel = p.locator("svg.wheel")

    def point(day, row=0, days=366):
        return wheel.evaluate("""(svg,[day,row,days])=>{
            const c=svg.viewBox.baseVal.width/2, r=c-72-(row+.5)*240/5;
            const a=day/days*2*Math.PI;
            const pos=new DOMPoint(c+r*Math.sin(a),c-r*Math.cos(a)).matrixTransform(svg.getScreenCTM());
            return [pos.x,pos.y];
        }""", [day, row, days])

    def reopen(data):
        previous = wheel.element_handle()
        load(data)
        previous.wait_for_element_state("hidden")

    def begin(day, handle=None):
        if handle:
            box = wheel.locator(f'[data-handle="{handle}"]').bounding_box()
            p.mouse.move(box["x"]+box["width"]/2, box["y"]+box["height"]/2)
        else:
            p.mouse.move(*point(day))
        p.mouse.down()

    def release(expected, start, end, track):
        p.mouse.up()
        expect(ghost).to_have_count(0)
        expected = json.loads(json.dumps(expected))
        expected["activities"][0].update(startDate=start, endDate=end, trackIds=[track])
        assert save() == expected

    for start, end, grip, dest, first, last in [
        ("2028-12-20", "2028-12-25", -9, 11, "2028-01-09", "2028-01-14"),
        ("2028-01-10", "2028-01-15", 12, -8, "2028-12-21", "2028-12-26")
    ]:
        data = json.loads(json.dumps(original))
        data["activities"][0].update(startDate=start, endDate=end)
        reopen(data)
        begin(grip)
        p.mouse.move(*point(dest, 1), steps=8)
        expect(tip).to_have_text(f"{first} – {last} · Spår 1")
        expect(ghost).to_be_visible()
        release(data, first, last, "1")
        expect(year).to_have_value("2028")

    reopen(original)
    begin(-9)
    p.mouse.move(*point(-1))
    p.clock.fast_forward(1900)
    expect(year).to_have_value("2028")
    p.mouse.move(*point(-7))
    p.mouse.move(*point(-1))
    p.clock.fast_forward(1900)
    expect(year).to_have_value("2028")
    p.clock.fast_forward(100)
    expect(year).to_have_value("2029")
    expect(wheel.get_by_text("2029", exact=True)).to_be_visible()
    expect(tip).to_have_text("2028-12-29 – 2029-01-03 · Spår 0")
    p.clock.fast_forward(2100)
    expect(year).to_have_value("2029")
    p.mouse.move(*point(11, 1, 365))
    expect(tip).to_have_text("2029-01-09 – 2029-01-14 · Spår 1")
    p.keyboard.press("Escape")
    p.mouse.up()
    expect(year).to_have_value("2028")
    assert save() == original

    begin(-9, "end")
    p.mouse.move(*point(-1))
    p.clock.fast_forward(2000)
    expect(year).to_have_value("2029")
    p.mouse.move(*point(8, days=365))
    expect(ghost).to_be_visible()
    release(original, "2028-12-20", "2029-01-08", "0")


def check_studio(p, click, load, save, original):
    def choose(label, value):
        p.get_by_label(label, exact=True).select_option(value)

    def download(kind):
        click("Exportera " + kind)
        with p.expect_download() as dl:
            click("Hämta " + kind)
        return dl.value.path()

    assert original["schemaVersion"] == 2
    click("Stilverkstad")
    options = p.get_by_label("Basstil", exact=True).locator("option").evaluate_all(
        "nodes=>nodes.map(n=>n.value)")
    signatures = set()
    for base in options:
        choose("Basstil", base)
        chart = p.locator(".canvas > svg")
        expect(chart.locator("[data-number]")).to_have_count(50)
        signatures.add(chart.inner_html())
    assert len(options) == len(signatures) == 15
    choose("Basstil", "swiss")
    choose("Stildel", "scene")
    choose("Låna från", "comic-arcade")
    click("Låna del")
    expect(p.locator(".canvas pattern")).to_have_count(1)
    click("Återställ del")
    expect(p.locator(".canvas pattern")).to_have_count(0)
    click("Låna del")
    choose("Grafisk tyngd", "max")
    choose("Stildel", "tracks")
    p.get_by_label("Spår 1", exact=True).fill("#000000")
    choose("Stildel", "surface")
    choose("Låna från", "wabi-sabi")
    click("Låna del")
    click("Använd stil")
    opener = p.get_by_role("button", name="Stilverkstad", exact=True)
    expect(opener).to_be_focused()
    mixed = save()
    assert {k:v for k,v in mixed.items() if k!="presentation"} == {
        k:v for k,v in original.items() if k!="presentation"}
    style = mixed["presentation"]["style"]
    assert style["base"] == "swiss"
    settings = style["overrides"]
    assert settings["radius"] == 14 and settings["intensity"] == "max"
    assert settings["colors"][0] == "#000000" and "family" not in settings
    p.reload()
    load(mixed)
    assert save() == mixed
    click("Visa veckonummer")
    p.get_by_label("Sök aktivitet").fill("Plan <0>")
    for mode in ("Årshjul", "Gantt"):
        click(mode)
        expect(p.locator(".canvas [data-number].subdued")).to_have_count(49)
        expect(p.locator('.canvas [data-number="1"] > text')).to_have_attribute("fill", "#ffffff")
        assert p.locator(".canvas [data-week]").count() > 0
        raw = download("SVG").read_bytes()
        root = ET.fromstring(raw)
        assert root.find(f".//{NS}pattern") is not None
        assert len(root.findall(".//*[@data-number]")) == 50 and b"subdued" not in raw
        name = "wheel" if mode == "Årshjul" else "gantt"
        with zipfile.ZipFile(download("PowerPoint")) as z:
            assert z.read(f"ppt/media/{name}.svg") == raw
    click("Stilverkstad")
    click("Återställ basstil")
    click("Avbryt")
    expect(p.locator("dialog")).to_have_count(0)
    expect(opener).to_be_focused()
    assert save() == mixed
    click("Stilverkstad")
    click("Återställ basstil")
    p.keyboard.press("Escape")
    expect(opener).to_be_focused()
    assert save() == mixed
    click("Stilverkstad")
    click("Återställ basstil")
    click("Använd stil")
    assert save()["presentation"]["style"] == {"base":"swiss","overrides":{}}
    click("Stilverkstad")
    choose("Basstil", "transparent-dark-text")
    click("Använd stil")
    assert ET.parse(download("SVG")).getroot().find(NS+"rect").get("fill") == "none"
    assert p.evaluate("localStorage.length") == 0


def appearance_plan(n):
    data = sample(n)
    for i, activity in enumerate(data["activities"]):
        m = 1 + 12 * (i//n) // (50//n)
        day = 1 + (i % n) % 5 * 3
        activity.update(title=f"Aktivitet {i+1:02}", startDate=f"2028-{m:02}-{day:02}",
                        endDate=f"2028-{m:02}-{day+14:02}")
    data["activities"][0].update(startDate="2027-12-28", endDate="2028-01-07")
    data["activities"][1].update(startDate="2028-01-08", endDate="2028-01-08")
    data["activities"][n].update(startDate="2028-01-08", endDate="2028-01-25")
    return data


def check_appearance(p, click, load, save, original):
    def download(kind):
        click("Exportera " + kind)
        with p.expect_download() as dl:
            click("Hämta " + kind)
        return dl.value.path()

    def shapes(raw):
        root = ET.fromstring(raw)
        return [(node.tag, node.attrib) for node in root.iter()
                if node.get("data-month") or node.get("rx") or node.get("d", "").endswith(" Z")]

    for n in (5, 10):
        if n == 10:
            load(appearance_plan(n))
            original = save()
        p.get_by_title("Nästa år").click()
        for weeks in (False, True):
            if weeks:
                click("Visa veckonummer")
                click("☀ Ljust")
            for mode in ("Årshjul", "Gantt"):
                click(mode)
                chart = p.locator(".canvas svg")
                assert chart.locator("[data-number]").count() == 50
                assert bool(chart.locator("[data-week]").count()) == weeks
                assert chart.locator("[data-actor-warning]").count() > 0
                assert chart.locator("[marker-end]").count() == 1
                assert not chart.locator('[data-number="1"] [data-handle="start"]').count()
                if mode == "Årshjul":
                    assert chart.locator("[data-month]").count() == 12
                    assert chart.locator('[data-number] > path[fill]:not([fill="none"])').count() == 50
                else:
                    rects = chart.locator("[data-number] > rect")
                    assert rects.evaluate_all("rs=>rs.every(r=>r.rx.baseVal.value>0 && r.rx.baseVal.value<=r.width.baseVal.value/2)")
                    def bar(i):
                        return chart.locator(f'[data-number="{i}"] > rect').evaluate(
                            "r=>[r.x.baseVal.value,r.width.baseVal.value]")
                    x, width = bar(1)
                    other, day = bar(2)
                    assert math.isclose(x+width, other, abs_tol=.001)
                    assert math.isclose(width, 7*day, abs_tol=.001)
                if weeks:
                    raw = download("SVG").read_bytes()
                    name = "wheel" if mode == "Årshjul" else "gantt"
                    with zipfile.ZipFile(download("PowerPoint")) as z:
                        assert shapes(raw) and shapes(raw) == shapes(z.read(f"ppt/media/{name}.svg"))
        click("Dölj veckonummer")
        click("☾ Mörkt")
        assert save() == original
    for mode in ("Årshjul", "Gantt"):
        click(mode)
        before = save()
        label = p.locator('[data-number="3"] > text').first
        label.scroll_into_view_if_needed()
        box = label.bounding_box()
        x, y = box["x"]+box["width"]/2, box["y"]+box["height"]/2
        p.mouse.move(x, y)
        p.mouse.down()
        p.mouse.move(x+24, y, steps=6)
        p.mouse.up()
        after = save()
        assert after["activities"][2]["startDate"] != before["activities"][2]["startDate"]
        assert all(a == b for i,(a,b) in enumerate(zip(before["activities"], after["activities"], strict=True)) if i != 2)


def check_weeks(p, click, load):
    def download(action):
        with p.expect_download() as dl:
            click(action)
        return dl.value.path()

    def svg(table=False):
        click("Exportera tabell (SVG)" if table else "Exportera SVG")
        return download("Hämta SVG").read_bytes()

    def keys(raw):
        return [node.attrib["data-week"] for node in ET.fromstring(raw).iter() if "data-week" in node.attrib]

    def expected(first, last):
        return list(dict.fromkeys((first + timedelta(days=n)).strftime("%G-W%V")
                                  for n in range((last-first).days+1)))

    def check_chart(chart, weeks):
        assert chart.locator("[data-week]").evaluate_all("ns=>ns.map(n=>n.dataset.week)") == weeks
        assert chart.evaluate("""svg=>{
            const labels = [...svg.querySelectorAll('text')];
            const boxes = labels.map(n=>n.getBoundingClientRect());
            return labels.every((n,i)=>{
                if (!n.closest('[data-week]')) return true;
                const a = boxes[i];
                return a.height >= 10 && +n.textContent === +n.parentNode.dataset.week.slice(-2)
                    && boxes.every((b,j)=>i===j || a.right<=b.left || b.right<=a.left ||
                        a.bottom<=b.top || b.bottom<=a.top);
            });
        }""")

    def pptx(wheel, gantt):
        click("Exportera PowerPoint")
        with zipfile.ZipFile(download("Hämta PowerPoint")) as z:
            assert keys(z.read("ppt/media/wheel.svg")) == wheel
            assert keys(z.read("ppt/media/gantt.svg")) == gantt
            return z.read("ppt/slides/slide3.xml")

    first = date(2021, 1, 1)
    year = expected(first, date(2021, 12, 31))
    quarter = expected(first, date(2021, 3, 31))
    month = expected(first, date(2021, 1, 31))
    both = expected(first, date(2022, 12, 31))
    assert year[:2] == ["2020-W53", "2021-W01"]
    chart = p.locator(".canvas svg")
    original = download("Spara JSON").read_bytes()
    table = svg(True)
    assert not keys(svg())
    slide = pptx([], [])
    p.get_by_label("Sök aktivitet").fill("Nyår")
    click("Visa veckonummer")
    check_chart(chart, year)
    assert keys(svg()) == year
    p.get_by_label("Period", exact=True).select_option("1")
    check_chart(chart, quarter)
    chart.locator(".month").first.click()
    check_chart(chart, month)
    click("Tillbaka")
    p.get_by_label("Period", exact=True).select_option("0")
    click("Jämför två år")
    check_chart(chart.first, year)
    check_chart(chart.last, expected(date(2022, 1, 1), date(2022, 12, 31)))
    click("Tillbaka till ett år")
    click("Gantt")
    period = p.get_by_label("Ganttperiod", exact=True)
    for value, weeks in [("year", year), ("month", month), ("quarter", quarter), ("24", both)]:
        period.select_option(value)
        check_chart(chart, weeks)
    expect(p.locator(".canvas .subdued")).to_have_count(1)
    assert keys(svg()) == both
    assert pptx(year, both) == slide
    assert svg(True) == table
    assert download("Spara JSON").read_bytes() == original
    click("Dölj veckonummer")
    expect(chart.locator("[data-week]")).to_have_count(0)
    assert not keys(svg())
    click("Årshjul")
    expect(chart.locator("[data-week]")).to_have_count(0)
    click("Visa veckonummer")
    load(sample(5))
    expect(p.get_by_text("Visa veckonummer", exact=True)).to_be_visible()


def check_focus(p, click, load, save, original):
    def export(kind):
        click("Exportera " + kind)
        with p.expect_download() as dl:
            click("Hämta PowerPoint" if kind == "PowerPoint" else "Hämta SVG")
        return dl.value.path().read_bytes()

    def focused():
        charts = p.locator(".canvas [data-number]:not(.subdued)")
        assert charts.evaluate_all("ns=>ns.map(n=>n.dataset.number)") == ["4"]
        assert p.locator(".canvas .subdued").count() > 0
        expect(p.locator(".activity")).to_have_count(1)
        expect(p.locator(".activity")).to_contain_text("4  Årsdel")

    click("Dölj delaktiviteter (1)")
    expect(p.locator(".activity")).to_have_count(49)
    before = p.evaluate("JSON.stringify(localStorage)")
    baseline = [export(k) for k in ("SVG", "tabell (SVG)", "PowerPoint")]
    click("Gantt")
    gantt = export("SVG")
    click("Årshjul")
    p.get_by_label("Filtrera på aktör").select_option("Y")
    p.get_by_label("Filtrera på prioritet").select_option("high")
    expect(p.locator(".activity")).to_have_count(24)
    search = p.get_by_label("Sök aktivitet")
    search.press_sequentially("års")
    expect(search).to_be_focused()
    focused()
    track = p.get_by_label("Filtrera på spår")
    track.select_option("0")
    expect(p.locator(".focus-controls output")).to_contain_text("0 träffar")
    expect(p.locator(".activity")).to_have_count(0)
    track.select_option("3")
    focused()
    assert [export(k) for k in ("SVG", "tabell (SVG)", "PowerPoint")] == baseline
    click("Jämför två år")
    focused()
    click("Tillbaka till ett år")
    click("Gantt")
    focused()
    assert export("SVG") == gantt
    period = p.get_by_label("Ganttperiod", exact=True)
    period.select_option("quarter")
    p.get_by_label("Kvartal", exact=True).select_option("2")
    expect(p.locator(".canvas [data-number]:not(.subdued)")).to_have_count(0)
    expect(search).to_have_value("års")
    period.select_option("year")
    focused()
    assert save() == original
    assert p.evaluate("JSON.stringify(localStorage)") == before
    click("Återställ urval")
    expect(p.locator(".activity")).to_have_count(49)
    expect(p.locator(".canvas .subdued")).to_have_count(0)
    expect(p.locator('.canvas [data-number="4"]')).to_have_count(0)
    click("Visa delaktiviteter (1)")
    expect(p.locator(".activity")).to_have_count(50)
    search.fill("Årsdel")
    load(sample(5))
    expect(search).to_have_value("")
    expect(p.locator(".activity")).to_have_count(50)


def verify_geometry(page):
    badges=page.locator("svg g[data-number] > text").evaluate_all(
        "(nodes)=>nodes.filter(e=>/^\\d+$/.test(e.textContent)).map(e=>{const b=e.getBoundingClientRect();return [e.textContent,b.x,b.y,b.width,b.height]})")
    warnings=page.locator("svg g[data-number] [data-actor-warning] > text").evaluate_all(
        "(nodes)=>nodes.map(e=>{const b=e.getBoundingClientRect();return [e.closest('[data-number]').dataset.number,b.x,b.y,b.width,b.height]})")
    assert sorted(int(b[0]) for b in badges)==list(range(1,51))
    assert sorted(int(w[0]) for w in warnings)==list(range(1,51))
    overlaps=[(b[0],w[0]) for b in badges for w in warnings
        if min(b[1]+b[3],w[1]+w[3])>max(b[1],w[1])
        and min(b[2]+b[4],w[2]+w[4])>max(b[2],w[2])]
    assert not overlaps, f"Number/warning bounds overlap: {overlaps}"

def check_warning_geometry(page, allowed_navigation):
    """AVV-009: actual badge/warning bounds in UI and standalone exported SVG."""
    page.clock.set_fixed_time(datetime.fromisoformat("2028-05-07T12:00:00+00:00"))
    page.goto(URL)
    for n in (5,10):
        data = sample(n)
        data["dependencies"] = []
        for i, activity in enumerate(data["activities"]):
            activity["title"] = f"Aktivitet {i+1:02}"
            if i%4 == 0:
                activity["endDate"] = activity["startDate"]
        with page.expect_file_chooser() as picker:
            page.get_by_text("Öppna JSON",exact=True).click()
        picker.value.set_files(dict(name="plan.json",mimeType="application/json",buffer=json.dumps(data).encode()))
        expect(page.locator("svg [data-number]")).to_have_count(50)
        for mode in ("Årshjul","Gantt"):
            page.get_by_text(mode,exact=True).first.click()
            verify_geometry(page)
            page.get_by_text("Dölj aktörsvarningar",exact=True).click()
            expect(page.locator("[data-actor-warning]")).to_have_count(0)
            page.get_by_text("Exportera SVG",exact=True).click()
            page.get_by_label("Visa aktörsvarningar i bilden",exact=True).check()
            with page.expect_download() as downloaded:
                page.get_by_text("Hämta SVG",exact=True).click()
            with tempfile.TemporaryDirectory() as folder:
                path=Path(folder)/"diagram.svg"
                path.write_bytes(downloaded.value.path().read_bytes())
                allowed_navigation.add(path.as_uri())
                tab=page.context.new_page()
                try:
                    tab.goto(path.as_uri())
                    verify_geometry(tab)
                finally:
                    tab.close()
            expect(page.locator("[data-actor-warning]")).to_have_count(0)
            page.get_by_text("Visa aktörsvarningar",exact=True).click()
            print(f"{n} tracks {mode}: 50 numbers and 50 warnings without overlap, UI and standalone SVG")


def run_exercise(browser, offline, story=None, check=None):
    # Fresh context for each run; start observing before navigation.
    context = browser.new_context(offline=offline, viewport={"width": 1440, "height": 960})
    page = context.new_page()
    page.set_default_timeout(4000)
    errors = []
    allowed_navigation = {URL}
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.context.on("request", lambda r: errors.append(r.url)
                    if not (r.url in allowed_navigation and r.is_navigation_request() and r.method == "GET")
                    and not r.url.startswith("blob:") else None)
    page.on("websocket", lambda ws: errors.append(ws.url))
    try:
        if not FILE:
            page.route(URL, lambda route: route.fulfill(path=HTML, content_type="text/html"))
        if check == "warning-geometry":
            check_warning_geometry(page, allowed_navigation)
        elif story:
            exercise_story(page, story, allowed_navigation)
        else:
            exercise(page, allowed_navigation)
        assert not errors, errors
        print("PASS", URL, f"offline={offline}")
    finally:
        context.close()


if __name__ == "__main__":
    if args.list_stories:
        for story, case in STORY_CASES.items():
            print(story, case)
        raise SystemExit(0)
    from playwright.sync_api import sync_playwright, expect

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=pw.chromium.executable_path if Path(pw.chromium.executable_path).exists() else shutil.which("chromium"))
        if args.check:
            run_exercise(browser, offline=True, check=args.check)
        elif args.story:
            run_exercise(browser, offline=args.story not in ("US-014", "US-015"), story=args.story)
        else:
            # TF-050/053: the comprehensive flow already exercises US-010..018 and US-025.
            # Reuse the remaining Story selectors once per network condition.
            additional_stories = ("US-019", "US-020", "US-021", "US-022", "US-023", "US-024", "US-026", "US-027", "US-028", "US-029", "US-030", "US-031")
            for offline in ((True, False) if FILE else (True,)):
                run_exercise(browser, offline=offline)
                for story in additional_stories:
                    run_exercise(browser, offline=offline, story=story)
            # Geometry needs only one network mode; the normal regression covers parity.
            run_exercise(browser, offline=True, check="warning-geometry")
        browser.close()
