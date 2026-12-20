"""Локальное ТЗ на предварительный расчёт. Все входные размеры в мм."""
from pathlib import Path
import csv
import json
import argparse

QUESTIONS = {
    "sofa": "Сколько останется от края сиденья до подушки? Какие части можно переставить? Если нужен сон, прошу указать размер после раскладки.",
    "bed": "Сверить толщину и массу матраса, высоту спального места, положение тумб и путь заноса изголовья.",
    "wall": "Нужны развёртка от чистого пола, стыки, полный вынос, крепёж и места выводов. Как обслуживать подсветку?",
    "chair": "Уточнить ширину между подлокотниками, высоту сиденья, общую глубину и место для ног в рабочих положениях.",
}
AXES = {"width_mm": "ширина", "depth_mm": "глубина", "height_mm": "высота"}


def catalog():
    with Path(__file__).with_name("examples.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    lookup = {row["id"]: row for row in rows}
    if len(lookup) != len(rows):
        raise ValueError("Повтор id в examples.csv")
    return lookup


def validate(item, index):
    if not isinstance(item, dict):
        raise ValueError("Каждая позиция должна быть объектом JSON")
    unknown = item.keys() - (set(AXES) | {"example", "room", "wish"})
    if unknown:
        raise ValueError("Неизвестные поля " + ", ".join(sorted(unknown)))
    for field in ("example", "room", "wish"):
        value = item.get(field)
        if not isinstance(value, str) or not value.strip() or len(value.splitlines()) != 1:
            raise ValueError("Заполните одной строкой поле " + field)
    if item["example"] not in index:
        raise ValueError("Нет такого примера в examples.csv")
    for field in AXES:
        if field in item and (type(item[field]) is not int or item[field] <= 0):
            raise ValueError("Нужен положительный целый размер в мм для " + field)


def render(doc):
    if not isinstance(doc, dict) or set(doc) != {"items"} or not isinstance(doc["items"], list) or not doc["items"]:
        raise ValueError("Нужен непустой список items")
    index = catalog()
    lines = ["# Прошу рассчитать мебель по комнатам", "",
             "Размеры в мм. Указана свободная зона. Примеры Molti Mobile для обсуждения конструкции."]
    for number, item in enumerate(doc["items"], start=1):
        validate(item, index)
        ref = index[item["example"]]
        lines += ["", f"## {number}. {item['room']} / {ref['title']}", "",
                  item["wish"], "", f"[Пример Molti Mobile]({ref['source']}). {ref['note']}", ""]
        for field, axis in AXES.items():
            zone = item.get(field)
            size = int(ref[field]) if ref[field] else None
            if zone is None and size is None:
                continue
            if zone is None:
                note = f"у примера {size} мм, свободную зону нужно измерить"
            elif size is None:
                note = f"доступно {zone} мм, нужен размер изделия по чертежу"
            elif size > zone:
                note = f"доступно {zone} мм, у примера {size} мм. Не хватает {size-zone} мм. Предложите другую конфигурацию"
            elif size == zone:
                note = f"{size} мм впритык, нет запаса на монтаж"
            else:
                note = f"доступно {zone} мм, у примера {size} мм, остаток по оси {zone-size} мм"
            lines.append(f"- {axis.capitalize()} · {note}.")
        lines.extend(["", QUESTIONS[ref["kind"]]])
    lines.extend(["", "## Что включить в смету", "",
                  "Прошу разбить расчёт по изделиям, указать обивку и наполнение, отдельно показать доставку, подъём и монтаж. Какой срок до установки? Когда можно провести замер с образцами тканей?",
                  "", "До производства прошу проверить проходы, двери, занос и монтажные зазоры на чертеже.", ""])
    return "\n".join(lines)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    args = cli.parse_args()
    try:
        print(render(json.loads(args.file.read_text(encoding="utf-8-sig"))), end="")
    except (OSError, ValueError) as err:
        cli.error(str(err))
