import tkinter as tk
from tkinter import ttk, messagebox
from pprint import pprint
import requests
import logging

logging.basicConfig(level=logging.DEBUG, filename='app.log', filemode='a',
                    format='%(asctime)s - %(levelname)s - %(message)s')

class EZSCableRouteCalculatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор стоимости технологического присоединения ЭЗС")
        self.root.geometry("1200x700")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Создание вкладок
        self.targets_tab = ttk.Frame(self.notebook)
        self.ezs_tab = ttk.Frame(self.notebook)
        self.route_tab = ttk.Frame(self.notebook)
        self.operational_tab = ttk.Frame(self.notebook)
        self.transformer_tab = ttk.Frame(self.notebook)
        self.heatmap_tab = ttk.Frame(self.notebook)
        self.placement_tab = ttk.Frame(self.notebook)
        self.financial_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.targets_tab, text="Целевые показатели")
        self.notebook.add(self.ezs_tab, text="Параметры ЭЗС")
        self.notebook.add(self.route_tab, text="Параметры трассы")
        self.notebook.add(self.operational_tab, text="Операционные расходы")
        self.notebook.add(self.transformer_tab, text="Трансформаторные мощности")
        self.notebook.add(self.heatmap_tab, text="Тепловая карта")
        self.notebook.add(self.placement_tab, text="Карта размещения ТП")
        self.notebook.add(self.financial_tab, text="Финансовые расчеты")

        # Инициализация переменных
        self.power_var = tk.DoubleVar(value=100)
        self.address_var = tk.StringVar()
        self.route_length_var = tk.DoubleVar(value=250)
        self.cable_material_var = tk.StringVar(value="Медь")

        # Заголовки для списков
        self.transformer_data = {
            "ТП_1": {"power": 3.2, "load": 0.288},
            "ТП_2": {"power": 3.2, "load": 0.016},
            "ТП_3": {"power": 2.5, "load": 0.3},
            "ТП_4": {"power": 2.5, "load": 0.188},
            "ТП_5": {"power": 5, "load": 0.25},
        }

        # Создаем все вкладки
        self.create_targets_tab()
        self.create_ezs_tab()
        self.create_route_tab()
        self.create_operational_tab()
        self.create_transformer_tab()
        self.create_heatmap_tab()
        self.create_placement_tab()
        self.create_financial_tab()

        # Для отладки
        self.log_text = None
        self.create_log_tab()

    # Метод логирования
    def log(self, message: str):
        logging.debug(message)
        if self.log_text:
            self.log_text.configure(state='normal')
            self.log_text.insert(tk.END, f"{message}\n")
            self.log_text.configure(state='disabled')
            self.log_text.see(tk.END)


    def create_ezs_tab(self):
        frame = self.ezs_tab
        ttk.Label(frame, text="Мощность ЭЗС, кВт:").grid(row=0, column=0, padx=10, pady=10)
        ttk.Entry(frame, textvariable=self.power_var).grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(frame, text="Лог выбранных ЭЗС:").grid(row=1, column=0, padx=10, pady=10)
        self.selected_ezs_log = tk.StringVar()
        ttk.Entry(frame, textvariable=self.selected_ezs_log, state='readonly', width=40).grid(row=1, column=1, padx=10, pady=10)

        ttk.Button(frame, text="Выбрать ЭЗС и количество", command=self.open_ezs_catalog).grid(row=1, column=2, padx=5, pady=10)

    def open_ezs_catalog(self):
        ezs_list = [
            {"name": "ЭЗС-1", "power": 20},
            {"name": "ЭЗС-2", "power": 50},
            {"name": "ЭЗС-3", "power": 100},
            {"name": "ЭЗС-4", "power": 150},
        ]
        popup = tk.Toplevel(self.root)
        popup.title("Каталог ЭЗС")
        popup.geometry("500x300")
        popup.columnconfigure(0, weight=1)
        popup.columnconfigure(1, weight=1)
        popup.columnconfigure(2, weight=1)

        ttk.Label(popup, text="Название").grid(row=0, column=0)
        ttk.Label(popup, text="Мощность, кВт").grid(row=0, column=1)
        ttk.Label(popup, text="Количество").grid(row=0, column=2)

        entries = {}
        for i, ezs in enumerate(ezs_list, start=1):
            ttk.Label(popup, text=ezs['name']).grid(row=i, column=0, sticky='w')
            ttk.Label(popup, text=str(ezs['power'])).grid(row=i, column=1, sticky='w')
            var = tk.IntVar(value=0)
            entry = ttk.Entry(popup, textvariable=var, width=10)
            entry.grid(row=i, column=2)
            entries[ezs['name']] = var

        def apply():
            counts = {name: var.get() for name, var in entries.items()}
            self.log(f"Выбранные количества ЭЗС: {counts=}")
            items_str = "; ".join([f"{name} x{count}" for name, count in counts.items() if count > 0])
            self.selected_ezs_log.set(items_str)
            popup.destroy()

        ttk.Button(popup, text="Применить", command=apply).grid(row=i+1, column=1, pady=10)
        ttk.Button(popup, text="Закрыть", command=popup.destroy).grid(row=i+1, column=2, pady=10)

    # Вкладка: Целевые показатели
    def create_targets_tab(self):
        cols = ("Показатель", "Значение")
        tree = ttk.Treeview(self.targets_tab, columns=cols, show="headings", height=10)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, anchor=tk.CENTER)
        tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        data = [
            ("Максимальная мощность", "100 кВт"),
            ("Минимальная мощность", "20 кВт"),
            ("Средняя загрузка", "0.5"),
            ("Примерный годовой доход", "1 500 000 руб."),
        ]
        for item in data:
            tree.insert("", tk.END, values=item)

    # Вкладка: Параметры ЭЗС
    def create_ezs_tab(self):
        frame = self.ezs_tab
        ttk.Label(frame, text="Мощность ЭЗС, кВт:").grid(row=0, column=0, padx=10, pady=10)
        ttk.Entry(frame, textvariable=self.power_var).grid(row=0, column=1, padx=10, pady=10)
        ttk.Label(frame, text="Адрес ЭЗС:").grid(row=1, column=0, padx=10, pady=10)
        ttk.Entry(frame, textvariable=self.address_var).grid(row=1, column=1, padx=10, pady=10)
        ttk.Button(frame, text="Перейти к расчёту сметы", command=lambda: self.notebook.select(self.financial_tab)).grid(row=2, column=0, columnspan=2, pady=15)

    # Вкладка: Параметры трассы
    def create_route_tab(self):
        frame = self.route_tab
        ttk.Label(frame, text="Длина трассы, м:").pack(anchor=tk.W, padx=10, pady=5)
        ttk.Entry(frame, textvariable=self.route_length_var).pack(anchor=tk.W, padx=10, pady=5)
        ttk.Label(frame, text="Материал кабеля:").pack(anchor=tk.W, padx=10, pady=5)
        ttk.Combobox(frame, textvariable=self.cable_material_var, values=["Медь", "Алюминий"]).pack(anchor=tk.W, padx=10, pady=5)
        ttk.Button(frame, text="Сохранить параметры трассы", command=self.save_route).pack(pady=10)

    def save_route(self):
        length = self.route_length_var.get()
        material = self.cable_material_var.get()
        self.log(f"Сохранены параметры трассы: длина={length=}, материал={material=}")
        messagebox.showinfo("Сохранено", f"Параметры трассы сохранены: длина = {length} м, материал = {material}")

    # Вкладка: Операционные расходы
    def create_operational_tab(self):
        columns = ("Статья", "Стоимость, руб.")
        tree = ttk.Treeview(self.operational_tab, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor=tk.CENTER)
        tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        items = [
            ("Обслуживание оборудования", "50 000"),
            ("Энергоснабжение", "120 000"),
            ("Зарплата персонала", "300 000"),
        ]
        for item in items:
            tree.insert('', tk.END, values=item)

    # Вкладка: Трансформаторные мощности
    def create_transformer_tab(self):
        columns = ("Подстанция", "Мощность, МВт", "Нагрузка, МВт")
        tree = ttk.Treeview(self.transformer_tab, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor=tk.CENTER)
        tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        for tp, data in self.transformer_data.items():
            tree.insert('', tk.END, values=(tp, data["power"], data["load"]))

    # Вкладка: Тепловая карта, загрузка по API
    def create_heatmap_tab(self):
        frame = self.heatmap_tab
        ttk.Button(frame, text="Обновить тепловую карту", command=self.load_heatmap).pack(pady=10)

        columns = ("Широта", "Долгота", "Интенсивность")
        self.heatmap_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            self.heatmap_tree.heading(col, text=col)
            self.heatmap_tree.column(col, anchor=tk.CENTER)
        self.heatmap_tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

    def load_heatmap(self):
        self.heatmap_tree.delete(*self.heatmap_tree.get_children())
        self.log("Запрошены данные тепловой карты по API")
        try:
            response = requests.get('http://127.0.0.1:5000/heatmap', timeout=5)
            response.raise_for_status()
            data = response.json()
            pprint(data)
            for item in data:
                self.heatmap_tree.insert('', tk.END, values=(item['latitude'], item['longitude'], item['intensity']))
            self.log("Тепловая карта обновлена")
        except Exception as e:
            self.log(f"Ошибка загрузки тепловой карты: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить тепловую карту: {e}")

    # Вкладка: Карта размещения ТП
    def create_placement_tab(self):
        ttk.Label(self.placement_tab, text="Здесь размещается карта размещения ТП").pack(padx=10, pady=10)

    # Вкладка: Финансовые расчёты, загрузка по API
    def create_financial_tab(self):
        frame = self.financial_tab
        ttk.Button(frame, text="Загрузить и расcчитать смету", command=self.load_and_calculate_budget).pack(pady=10)

        columns = ("Расстояние, м", "Мощность, кВт", "Общая стоимость, руб.", "Описание")
        self.budget_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            self.budget_tree.heading(col, text=col)
            self.budget_tree.column(col, anchor=tk.CENTER)
        self.budget_tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

    def load_and_calculate_budget(self):
        self.budget_tree.delete(*self.budget_tree.get_children())
        power = self.power_var.get()
        self.log(f"Запрошена смета с power_kw={power=}")
        try:
            response = requests.get(f"http://127.0.0.1:5000/calculate?power_kw={power}", timeout=5)
            response.raise_for_status()
            data = response.json()
            pprint(data)
            self.budget_tree.insert('', tk.END, values=(data['distance_m'], data['power_kw'], data['total_cost'], data['description']))
            self.log("Смета успешно загружена")
        except Exception as e:
            self.log(f"Ошибка загрузки сметы: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить смету: {e}")

    # Вкладка для логов
    def create_log_tab(self):
        log_tab = ttk.Frame(self.root)
        self.notebook.add(log_tab, text="Логи")
        self.log_text = tk.Text(log_tab, state='disabled')
        self.log_text.pack(expand=True, fill=tk.BOTH)

def main():
    import requests
    root = tk.Tk()
    app = EZSCableRouteCalculatorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()