from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(1440,1000),(390,844),(360,800),(768,1024)]:
        page=browser.new_page(viewport={"width":width,"height":height},has_touch=width<=640)
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((ROOT/"index.html").as_uri())
        assert page.locator("h1").is_visible()
        assert page.locator(".hero-visual img").is_visible()
        page.locator(".hero-visual img").evaluate("img => img.decode()")
        assert page.locator(".hero-visual img").evaluate("img => img.naturalWidth >= 900")
        assert page.get_by_text("Концептуальная иллюстрация · не фото ИГХТУ",exact=True).count()==2
        if width>=1200:
            assert page.locator("#query").bounding_box()["y"] < height
        # The lower image is lazy loaded; verify after bringing it into view.
        page.locator(".story-photo img").scroll_into_view_if_needed()
        page.locator(".story-photo img").evaluate("img => img.decode()")
        assert page.locator(".story-photo img").evaluate("img => img.naturalWidth >= 900")
        assert page.locator(".story-link").get_attribute("href")=="#school-projects"
        assert page.locator("#school-projects").count()==1
        page.locator("#main").scroll_into_view_if_needed()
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
        # Design notes must be optional, usable with hover, keyboard and touch,
        # and must not interfere with ordinary links/search.
        toggle=page.get_by_role("button",name="Пояснения к дизайну")
        assert toggle.get_attribute("aria-pressed")=="false"
        assert not page.locator(".design-note-button").first.is_visible()
        assert not page.locator("#designPopover").is_visible()
        toggle.click()
        assert toggle.get_attribute("aria-pressed")=="true"
        assert page.locator(".design-note-button").count()==15
        assert page.get_by_role("button",name="Пояснение: Человеческий образ учебной среды",exact=True).count()==1
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),width
        note=page.get_by_role("button",name="Пояснение: Поиск вопросом",exact=True)
        panel=page.locator("#designPopover")
        if width>640:
            note.hover()
            assert panel.is_visible()
            assert page.locator("#designTitle").inner_text()=="Поиск вопросом"
            page.keyboard.press("Escape")
            assert not panel.is_visible()
            note.focus()
            # Focus restored on Escape is intentionally suppressed; blur
            # then refocus to confirm independent keyboard operation.
            toggle.focus()
            note.focus()
            assert panel.is_visible()
            note.press("Enter")
            assert panel.is_visible()
        else:
            note.tap()
            assert panel.is_visible()
            assert page.locator("#designTitle").inner_text()=="Поиск вопросом"
        assert note.get_attribute("aria-expanded")=="true"
        assert page.locator("#designMeasure").inner_text()
        assert page.locator("#designContent").inner_text()
        page.get_by_role("button",name="Закрыть пояснение").click()
        assert not panel.is_visible()
        assert note.get_attribute("aria-expanded")=="false"
        note.click()
        assert panel.is_visible()
        # Pointer outside the popover dismisses it; the ordinary search still works.
        page.mouse.click(4,4)
        assert not panel.is_visible()
        page.get_by_role("button",name="Где расписание?",exact=True).click()
        assert page.locator("#results").get_by_text("Расписание занятий и сессии").is_visible()
        toggle.click()
        assert toggle.get_attribute("aria-pressed")=="false"
        assert not page.locator(".design-note-button").first.is_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),width
        assert not errors,errors
        print(width,"OK")
        page.close()
    browser.close()
