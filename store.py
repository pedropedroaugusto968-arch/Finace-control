"""Persistência de lançamentos pessoais (valores em centavos)."""
import sqlite3,csv
from decimal import Decimal,InvalidOperation
from datetime import date
from pathlib import Path
def cents(value):
    try:
        amount=Decimal(str(value).strip().replace(",","."))
        if not amount.is_finite() or amount<=0 or amount!=amount.quantize(Decimal(".01")) or amount>Decimal("999999999"): raise ValueError()
        return int(amount*100)
    except (InvalidOperation,ValueError): raise ValueError("Informe um valor positivo com até duas casas decimais.")
def money(value):
    return "R$ "+f"{value/100:,.2f}".replace(",","_").replace(".",",").replace("_",".")
class Store:
    def __init__(self,path="data/finance.sqlite"):
        if path!=":memory:": Path(path).parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(path);self.db.row_factory=sqlite3.Row
        self.db.execute("CREATE TABLE IF NOT EXISTS entries(id INTEGER PRIMARY KEY, day TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('Receita','Despesa')), category TEXT NOT NULL, description TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount>0))")
    def save(self,day,kind,category,description,amount,id=None):
        day=date.fromisoformat(day).isoformat();category=category.strip();description=description.strip()
        if kind not in ("Receita","Despesa") or not category or not description: raise ValueError("Preencha todos os campos.")
        values=(day,kind,category,description,cents(amount))
        with self.db:
            if id is None: return self.db.execute("INSERT INTO entries(day,kind,category,description,amount) VALUES(?,?,?,?,?)",values).lastrowid
            self.db.execute("UPDATE entries SET day=?,kind=?,category=?,description=?,amount=? WHERE id=?",(*values,id));return id
    def delete(self,id):
        with self.db: self.db.execute("DELETE FROM entries WHERE id=?",(id,))
    def list(self,month="",kind="Todos"):
        return [dict(row) for row in self.db.execute("SELECT * FROM entries WHERE (?='' OR substr(day,1,7)=?) AND (?='Todos' OR kind=?) ORDER BY day DESC,id DESC",(month,month,kind,kind))]
    def totals(self,month=""):
        rows=self.list(month);income=sum(r["amount"] for r in rows if r["kind"]=="Receita");expense=sum(r["amount"] for r in rows if r["kind"]=="Despesa");return income,expense,income-expense
    def export(self,path,month="",kind="Todos"):
        with open(path,"w",encoding="utf-8-sig",newline="") as f:
            w=csv.writer(f);w.writerow(["data","tipo","categoria","descricao","valor"])
            for r in self.list(month,kind):w.writerow([r["day"],r["kind"],r["category"],r["description"],f'{Decimal(r["amount"])/100:.2f}'])
    def close(self): self.db.close()
