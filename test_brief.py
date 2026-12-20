import unittest
from pathlib import Path
import json
from brief import render, catalog


def doc(**changes):
    return {"items": [dict({"room":"Зал","example":"nastro","wish":"Читать у окна"}, **changes)]}


class BriefTest(unittest.TestCase):
    def test_examples(self):
        rows = catalog()
        self.assertEqual(len(rows),15)
        for key,row in rows.items():
            output = render(doc(example=key))
            self.assertIn(row['source'],output)
            self.assertIn(row['title'],output)
            self.assertTrue(row['source'].startswith('https://moltimobile.ru/'))

    def test_apartment(self):
        text = render(json.loads(Path(__file__).with_name('apartment.json').read_text(encoding='utf-8')))
        for phrase in ['Не хватает 260 мм','остаток по оси 180 мм','остаток по оси 450 мм','Кабинет','подсветке']:
            self.assertIn(phrase,text)

    def test_comparison(self):
        for size,expected in [(1119,'Не хватает 1 мм'),(1120,'впритык'),(1121,'остаток по оси 1 мм')]:
            self.assertIn(expected, render(doc(depth_mm=size)))

    def test_missing(self):
        result = render(doc(example='mirrors',width_mm=2500))
        self.assertIn('нужен размер изделия по чертежу', result)
        self.assertNotIn('остаток по оси', result)

    def test_units(self):
        for x in [-1,0,False,1.3,'10',None]:
            with self.assertRaises(ValueError):
                render(doc(width_mm=x))

    def test_bad_input(self):
        for d in [None,{}, {'items':[]}, {'items':[13]}, doc(example='bad'), doc(wish=''),doc(room='x\ny'),doc(depth_cm=2)]:
            with self.assertRaises(ValueError):
                render(d)


if __name__ == '__main__':
    unittest.main()
