"""Playwright checks of the standalone build. HTTP by default, --file on permitted hosts."""
import json
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright, expect

HTML = Path(__file__).resolve().parents[1] / "dist/hyperactivitydisc.html"
FILE = "--file" in sys.argv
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


def exercise(p):
    def click(text):
        p.get_by_text(text, exact=True).first.click()

    def load(data):
        with p.expect_file_chooser() as picker:
            click("Öppna JSON")
        picker.value.set_files(dict(name="plan.json", mimeType="application/json",
                                    buffer=json.dumps(data).encode()))

    def save():
        with p.expect_download() as download:
            click("Spara JSON")
        saved = json.loads(download.value.path().read_text())
        if p.get_by_text("Bekräfta sparad fil", exact=True).count():
            click("Bekräfta sparad fil")
        return saved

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
    click("＋ Skapa första spåret")
    p.get_by_label("Namn", exact=True).fill("Grupp A")
    click("Bekräfta")
    click("＋ Ny aktivitet")
    p.locator("dialog input").first.fill('A <img> & "B"')
    p.get_by_placeholder("Ny aktör").fill("Kim")
    click("Bekräfta")
    click("☀ Ljust")
    p.get_by_label("Palett").select_option("coast")
    p.get_by_label("Typsnitt").select_option("georgia")
    original = save()
    assert original["presentation"] == dict(themeMode="light", fontId="georgia", paletteId="coast")
    p.reload()
    load(original)
    p.locator(".activity").first.click()
    p.locator("dialog input").first.fill("Fel")
    click("Avbryt")
    assert save() == original
    click("☾ Mörkt")
    messages = []

    def dismiss(d):
        messages.append(d.message)
        d.dismiss()

    p.on("dialog", dismiss)
    bad = [sample(5) for _ in range(3)]
    bad[0]["activities"][1]["id"] = "0"
    bad[1]["activities"][1]["startDate"] = "2028-04-31"
    bad[2]["activities"][1]["trackIds"] = ["missing"]
    for invalid in [{"schemaVersion": 2}, {}, *bad, sample(5)]:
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
            p.locator("dialog input").set_checked(lines)
            with p.expect_download() as dl:
                click("Hämta SVG")
            svg = ET.parse(dl.value.path()).getroot()
            assert len(svg.findall(f".//{NS}g")) == 50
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
        assert len(ET.parse(dl.value.path()).getroot().findall(f".//{NS}g")) == 15
        p.get_by_label("Period", exact=True).select_option("0")
        click("Gantt")
        assert p.locator("[data-number]").count() == 50
        click("Årshjul")
        print(f"50 activities, {n} tracks, both views and SVG variants OK")
    for mode in ["Årshjul", "Gantt"]:
        click(mode)
        selector = '[data-number="1"]'
        before = save()
        drag(selector+" text", 24, 0, True)
        assert save() == before
        drag(selector+" text", 24, 0)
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
            drag(selector+" text", 0, 42)
        else:
            dx, dy = p.locator(selector+" text").evaluate("""label => {
              const svg = label.ownerSVGElement;
              const center = svg.viewBox.baseVal.width / 2;
              const angle = Math.atan2(label.y.baseVal[0].value-center,label.x.baseVal[0].value-center);
              const step = svg.getScreenCTM().a * 24;
              return [-Math.cos(angle)*step, -Math.sin(angle)*step];
            }""")
            drag(selector+" text", dx, dy)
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
    for mode in ["Årshjul", "Gantt"]:
        click(mode)
        assert p.locator("[marker-end]").count() == 2
        click("Dölj samband")
        assert p.locator("[marker-end]").count() == 0
        click("Visa samband")
        assert save()["dependencies"] == pause["dependencies"]
    click("Årshjul")
    for order in ["XYZ", "XZY"]:
        shared = sample(5)
        shared["actors"] = [dict(id=x,name=x) for x in order]
        shared["activities"] = shared["activities"][:2]
        shared["activities"][0]["actorIds"] = ["X","Y"]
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
        for actor in ["X","Y","X"]:
            p.get_by_label("Aktörsfokus").select_option(actor)
            assert p.locator(f'[data-actor="{actor}"]').first.get_attribute("opacity") is None
        click("Visa spår")
        assert save() == before
    for count in (2,3):
        data = sample(5)
        data["activities"] = data["activities"][:count]
        for item in data["activities"]:
            item["actorIds"] = ["X","Y"]
        load(data)
        expect(p.locator(".activity")).to_have_count(count)
        click("Visa aktörsspår")
        expect(p.locator(".shared-arc")).to_have_count(count)
        for i in range(count):
            expect(p.locator(f'[data-shared-id="{i}"]')).to_have_count(1)
        click("Visa spår")
    print("TF-037/087 actor focus, parallel shared arcs and JSON OK")
    family = sample(5)
    family["activities"] = family["activities"][:4]
    load(family)
    expect(p.locator(".activity")).to_have_count(4)
    for number in [3, 4]:
        p.locator(".activity").filter(has_text=f"Plan <{number-1}>").first.click()
        parent = p.get_by_label("Huvudaktivitet", exact=True)
        if number == 4:
            assert parent.locator('option[value="2"]').count() == 0
        parent.select_option("0")
        click("Bekräfta")
    assert p.locator(".child").count() == 2
    p.locator(".activity").first.click()
    assert p.get_by_label("Huvudaktivitet", exact=True).count() == 0
    click("Avbryt")
    click("Dölj delaktiviteter (2)")
    assert p.locator("[data-number]").count() == 2
    click("Gantt")
    assert p.locator("[data-number]").count() == 2
    saved = save()
    assert [a["parentId"] for a in saved["activities"]] == [None,None,"0","0"]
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
    dates = sample(5)
    dates["activities"] = dates["activities"][:2]
    dates["activities"][0].update(startDate="2027-12-20", endDate="2028-01-10")
    dates["activities"][1].update(startDate="2028-03-30", endDate="2028-04-02")
    load(dates)
    expect(p.locator(".year")).to_have_value("2027")
    original = save()
    click("Jämför två år")
    assert p.locator('.comparison svg').count() == 2
    assert p.locator('[data-number="1"]').count() == 2
    click("Tillbaka till ett år")
    click("Gantt")
    period = p.get_by_label("Ganttperiod", exact=True)
    period.select_option("24")
    assert p.locator('[data-number="1"]').count() == 1
    assert p.locator("svg text").filter(has_text="Jan").count() == 2
    p.get_by_title("Nästa år").click()
    for span, label, values in [("month","Månad",["3","4"]),("quarter","Kvartal",["1","2"])]:
        period.select_option(span)
        for value in values:
            p.get_by_label(label, exact=True).select_option(value)
            assert p.locator('[data-number="2"]').count() == 1
    period.select_option("year")
    assert save() == original
    print("TF-041/042/062 year comparison and Gantt periods OK")
    assert p.evaluate("localStorage.length") == 0


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=pw.chromium.executable_path if Path(pw.chromium.executable_path).exists() else shutil.which("chromium"))
        page = browser.new_page(offline=True, viewport={"width": 1440, "height": 960})
        page.set_default_timeout(4000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: errors.append(r.url) if r.url != URL and not r.url.startswith("blob:") else None)
        if not FILE:
            page.route(URL, lambda route: route.fulfill(path=HTML, content_type="text/html"))
        exercise(page)
        assert not errors, errors
        print("PASS", URL)
        browser.close()
