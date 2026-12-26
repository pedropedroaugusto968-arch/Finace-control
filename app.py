"""Aplicativo desktop Finance Control."""
from datetime import date
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from pathlib import Path
import customtkinter as ctk
from store import Store,money
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
class FinanceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Finance Control • APEX DEV");self.geometry("1060x720");self.minsize(780,620)
        self.store=Store(str(Path(__file__).resolve().parent/"data"/"finance.sqlite"));self.selected=None
        self.configure(fg_color="#111827");self.protocol("WM_DELETE_WINDOW",self.shutdown)
        self.grid_columnconfigure(0,weight=1);self.grid_rowconfigure(3,weight=1)
        header=ctk.CTkFrame(self,fg_color="transparent");header.grid(row=0,column=0,sticky="ew",padx=24,pady=(18,8))
        ctk.CTkLabel(header,text="Finance Control",font=ctk.CTkFont(size=30,weight="bold")).pack(side="left")
        ctk.CTkLabel(header,text="APEX DEV  •  Controle pessoal",text_color="#a2b4cc").pack(side="right")
        cards=ctk.CTkFrame(self,fg_color="transparent");cards.grid(row=1,column=0,sticky="ew",padx=24,pady=10)
        self.kpis=[]
        for i,(title,color) in enumerate([("Receitas","#68e0b4"),("Despesas","#f6a1a7"),("Saldo","#75d9e4")]):
            cards.grid_columnconfigure(i,weight=1);card=ctk.CTkFrame(cards,fg_color="#1c273b");card.grid(row=0,column=i,sticky="ew",padx=5)
            ctk.CTkLabel(card,text=title,text_color="#a5b3ca").pack(anchor="w",padx=16,pady=(10,1))
            val=ctk.CTkLabel(card,text="R$ 0,00",font=ctk.CTkFont(size=24,weight="bold"),text_color=color);val.pack(anchor="w",padx=16,pady=(0,12));self.kpis.append(val)
        toolbar=ctk.CTkFrame(self,fg_color="#1c273b");toolbar.grid(row=2,column=0,sticky="ew",padx=24,pady=8)
        self.month=ctk.StringVar(value=date.today().strftime("%Y-%m"));self.kind_filter=ctk.StringVar(value="Todos")
        ctk.CTkLabel(toolbar,text="Mês (AAAA-MM ou vazio)").pack(side="left",padx=(12,3))
        ctk.CTkEntry(toolbar,textvariable=self.month,width=110).pack(side="left",pady=10)
        ctk.CTkOptionMenu(toolbar,variable=self.kind_filter,values=["Todos","Receita","Despesa"],command=lambda _:self.refresh(),width=100).pack(side="left",padx=8)
        ctk.CTkButton(toolbar,text="Filtrar",width=80,command=self.refresh).pack(side="left",padx=4)
        ctk.CTkButton(toolbar,text="Exportar CSV",width=105,command=self.export).pack(side="right",padx=10)
        body=ctk.CTkFrame(self,fg_color="transparent");body.grid(row=3,column=0,sticky="nsew",padx=24,pady=(8,20));body.grid_columnconfigure(0,weight=3);body.grid_columnconfigure(1,weight=1);body.grid_rowconfigure(0,weight=1)
        table_frame=ctk.CTkFrame(body,fg_color="#1c273b");table_frame.grid(row=0,column=0,sticky="nsew",padx=(0,10))
        style=ttk.Style(self);style.theme_use("clam");style.configure("Treeview",background="#1c273b",fieldbackground="#1c273b",foreground="#e6f0ff",rowheight=32,borderwidth=0);style.configure("Treeview.Heading",background="#28364e",foreground="#e6f0ff");style.map("Treeview",background=[("selected","#237078")])
        cols=("day","kind","category","description","amount")
        self.tree=ttk.Treeview(table_frame,columns=cols,show="headings",selectmode="browse")
        for col,label,width in zip(cols,["Data","Tipo","Categoria","Descrição","Valor"],[90,80,100,160,90]):
            self.tree.heading(col,text=label);self.tree.column(col,width=width,minwidth=60,stretch=True)
        scroll=ttk.Scrollbar(table_frame,orient="vertical",command=self.tree.yview);self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left",fill="both",expand=True,padx=(5,0),pady=5);scroll.pack(side="right",fill="y",pady=5);self.tree.bind("<<TreeviewSelect>>",self.select)
        form=ctk.CTkFrame(body,fg_color="#1c273b");form.grid(row=0,column=1,sticky="nsew")
        self.form_title=ctk.CTkLabel(form,text="Novo lançamento",font=ctk.CTkFont(size=20,weight="bold"));self.form_title.pack(padx=15,pady=(16,8),anchor="w")
        self.fields={};defaults={"Data":date.today().isoformat(),"Tipo":"Despesa","Categoria":"","Descrição":"","Valor":""}
        for name,value in defaults.items():
            ctk.CTkLabel(form,text=name,text_color="#a5b3ca").pack(anchor="w",padx=15,pady=(6,1));v=ctk.StringVar(value=value);self.fields[name]=v
            widget=ctk.CTkOptionMenu(form,variable=v,values=["Receita","Despesa"]) if name=="Tipo" else ctk.CTkEntry(form,textvariable=v)
            widget.pack(fill="x",padx=15)
        for title,cmd in [("Salvar",self.save),("Novo / limpar",self.clear),("Excluir selecionado",self.delete)]:
            ctk.CTkButton(form,text=title,command=cmd).pack(fill="x",padx=15,pady=(10,0))
        self.refresh()
    def refresh(self):
        m=self.month.get().strip()
        if m:
            try: date.fromisoformat(m+"-01")
            except ValueError: messagebox.showerror("Mês inválido","Use AAAA-MM ou deixe vazio.");return
        for item in self.tree.get_children():self.tree.delete(item)
        self.records={r["id"]:r for r in self.store.list(m,self.kind_filter.get())}
        for id,r in self.records.items(): self.tree.insert("", "end",iid=str(id),values=(r["day"],r["kind"],r["category"],r["description"],money(r["amount"])))
        for label,n in zip(self.kpis,self.store.totals(m)):label.configure(text=money(n))
    def select(self,_):
        sel=self.tree.selection()
        if not sel:return
        self.selected=int(sel[0]);r=self.records[self.selected];self.form_title.configure(text="Editar lançamento")
        for name,key in [("Data","day"),("Tipo","kind"),("Categoria","category"),("Descrição","description")]:self.fields[name].set(r[key])
        self.fields["Valor"].set(f'{r["amount"]/100:.2f}')
    def clear(self):
        self.selected=None;self.form_title.configure(text="Novo lançamento")
        for k,v in {"Data":date.today().isoformat(),"Tipo":"Despesa","Categoria":"","Descrição":"","Valor":""}.items(): self.fields[k].set(v)
        self.tree.selection_remove(*self.tree.selection())
    def save(self):
        try:self.store.save(*(self.fields[k].get() for k in ["Data","Tipo","Categoria","Descrição","Valor"]),id=self.selected)
        except ValueError as e:messagebox.showerror("Lançamento inválido",str(e));return
        self.clear();self.refresh()
    def delete(self):
        if self.selected is not None and messagebox.askyesno("Excluir","Excluir o lançamento selecionado?"):
            self.store.delete(self.selected);self.clear();self.refresh()
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")])
        if path:
            self.store.export(path,self.month.get(),self.kind_filter.get());messagebox.showinfo("Exportação","Arquivo salvo.")
    def shutdown(self):self.store.close();self.destroy()
if __name__=="__main__": FinanceApp().mainloop()
