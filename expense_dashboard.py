import json
import os
import datetime
import tkinter as tk
from tkinter import ttk, messagebox

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None


FILE_NAME = "daily_expenses.json"


class MoneyTracker:
    def __init__(self):
        self.items = []
        self.load_file()

    def load_file(self):
        if os.path.exists(FILE_NAME):
            try:
                with open(FILE_NAME, "r") as file:
                    self.items = json.load(file)
            except:
                self.items = []

    def save_file(self):
        with open(FILE_NAME, "w") as file:
            json.dump(self.items, file, indent=4)

    def add(self, date, category, amount, note):
        if date == "":
            date = str(datetime.date.today())

        try:
            datetime.datetime.strptime(date, "%Y-%m-%d")
            amount = float(amount)
        except:
            raise ValueError("Enter correct date and amount")

        self.items.append({
            "date": date,
            "category": category,
            "amount": amount,
            "note": note
        })

        self.save_file()

    def get_all(self):
        return sorted(self.items, key=lambda x: x["date"], reverse=True)

    def get_month_data(self, year, month):
        prefix = f"{year}-{month:02d}"
        return [x for x in self.items if x["date"].startswith(prefix)]

    def create_report(self, year, month):
        data = self.get_month_data(year, month)

        if not data:
            return "No expense records found."

        total = sum(x["amount"] for x in data)

        category_total = {}
        for item in data:
            cat = item["category"]
            category_total[cat] = category_total.get(cat, 0) + item["amount"]

        text = f"Expense Summary - {year}-{month:02d}\n"
        text += f"Total Spent: ₹{total:.2f}\n\n"

        for cat, amt in category_total.items():
            percent = (amt / total) * 100
            text += f"{cat}: ₹{amt:.2f} ({percent:.1f}%)\n"

        highest = max(category_total, key=category_total.get)
        text += f"\nHighest Spending: {highest}"

        return text

    def chart_data(self, year=None, month=None):
        if year and month:
            data = self.get_month_data(year, month)
        else:
            data = self.items

        result = {}
        for item in data:
            cat = item["category"]
            result[cat] = result.get(cat, 0) + item["amount"]

        return result


class ExpenseUI:
    def __init__(self, root):
        self.store = MoneyTracker()
        self.root = root
        self.root.title("Simple Expense Tracker")
        self.root.geometry("850x650")

        self.build_ui()
        self.load_table()

    def build_ui(self):
        left = ttk.LabelFrame(self.root, text="Add Expense", padding=15)
        left.pack(side="left", fill="y", padx=15, pady=15)

        self.date_var = tk.StringVar(value=str(datetime.date.today()))
        self.cat_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.note_var = tk.StringVar()

        ttk.Label(left, text="Date").pack(anchor="w")
        ttk.Entry(left, textvariable=self.date_var).pack(fill="x", pady=5)

        ttk.Label(left, text="Category").pack(anchor="w")
        ttk.Entry(left, textvariable=self.cat_var).pack(fill="x", pady=5)

        ttk.Label(left, text="Amount").pack(anchor="w")
        ttk.Entry(left, textvariable=self.amount_var).pack(fill="x", pady=5)

        ttk.Label(left, text="Note").pack(anchor="w")
        ttk.Entry(left, textvariable=self.note_var).pack(fill="x", pady=5)

        ttk.Button(left, text="Add Expense", command=self.add_expense).pack(fill="x", pady=10)

        right = ttk.Frame(self.root, padding=10)
        right.pack(side="right", fill="both", expand=True)

        table_frame = ttk.LabelFrame(right, text="Expense List", padding=10)
        table_frame.pack(fill="both", expand=True)

        self.table = ttk.Treeview(
            table_frame,
            columns=("Date", "Category", "Amount", "Note"),
            show="headings"
        )

        for col in ("Date", "Category", "Amount", "Note"):
            self.table.heading(col, text=col)
            self.table.column(col, width=140)

        self.table.pack(fill="both", expand=True)

        bottom = ttk.LabelFrame(right, text="Reports", padding=10)
        bottom.pack(fill="x", pady=10)

        self.year_var = tk.StringVar(value=str(datetime.date.today().year))
        self.month_var = tk.StringVar(value=f"{datetime.date.today().month:02d}")

        ttk.Label(bottom, text="Year").pack(side="left")
        ttk.Entry(bottom, textvariable=self.year_var, width=8).pack(side="left", padx=5)

        ttk.Label(bottom, text="Month").pack(side="left")
        ttk.Entry(bottom, textvariable=self.month_var, width=5).pack(side="left", padx=5)

        ttk.Button(bottom, text="Show Summary", command=self.show_summary).pack(side="left", padx=10)
        ttk.Button(bottom, text="Show Chart", command=self.show_chart).pack(side="left")

        self.report_box = tk.Text(bottom, height=10)
        self.report_box.pack(fill="x", pady=10)

    def add_expense(self):
        try:
            self.store.add(
                self.date_var.get(),
                self.cat_var.get(),
                self.amount_var.get(),
                self.note_var.get()
            )

            self.amount_var.set("")
            self.note_var.set("")
            self.load_table()

            messagebox.showinfo("Success", "Expense saved")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def load_table(self):
        for row in self.table.get_children():
            self.table.delete(row)

        for item in self.store.get_all():
            self.table.insert("", "end", values=(
                item["date"],
                item["category"],
                item["amount"],
                item["note"]
            ))

    def show_summary(self):
        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
        except:
            messagebox.showerror("Error", "Enter valid year and month")
            return

        report = self.store.create_report(year, month)

        self.report_box.delete(1.0, tk.END)
        self.report_box.insert(tk.END, report)

    def show_chart(self):
        if plt is None:
            messagebox.showwarning("Missing", "Install matplotlib")
            return

        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            report = self.store.chart_data(year, month)
        except:
            report = self.store.chart_data()

        if not report:
            return

        plt.figure(figsize=(7, 7))
        plt.pie(report.values(), labels=report.keys(), autopct="%1.1f%%")
        plt.title("Expense Chart")
        plt.show()


if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseUI(root)
    root.mainloop()