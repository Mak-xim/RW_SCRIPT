import asyncio

from config.logger_config import logger
from core.parser import parse_trains
from core.telegram_notifier import send_message

# Интервал проверки (в секундах)
CHECK_INTERVAL = 600  # 10 минута

# Направления и времена поездов, которые нужно проверять
# Ключ = человекочитаемое название, значение = словарь с URL и временем поезда
TARGET_ROUTES = {
    "Витебск → Рогачёв 7 числа (01:10)": {
        "url": "https://pass.rw.by/ru/route/?from=Витебск&to=Рогачёв&date=2025-11-07",
        "time": "01:10",
    },
    "Витебск → Рогачев 6 числа (19:13)": {
        "url": "https://pass.rw.by/ru/route/?from=%D0%92%D0%B8%D1%82%D0%B5%D0%B1%D1%81%D0%BA&from_exp=&from_esr=&to=%D1%80%D0%BE%D0%B3%D0%B0%D1%87%D0%B5%D0%B2&to_exp=&to_esr=&front_date=6+%D0%BD%D0%BE%D1%8F.+2025&date=2025-11-06",
        "time": "19:13",
    },
    "Рогачев → Витебск 9 числа (19:14)": {
        "url": "https://pass.rw.by/ru/route/?from=Рогачев&to=Витебск&date=2025-11-09",
        "time": "19:14",
    },
}


async def main():
    while True:
        logger.info("Начинаем проверку нескольких маршрутов...")
        report = []

        # Проходим по всем направлениям
        for route_name, info in TARGET_ROUTES.items():
            logger.info(f"Проверяем {route_name}")

            # Передаём URL прямо в функцию парсинга
            trains = await parse_trains(custom_url=info["url"])
            target_time = info["time"]

            if not trains:
                logger.warning(f"Для маршрута {route_name} поезда не найдены.")
                report.append(
                    {
                        "train_route": f"❌ {route_name}",
                        "train_from_time": "-",
                        "has_platskart": False,
                    }
                )
                continue

            # Фильтруем только нужное время
            target_trains = [
                t
                for t in trains
                if t.get("train_from_time")
                and t["train_from_time"].startswith(target_time)
            ]

            if not target_trains:
                logger.info(
                    f"Поезд в {target_time} не найден для маршрута {route_name}."
                )
                report.append(
                    {
                        "train_route": f"🚫 {route_name}",
                        "train_from_time": target_time,
                        "has_platskart": False,
                    }
                )
                continue

            has_platskart = any(t.get("has_platskart") for t in target_trains)
            logger.info(f"{route_name}: Плацкарт {'есть' if has_platskart else 'нет'}")

            report.append(
                {
                    "train_route": route_name,
                    "train_from_time": target_time,
                    "has_platskart": has_platskart,
                }
            )

        # Отправляем единое сообщение по всем маршрутам
        await send_message(report)

        logger.info(f"Следующая проверка через {CHECK_INTERVAL} секунд...\n")
        await asyncio.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    asyncio.run(main())
