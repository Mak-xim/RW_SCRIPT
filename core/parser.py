from playwright.async_api import async_playwright

from config.logger_config import logger
from config.settings import settings

















async def parse_trains(custom_url: str = None) -> list | None:
    """Parse trains from RW.BY (can accept custom URL)"""

    logger.info("Starting parsing trains")

    url = custom_url or settings.RWBY_URL

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        try:
            logger.info(f"Открываем страницу: {url}")
            await page.goto(url, timeout=settings.RWBY_TIMEOUT)
            await page.wait_for_load_state("networkidle")
            await page.wait_for_selector(".sch-table__row", timeout=100000)

            trains = []
            all_rows = await page.query_selector_all(".sch-table__row")

            for row in all_rows[1:]:
                train_route_el = await row.query_selector(".train-route")
                train_from_time_el = await row.query_selector(".train-from-time")

                train_route = (
                    await train_route_el.inner_text()
                    if train_route_el
                    else "Неизвестно"
                )
                train_time = (
                    await train_from_time_el.inner_text()
                    if train_from_time_el
                    else "Неизвестно"
                )

                html = await row.inner_html()
                has_platskart = "Плацкарт" in html and not any(
                    word in html for word in ["Нет мест", "0 мест"]
                )

                trains.append(
                    {
                        "train_route": train_route.replace("\xa0", " "),
                        "train_from_time": train_time,
                        "has_platskart": has_platskart,
                    }
                )

            return trains

        except Exception as e:
            logger.error(f"Ошибка при парсинге: {e}")
            return None
        finally:
            await browser.close()
