from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(1440,1000),(390,844),(360,800),(768,1024)]:
        page=browser.new_page(viewport={"width":width,"height":height})
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((ROOT/"index.html").as_uri())
        assert page.locator("h1").is_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),width
        assert page.get_by_role("button",name="Как поступить?").is_visible()
        page.get_by_role("button",name="Как поступить?").click()
        assert page.locator("#results").get_by_text("Поступление: условия, ЕГЭ, сроки и места").is_visible()
        page.locator("#results").get_by_text("Поступление: условия, ЕГЭ, сроки и места").click()
        assert page.locator("#question-entry").get_attribute("open") is not None
        page.locator("#query").fill("где расписание")
        page.get_by_role("button",name="Найти ответ").click()
        assert page.locator("#results").get_by_text("Расписание занятий и сессии").is_visible()
        page.locator("#query").fill("космическая яхта")
        page.get_by_role("button",name="Найти ответ").click()
        assert page.get_by_text("Не нашли подтверждённого ответа").is_visible()
        assert not errors,errors
        print(width,"OK")
        page.close()
    browser.close()
