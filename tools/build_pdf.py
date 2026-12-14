"""Build docs/Kamran-Shafafi-Portfolio.pdf: the desktop layout of the site on A4 pages.
Run: python3 -I tools/build_pdf.py  (needs Playwright, Chrome and the IBM Plex fonts installed locally)"""
import asyncio, pathlib
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent / "docs"
CSS = """
.top,#contactForm,.filters,.tabs,.lc button,.alarm .acts,#pdfBtn{display:none!important}
.contact{display:block!important}
.tabpanel[hidden]{display:block!important}
.pdf-tab{font-size:20px;margin:26px 0 10px;padding-top:14px;border-top:2px solid var(--ink)}
.tabpanel:first-child .pdf-tab{border-top:0;margin-top:0;padding-top:0}
#principles,#pipeline,#dashboard,#delivery,#projects,#background{break-before:page}
section{padding-top:28px!important;padding-bottom:28px!important}
.kpi,.principle,.work,.code,.alarm,.draft,.flow li,.lc li,tr,.checks li{break-inside:avoid}
h2,h3{break-after:avoid}
.item[hidden]{display:block!important}
#projects details{display:none}
section#dashboard .scroll{overflow:visible}
#dashboard .dt{font-size:12.5px}
#dashboard .dt th{font-size:12px}
.dt th,.dt td{padding-left:7px;padding-right:7px}
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
"""
JS = """
() => {
  document.querySelectorAll('[data-filter="all"]').forEach(b=>b.click());
  document.querySelectorAll('details').forEach(d=>d.open=true);
  document.querySelectorAll('.tabs [role=tab]').forEach(t=>{
    const p=document.getElementById(t.getAttribute('aria-controls'));
    const h=document.createElement('h3'); h.className='pdf-tab'; h.textContent='Dashboard view: '+t.textContent;
    p.insertBefore(h,p.firstChild);
  });
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 960, "height": 1300}, reduced_motion="reduce")
        await pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
        await pg.route("**/gc.zgo.at/**", lambda r: r.abort())
        await pg.goto((ROOT / "index.html").as_uri())
        await pg.emulate_media(media="screen", reduced_motion="reduce")
        await pg.evaluate("document.fonts.ready")
        await pg.evaluate(JS)
        await pg.add_style_tag(content=CSS)
        await pg.wait_for_timeout(800)
        await pg.pdf(path=str(ROOT / "Kamran-Shafafi-Portfolio.pdf"), format="A4", print_background=True,
                     scale=0.72, margin={"top": "12mm", "bottom": "12mm", "left": "10mm", "right": "10mm"})
        await b.close()
asyncio.run(main())
