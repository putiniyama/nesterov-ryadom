"""Optional axe-core audit. Pass the local path to axe.min.js as argument."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

site = Path(__file__).resolve().parents[1] / "public/index.html"
modes = [
    (1440, ""), (320, "big xl dark noimg"), (390, "big contrast"),
    (1280, "dark"), (1280, "contrast"), (320, "big xl maxText spaced dark noimg"),
    (390, "spaced"), (1024, "spaced"), (390, "big xl maxText contrast"),
]
views = ("home access docs people report doc0 place menu staff query visit "
         "head news live symbols auth").split()
issues = []
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(reduced_motion="reduce")
    page.goto(site.as_uri())
    page.evaluate("document.fonts.ready")
    page.add_script_tag(path=str(Path(sys.argv[1]).resolve(strict=True)))
    print("axe-core", page.evaluate("axe.version"), flush=True)
    for width, flags in modes:
        page.set_viewport_size({"width": width, "height": 740})
        page.evaluate("""flags => {
            document.documentElement.className = flags;
            document.getElementById('query').value = '';
            sync();
            document.activeElement.blur();
            document.getAnimations().forEach(a => a.finish());
        }""", flags)
        for view in views:
            if view == "query":
                page.fill("#query", "Яма на дороге возле школы")
                page.press("#query", "Enter")
            elif view != "home":
                page.evaluate("action => go(action)", view)
            if view != "home":
                assert page.is_visible("dialog[open]"), view
            found = page.evaluate("""async home => {
                const ctx = home ? document : document.getElementById('panel');
                const values = ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice'];
                const result = await axe.run(ctx, {runOnly:{type:'tag', values}});
                return result.violations.flatMap(rule =>
                    rule.nodes.map(node => [rule.id, node.target, node.failureSummary]));
            }""", view == "home")
            if found:
                issues.append((width, flags, view, found))
            if view != "home":
                page.keyboard.press("Escape")
                page.wait_for_function("!document.getElementById('panel').open")
    browser.close()

print(len(modes) * len(views), "checks,", len(issues), "states with violations")
for issue in issues:
    print(issue)
sys.exit(bool(issues))
