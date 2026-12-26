import unittest,tempfile
from pathlib import Path
from store import Store,cents
class StoreTest(unittest.TestCase):
 def test_lifecycle(self):
  s=Store(":memory:")
  try:
   i=s.save("2026-12-12","Receita","Estágio","Entrada","100,10")
   s.save("2026-12-13","Despesa","Transporte","Ônibus","12.25")
   self.assertEqual(s.totals("2026-12"),(10010,1225,8785))
   s.save("2026-12-12","Receita","Extra","Entrada","200",id=i)
   self.assertEqual(s.totals()[2],18775)
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/"export.csv";s.export(p);self.assertIn("200.00",p.read_text(encoding="utf-8-sig"))
   s.delete(i);self.assertEqual(len(s.list()),1)
   for bad in ["0","1.005","NaN","-1"]:
    with self.assertRaises(ValueError):cents(bad)
  finally:s.close()
if __name__=="__main__":unittest.main()
