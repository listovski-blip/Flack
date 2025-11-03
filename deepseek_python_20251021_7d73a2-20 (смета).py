import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
import math

class EZSCableRouteCalculatorGUI:
    """Графический интерфейс для калькулятора стоимости технологического присоединения ЭЗС"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор стоимости технологического присоединения ЭЗС")
        self.root.geometry("1200x700")
        
        # Создаем экземпляр калькулятора
        self.calculator = EZSCableRouteCalculator()
        
        # Загружаем данные из Excel файлов
        self.load_excel_data()
        
        # Создаем и размещаем элементы интерфейса
        self.create_widgets()
    
    def load_excel_data(self):
        """Загрузка данных из Excel файлов"""
        try:
            # Загружаем данные о трансформаторных мощностях
            self.transformer_data = {
                'ТП_1': {'power': 3.2, 'load': 0.288},
                'ТП_2': {'power': 3.2, 'load': 0.016},
                'ТП_3': {'power': 2.5, 'load': 0.3},
                'ТП_4': {'power': 2.5, 'load': 0.188},
                'ТП_5': {'power': 5, 'load': 0.25},
                'ТП_6': {'power': 5, 'load': 0.188},
                'ТП_7': {'power': 5, 'load': 0.325},
                'ТП_8': {'power': 5, 'load': 0},
                'ТП_9': {'power': 2.5, 'load': 0},
                'ТП_10': {'power': 2.5, 'load': 0.1},
                'ТП_11': {'power': 2.5, 'load': 0.405},
                'ТП_12': {'power': 2.5, 'load': 0.575},
                'ТП_13': {'power': 2.5, 'load': 0.725},
                'ТП_14': {'power': 1.26, 'load': 0.422},
                'ТП_15': {'power': 1.26, 'load': 0.032},
                'ТП_16': {'power': 3.2, 'load': 0.608},
                'ТП_17': {'power': 2.5, 'load': 0.425},
                'ТП_18': {'power': 1.26, 'load': 0.145},
                'ТП_19': {'power': 2.5, 'load': 0.413},
                'ТП_20': {'power': 5, 'load': 0.825},
                'ТП_21': {'power': 2.5, 'load': 0.238},
                'ТП_22': {'power': 2, 'load': 0.25},
                'ТП_23': {'power': 2.5, 'load': 0.35},
                'ТП_24': {'power': 2.5, 'load': 0.25},
                'ТП_25': {'power': 5, 'load': 0},
                'ТП_26': {'power': 0, 'load': 0}
            }
            
            # Загружаем тепловую карту зарядных сессий
            self.heatmap_data = [
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 1, 2, 1, 2, 1, 1, 1, 2, 2, 2, 1, 1, 1, 1],
                [1, 1, 1, 3, 1, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1],
                [1, 1, 1, 1, 3, 1, 1, 1, 3, 1, 1, 1, 1, 1, 1],
                [1, 1, 2, 2, 1, 1, 2, 1, 1, 1, 1, 2, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 1, 1],
                [1, 1, 1, 2, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 2, 1, 1, 2, 1, 1, 2, 3, 1, 1, 2, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 1, 1],
                [1, 1, 3, 2, 1, 1, 2, 1, 1, 1, 1, 2, 2, 1, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 3, 1, 1, 1],
                [2, 1, 1, 2, 3, 1, 2, 1, 1, 1, 1, 1, 2, 1, 1],
                [1, 1, 1, 1, 3, 1, 1, 1, 3, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 3, 2, 1, 2, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1]
            ]
            
            # Загружаем данные о размещении ТП
            self.tp_placement_data = [
                # строка, столбец, НАИМЕНОВАНИЕ, Сетевой район, Регион, Адрес, Класс напряжения, Мощность, Загрузка, расстояние
                [8, 5, "БКРП 22650", "Западный", "Санкт-Петербург", "ул. ГЛУХАРСКАЯ, д.11 к.1 Стр.1", "10", "", "", 320],
                [3, 12, "БКРП 29360", "Западный", "Санкт-Петербург", "просп. КОРОЛЕВА, д.57 к.2", "10/0.4", "0.126", "", 275],
                [11, 7, "БКРП Газпромнефть", "Западный", "Санкт-Петербург", "ул. ВЫСОТНАЯ, д.1а Стр.1", "20", "", "", 480],
                [6, 9, "БКРТП 22250", "Западный", "Санкт-Петербург", "ул. НОВОСЕЛЬКОВСКАЯ, д.46", "10/0.4", "2.5", "", 190],
                [14, 3, "БКРТП 22280", "Западный", "Санкт-Петербург", "ул. ИЛЬЮШИНА, д.22 Лит.А", "10/0.4", "2.5", "0.1", 450],
                [2, 8, "БКРТП 22300", "Западный", "Санкт-Петербург", "просп. КОРОЛЕВА, д.7 Лит.А", "10/0.4", "2.5", "0.063", 380],
                [9, 11, "БКРТП 22500", "Западный", "Санкт-Петербург", "ул. АКАДЕМИКА ХАРИТОНА, д.8 Лит.У", "10/0.4", "5.126", "", 290],
                [5, 6, "БКРТП 22505", "Западный", "Санкт-Петербург", "ул. АКАДЕМИКА ХАРИТОНА, д.8 Лит.У", "10/0.4", "5", "0", 410],
                [12, 4, "БКРТП 22510", "Западный", "Санкт-Петербург", "ул. ПЛЕСЕЦКАЯ, д.10", "10/0.4", "3.2", "0.288", 340],
                [7, 10, "БКРТП 22520", "Западный", "Санкт-Петербург", "просп. КОМЕНДАНТСКИЙ, д.69 Стр.1", "10/0.4", "3.2", "0.016", 260],
                [4, 7, "БКРТП 22530", "Западный", "Санкт-Петербург", "ул. ГЛУХАРСКАЯ, д.27 к.1 Стр.1", "10/0.4", "2.5", "0.3", 390],
                [10, 2, "БКРТП 22540", "Западный", "Санкт-Петербург", "просп. КОРОЛЕВА, д.72 к.1", "10/0.4", "2.5", "0.188", 470],
                [13, 9, "БКРТП 22550", "Западный", "Санкт-Петербург", "просп. КОМЕНДАНТСКИЙ, д.66 к.1", "10/0.4", "5", "0.25", 220],
                [1, 5, "БКРТП 22560", "Западный", "Санкт-Петербург", "аллея АРЦЕУЛОВСКАЯ, д.19", "10/0.4", "5", "0.188", 330],
                [8, 8, "БКРТП 22570", "Западный", "Санкт-Петербург", "", "10/0.4", "5", "0.325", 280],
                [6, 3, "БКРТП 22580", "Западный", "Санкт-Петербург", "просп. АВИАКОНСТРУКТОРОВ, д.67 к.1 Стр.1", "10/0.4", "5", "0", 360],
                [11, 6, "БКРТП 22660", "Западный", "Санкт-Петербург", "ул. ЗАПОВЕДНАЯ, д.30 Лит.А", "10/0.4", "2.5", "0", 440],
                [3, 4, "БКРТП 22680", "Западный", "Санкт-Петербург", "ул. НОВООРЛОВСКАЯ, д.94 Лит.В", "10/0.4", "2.5", "0.1", 310],
                [14, 11, "БКРТП 22690", "Западный", "Санкт-Петербург", "шоссе СУЗДАЛЬСКОЕ, д.26 к.2", "10/0.4", "2.5", "0.405", 270],
                [5, 10, "БКРТП 29000", "Западный", "Санкт-Петербург", "просп. БОГАТЫРСКИЙ, д.60 к.1 Лит.А", "10/0.4", "2.5", "0.575", 350],
                [9, 1, "БКРТП 29010", "Западный", "Санкт-Петербург", "ул. ОПТИКОВ, д.47 к.1 Лит.А", "10/0.4", "2.5", "0.725", 240],
                [12, 8, "БКРТП 29020", "Западный", "Санкт-Петербург", "пер. ЛЫЖНЫЙ, д.5 Лит.А", "10/0.4", "1.26", "0.422", 400],
                [7, 5, "БКРТП 29030", "Западный", "Санкт-Петербург", "ул. МЕБЕЛЬНАЯ, д.47 к.1 Лит.А", "10/0.4", "1.26", "0.032", 320],
                [4, 9, "БКРТП 29060", "Западный", "Санкт-Петербург", "", "10/0.4", "3.2", "0.608", 290],
                [10, 4, "БКРТП 29070", "Западный", "Санкт-Петербург", "ул. ТУРИСТСКАЯ, д.15 к.1 Лит.А", "10/0.4", "2.5", "0.425", 370],
                [13, 2, "БКРТП 29077", "Западный", "Санкт-Петербург", "ул. МЕБЕЛЬНАЯ, д.11 Лит.А", "10/0.4", "1.26", "0.145", 420],
                [1, 7, "БКРТП 29090", "Западный", "Санкт-Петербург", "пер. ГОРОХОВ, д.5 Лит.А", "10/0.4", "2.5", "0.413", 250],
                [8, 12, "БКРТП 29110", "Западный", "Санкт-Петербург", "ул. ОПТИКОВ, д.54 Лит.И", "10/0.4", "5", "0.825", 180],
                [6, 1, "БКРТП 29150", "Западный", "Санкт-Петербург", "ул. 3-Я ЛИНИЯ 2-Й ПОЛОВИНЫ, д.61 Лит.Б", "10/0.4", "2.5", "0.238", 460],
                [11, 10, "БКРТП 29170", "Западный", "Санкт-Петербург", "ул. ПОКЛОННОГОРСКАЯ, д.44 Лит.А", "10/0.4", "2", "0.25", 300]
            ]
            
            # Цены для тепловой карты
            self.selling_price = 8.0  # руб/кВт·ч - цена продажи через ЭЗС
            self.purchase_price = 4.5  # руб/кВт·ч - цена покупки у гарантирующего поставщика
            
        except Exception as e:
            messagebox.showwarning("Внимание", f"Ошибка загрузки данных: {str(e)}")
    
    def create_widgets(self):
        # Основной контейнер с прокруткой
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Создаем вкладки
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Вкладка целевых показателей
        targets_frame = ttk.Frame(notebook)
        notebook.add(targets_frame, text="Целевые показатели")
        
        # Вкладка параметров ЭЗС
        ezs_frame = ttk.Frame(notebook)
        notebook.add(ezs_frame, text="Параметры ЭЗС")
        
        # Вкладка параметров трассы
        route_frame = ttk.Frame(notebook)
        notebook.add(route_frame, text="Параметры трассы")
        
        # Вкладка операционных расходов
        operational_frame = ttk.Frame(notebook)
        notebook.add(operational_frame, text="Операционные расходы")
        
        # Вкладка: Тепловая карта
        heatmap_frame = ttk.Frame(notebook)
        notebook.add(heatmap_frame, text="Тепловая карта")
        
        # Вкладка: Карта размещения ТП
        placement_frame = ttk.Frame(notebook)
        notebook.add(placement_frame, text="Карта размещения ТП")
        
        # Вкладка: Финансовые расчеты
        financial_frame = ttk.Frame(notebook)
        notebook.add(financial_frame, text="Финансовые расчеты")
        
        # Вкладка: Формирование реестра ЭЗС
        registry_frame = ttk.Frame(notebook)
        notebook.add(registry_frame, text="Формирование реестра ЭЗС")
        
        # Заполняем вкладки
        self.create_targets_tab(targets_frame)
        self.create_ezs_tab(ezs_frame)
        self.create_route_tab(route_frame)
        self.create_operational_tab(operational_frame)
        self.create_heatmap_tab(heatmap_frame)
        self.create_placement_tab(placement_frame)
        self.create_financial_tab(financial_frame)
        self.create_ezs_registry_tab(registry_frame)
        
        # Кнопка расчета
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.calculate_btn = ttk.Button(
            button_frame, 
            text="Рассчитать смету", 
            command=self.calculate_estimate
        )
        self.calculate_btn.pack(side=tk.RIGHT, padx=5)
        
        self.clear_btn = ttk.Button(
            button_frame, 
            text="Очистить поля", 
            command=self.clear_fields
        )
        self.clear_btn.pack(side=tk.RIGHT, padx=5)

    def create_targets_tab(self, parent):
        """Создание вкладки с целевыми показателями"""
        # Основной фрейм с прокруткой
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Заголовок
        title_label = ttk.Label(scrollable_frame, text="Целевые показатели проекта", 
                               font=("Arial", 12, "bold"))
        title_label.pack(pady=10)
        
        # Таблица целевых показателей
        table_frame = ttk.LabelFrame(scrollable_frame, text="Целевые показатели")
        table_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Заголовки таблицы
        headers = ["№", "Показатель", "Единица измерения", "Значение"]
        for col, header in enumerate(headers):
            ttk.Label(table_frame, text=header, font=("Arial", 9, "bold")).grid(
                row=0, column=col, padx=5, pady=5, sticky=tk.W
            )
        
        # Данные таблицы
        self.target_vars = {}
        targets_data = [
            ("1", "Срок окупаемости", "лет", "7"),
            ("2", "Кол-во медленных ЭЗС для установки", "шт", "3"),
            ("3", "Кол-во быстрых ЭЗС для установки", "шт", "2"),
            ("4", "Общее кол-во ЭЗС для установки", "шт", "5"),
            ("5", "Бюджет (CapEx)", "руб.", "50000000"),
            ("6", "Максимальный объем присоединенной мощности", "кВт", "1000"),
            ("7", "Минимальная расчетная мощность", "кВт", "150")
        ]
        
        for row, (num, name, unit, default_value) in enumerate(targets_data, 1):
            # Номер
            ttk.Label(table_frame, text=num).grid(row=row, column=0, padx=5, pady=2, sticky=tk.W)
            
            # Название показателя
            ttk.Label(table_frame, text=name).grid(row=row, column=1, padx=5, pady=2, sticky=tk.W)
            
            # Единица измерения
            ttk.Label(table_frame, text=unit).grid(row=row, column=2, padx=5, pady=2, sticky=tk.W)
            
            # Поле для значения
            var = tk.StringVar(value=default_value)
            self.target_vars[name] = var
            entry = ttk.Entry(table_frame, textvariable=var, width=15)
            entry.grid(row=row, column=3, padx=5, pady=2, sticky=tk.W)

    def create_ezs_tab(self, parent):
        """Создание вкладки с параметрами ЭЗС"""
        # Основной фрейм с прокруткой для ЭЗС
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Быстрые зарядные станции (DC)
        fast_frame = ttk.LabelFrame(scrollable_frame, text="Быстрые зарядные станции (DC)")
        fast_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.fast_vars = {}
        row = 0
        for ezs_type, data in self.calculator.physical_model['ezs_parameters']['fast_charging'].items():
            # Создаем фрейм для каждой станции с подробной информацией
            station_frame = ttk.Frame(fast_frame)
            station_frame.grid(row=row, column=0, columnspan=3, sticky=tk.W, padx=5, pady=2)
            
            # Название и мощность
            info_text = f"{ezs_type} ({data['power']} кВт) - {data['ports']}"
            ttk.Label(station_frame, text=info_text).pack(side=tk.LEFT)
            
            # Поле для ввода количества
            var = tk.IntVar(value=0)
            self.fast_vars[ezs_type] = var
            ttk.Spinbox(station_frame, from_=0, to=10, textvariable=var, width=5).pack(side=tk.LEFT, padx=5)
            
            row += 1
        
        # Медленные зарядные станции (AC)
        slow_frame = ttk.LabelFrame(scrollable_frame, text="Медленные зарядные станции (AC)")
        slow_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.slow_vars = {}
        row = 0
        for ezs_type, data in self.calculator.physical_model['ezs_parameters']['slow_charging'].items():
            # Создаем фрейм для каждой станции с подробной информацией
            station_frame = ttk.Frame(slow_frame)
            station_frame.grid(row=row, column=0, columnspan=3, sticky=tk.W, padx=5, pady=2)
            
            # Название и мощность
            info_text = f"{ezs_type} ({data['power']} кВт) - {data['ports']}"
            ttk.Label(station_frame, text=info_text).pack(side=tk.LEFT)
            
            # Поле для ввода количества
            var = tk.IntVar(value=0)
            self.slow_vars[ezs_type] = var
            ttk.Spinbox(station_frame, from_=0, to=10, textvariable=var, width=5).pack(side=tk.LEFT, padx=5)
            
            row += 1
        
        # Коэффициент одновременности
        simult_frame = ttk.Frame(scrollable_frame)
        simult_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(simult_frame, text="Коэффициент одновременности:").pack(side=tk.LEFT)
        self.simult_var = tk.DoubleVar(value=0.8)
        ttk.Spinbox(simult_frame, from_=0.1, to=1.0, increment=0.1, 
                   textvariable=self.simult_var, width=5).pack(side=tk.LEFT, padx=5)
        
        # Информация о расчетной мощности
        self.power_info_label = ttk.Label(scrollable_frame, text="Расчетная мощность: 0 кВт", foreground="blue")
        self.power_info_label.pack(pady=5)
        
        # Привязываем обновление мощности к изменению количества станций
        for var in list(self.fast_vars.values()) + list(self.slow_vars.values()):
            var.trace('w', self.update_power_info)

    def create_route_tab(self, parent):
        """Создание вкладки с параметрами трассы"""
        # Основные параметры трассы
        main_frame = ttk.LabelFrame(parent, text="Основные параметры трассы")
        main_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Длина кабельной трассы
        ttk.Label(main_frame, text="Общая длина кабельной трассы (м):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.length_var = tk.DoubleVar(value=250.0)
        ttk.Entry(main_frame, textvariable=self.length_var, width=10).grid(row=0, column=1, padx=5, pady=2)
        
        # Длина ГНБ (входит в общую длину)
        ttk.Label(main_frame, text="Длина ГНБ (входит в общую):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.hdd_length_var = tk.DoubleVar(value=40.0)
        ttk.Entry(main_frame, textvariable=self.hdd_length_var, width=10).grid(row=1, column=1, padx=5, pady=2)
        
        # Способ прокладки
        ttk.Label(main_frame, text="Способ прокладки:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.laying_method_var = tk.StringVar(value="В земле")
        laying_combo = ttk.Combobox(main_frame, textvariable=self.laying_method_var, 
                                   values=["В земле", "В трубах", "В лотках"], state="readonly", width=10)
        laying_combo.grid(row=2, column=1, padx=5, pady=2)
        
        # Исторический центр
        self.historical_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(main_frame, text="Исторический центр", 
                       variable=self.historical_var).grid(row=3, column=0, columnspan=2, sticky=tk.W, padx=5, pady=2)
        
        # Дополнительные параметры
        additional_frame = ttk.LabelFrame(parent, text="Дополнительные параметры")
        additional_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Количество сервитутов
        ttk.Label(additional_frame, text="Количество сервитутов:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.servitudes_var = tk.IntVar(value=2)
        ttk.Spinbox(additional_frame, from_=0, to=10, textvariable=self.servitudes_var, width=5).grid(row=0, column=1, padx=5, pady=2)
        
        # Площадь восстановления покрытия
        ttk.Label(additional_frame, text="Площадь восстановления (м²):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.restoration_var = tk.DoubleVar(value=30.0)
        ttk.Entry(additional_frame, textvariable=self.restoration_var, width=10).grid(row=1, column=1, padx=5, pady=2)
        
        # Информация о подобранном оборудовании
        self.equipment_info_label = ttk.Label(parent, text="", foreground="green", wraplength=700)
        self.equipment_info_label.pack(pady=5)

    def create_operational_tab(self, parent):
        """Создание вкладки операционных расходов"""
        # Основной фрейм с прокруткой
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Заголовок
        title_label = ttk.Label(scrollable_frame, 
                               text="Эксплуатационные затраты на обслуживание объектов зарядной инфраструктуры\n(среднее значение за 1 месяц)",
                               font=('Arial', 10, 'bold'))
        title_label.pack(pady=10)
        
        # Создаем таблицу операционных расходов
        self.create_operational_table(scrollable_frame)
        
    def create_operational_table(self, parent):
        """Создание таблицы операционных расходов"""
        # Создаем фрейм для таблицы
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовки столбцов
        headers = [
            "Модель станции", 
            "Электроэнергия (руб.)", 
            "Амортизация (руб.)", 
            "Техническое\nобслуживание (руб.)",
            "Аренда земельного\nучастка (руб.)",
            "Всего (руб.)"
        ]
        
        # Создаем заголовки
        for col, header in enumerate(headers):
            label = ttk.Label(table_frame, text=header, borderwidth=1, relief="solid", 
                             padding=5, background="#f0f0f0", font=('Arial', 9, 'bold'), justify=tk.CENTER)
            label.grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        # Словарь для хранения переменных
        self.operational_vars = {}
        
        # Данные из файла
        operational_data = self.calculator.get_operational_costs_data()
        
        # Заполняем таблицу данными
        for row, (station_model, costs) in enumerate(operational_data.items(), 1):
            # Название станции
            name_label = ttk.Label(table_frame, text=station_model, borderwidth=1, 
                                  relief="solid", padding=5, wraplength=200)
            name_label.grid(row=row, column=0, sticky="nsew", padx=1, pady=1)
            
            # Переменные для стоимости
            row_vars = {}
            
            # Электроэнергия
            electricity_var = tk.DoubleVar(value=costs['electricity'])
            electricity_entry = ttk.Entry(table_frame, textvariable=electricity_var, width=12)
            electricity_entry.grid(row=row, column=1, sticky="nsew", padx=1, pady=1)
            row_vars['electricity'] = electricity_var
            
            # Амортизация
            amortization_var = tk.DoubleVar(value=costs['amortization'])
            amortization_entry = ttk.Entry(table_frame, textvariable=amortization_var, width=12)
            amortization_entry.grid(row=row, column=2, sticky="nsew", padx=1, pady=1)
            row_vars['amortization'] = amortization_var
            
            # Техническое обслуживание
            maintenance_var = tk.DoubleVar(value=costs['maintenance'])
            maintenance_entry = ttk.Entry(table_frame, textvariable=maintenance_var, width=12)
            maintenance_entry.grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
            row_vars['maintenance'] = maintenance_var
            
            # Аренда земельного участка
            rent_var = tk.DoubleVar(value=costs['rent'])
            rent_entry = ttk.Entry(table_frame, textvariable=rent_var, width=12)
            rent_entry.grid(row=row, column=4, sticky="nsew", padx=1, pady=1)
            row_vars['rent'] = rent_var
            
            # Итоговая сумма (вычисляемое поле)
            total_var = tk.DoubleVar(value=sum([costs['electricity'], costs['amortization'], 
                                              costs['maintenance'], costs['rent']]))
            total_label = ttk.Label(table_frame, textvariable=total_var, borderwidth=1, 
                                   relief="solid", padding=5)
            total_label.grid(row=row, column=5, sticky="nsew", padx=1, pady=1)
            row_vars['total'] = total_var
            
            # Сохраняем переменные
            self.operational_vars[station_model] = row_vars
            
            # Привязываем обновление итога при изменении значений
            for var in [electricity_var, amortization_var, maintenance_var, rent_var]:
                var.trace('w', lambda *args, model=station_model: self.update_operational_total(model))
        
        # Настраиваем веса столбцов для растягивания
        for col in range(6):
            table_frame.columnconfigure(col, weight=1)

    def create_transformer_tab(self, parent):
        """Создание вкладки с трансформаторными мощностями"""
        # Основной фрейм с прокруткой
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Создаем таблицу
        table_frame = ttk.Frame(scrollable_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовки таблицы
        headers = ["ТП", "Установленная мощность, МВА", "Загрузка, МВА", "Свободная мощность, МВА", "Коэфф. загрузки"]
        for col, header in enumerate(headers):
            label = ttk.Label(table_frame, text=header, borderwidth=1, relief="solid", 
                             padding=5, background="#f0f0f0", font=('Arial', 9, 'bold'))
            label.grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        # Заполняем таблицу данными
        row = 1
        total_power = 0
        total_load = 0
        
        for tp_name, data in self.transformer_data.items():
            power = data['power']
            load = data['load']
            free_power = power - load
            load_factor = load / power if power > 0 else 0
            
            total_power += power
            total_load += load
            
            # Название ТП
            ttk.Label(table_frame, text=tp_name, borderwidth=1, relief="solid", padding=3).grid(
                row=row, column=0, sticky="nsew", padx=1, pady=1)
            
            # Установленная мощность
            ttk.Label(table_frame, text=f"{power:.2f}", borderwidth=1, relief="solid", padding=3).grid(
                row=row, column=1, sticky="nsew", padx=1, pady=1)
            
            # Загрузка
            ttk.Label(table_frame, text=f"{load:.3f}", borderwidth=1, relief="solid", padding=3).grid(
                row=row, column=2, sticky="nsew", padx=1, pady=1)
            
            # Свободная мощность
            free_power_label = ttk.Label(table_frame, text=f"{free_power:.3f}", borderwidth=1, relief="solid", padding=3)
            free_power_label.grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
            
            # Подсвечиваем ТП со значительной свободной мощностью
            if free_power >= 1.0:
                free_power_label.configure(background="#d4edda")
            
            # Коэффициент загрузки
            load_factor_label = ttk.Label(table_frame, text=f"{load_factor:.2%}", borderwidth=1, relief="solid", padding=3)
            load_factor_label.grid(row=row, column=4, sticky="nsew", padx=1, pady=1)
            
            # Подсвечиваем перегруженные ТП
            if load_factor > 0.8:
                load_factor_label.configure(background="#f8d7da")
            
            row += 1
        
        # Итоговая строка
        total_free = total_power - total_load
        avg_load_factor = total_load / total_power if total_power > 0 else 0
        
        ttk.Label(table_frame, text="ВСЕГО", borderwidth=1, relief="solid", padding=3, 
                 font=('Arial', 9, 'bold')).grid(row=row, column=0, sticky="nsew", padx=1, pady=1)
        ttk.Label(table_frame, text=f"{total_power:.2f}", borderwidth=1, relief="solid", padding=3,
                 font=('Arial', 9, 'bold')).grid(row=row, column=1, sticky="nsew", padx=1, pady=1)
        ttk.Label(table_frame, text=f"{total_load:.3f}", borderwidth=1, relief="solid", padding=3,
                 font=('Arial', 9, 'bold')).grid(row=row, column=2, sticky="nsew", padx=1, pady=1)
        ttk.Label(table_frame, text=f"{total_free:.3f}", borderwidth=1, relief="solid", padding=3,
                 font=('Arial', 9, 'bold')).grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
        ttk.Label(table_frame, text=f"{avg_load_factor:.2%}", borderwidth=1, relief="solid", padding=3,
                 font=('Arial', 9, 'bold')).grid(row=row, column=4, sticky="nsew", padx=1, pady=1)
        
        # Настраиваем веса столбцов
        for col in range(5):
            table_frame.columnconfigure(col, weight=1)

    def create_heatmap_tab(self, parent):
        """Создание вкладки с тепловой картой"""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="Тепловая карта зарядных сессий региона", 
                               font=("Arial", 12, "bold"))
        title_label.pack(pady=10)
        
        # Параметры цен
        price_frame = ttk.LabelFrame(main_frame, text="Параметры цен")
        price_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(price_frame, text="Цена продажи э/э через ЭЗС (руб/кВт·ч):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.selling_price_var = tk.DoubleVar(value=self.selling_price)
        ttk.Entry(price_frame, textvariable=self.selling_price_var, width=10).grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(price_frame, text="Цена покупки э/э у Гарантирующего поставщика (руб/кВт·ч):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.purchase_price_var = tk.DoubleVar(value=self.purchase_price)
        ttk.Entry(price_frame, textvariable=self.purchase_price_var, width=10).grid(row=1, column=1, padx=5, pady=2)
        
        # Кнопка обновления расчетов
        ttk.Button(price_frame, text="Обновить расчеты", 
                  command=self.update_heatmap_calculations).grid(row=0, column=2, rowspan=2, padx=10, pady=2)
        
        # Создаем редактируемую таблицу тепловой карты
        heatmap_table_frame = ttk.LabelFrame(main_frame, text="Редактируемая тепловая карта (сессий/сутки)")
        heatmap_table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Создаем таблицу для редактирования
        self.heatmap_vars = []
        for i in range(15):
            row_vars = []
            for j in range(15):
                var = tk.StringVar(value=str(self.heatmap_data[i][j]))
                entry = ttk.Entry(heatmap_table_frame, textvariable=var, width=3, justify='center')
                entry.grid(row=i, column=j, padx=1, pady=1)
                row_vars.append(var)
            self.heatmap_vars.append(row_vars)
        
        # Информация о расчетах
        self.heatmap_info_label = ttk.Label(main_frame, text="", font=('Arial', 10))
        self.heatmap_info_label.pack(pady=5)
        
        # Кнопка обновления тепловой карты
        ttk.Button(main_frame, text="Обновить тепловую карту", 
                  command=self.update_heatmap_data).pack(pady=5)
        
        # Обновляем информацию о расчетах
        self.update_heatmap_info()

    def update_heatmap_data(self):
        """Обновление данных тепловой карты из полей ввода"""
        try:
            for i in range(15):
                for j in range(15):
                    value = int(self.heatmap_vars[i][j].get())
                    self.heatmap_data[i][j] = value
            self.update_heatmap_info()
            messagebox.showinfo("Успех", "Тепловая карта обновлена")
        except ValueError:
            messagebox.showerror("Ошибка", "Все значения должны быть целыми числами")

    def update_heatmap_info(self):
        """Обновление информации о расчетах по тепловой карте"""
        total_sessions = sum(sum(row) for row in self.heatmap_data)
        avg_sessions_per_cell = total_sessions / (len(self.heatmap_data) * len(self.heatmap_data[0])) if self.heatmap_data else 0
        
        # Расчет потенциального дохода
        selling_price = self.selling_price_var.get()
        purchase_price = self.purchase_price_var.get()
        margin = selling_price - purchase_price
        
        # Предполагаем, что каждая сессия - это зарядка 50 кВт·ч
        energy_per_session = 50  # кВт·ч
        daily_revenue = total_sessions * energy_per_session * margin
        monthly_revenue = daily_revenue * 30
        yearly_revenue = monthly_revenue * 12
        
        info_text = (f"Всего зарядных сессий в сутки: {total_sessions:.0f} | "
                    f"Среднее на ячейку: {avg_sessions_per_cell:.2f} | "
                    f"Маржа: {margin:.2f} руб/кВт·ч\n"
                    f"Потенциальный доход: {daily_revenue:,.0f} руб/день | "
                    f"{monthly_revenue:,.0f} руб/мес | {yearly_revenue:,.0f} руб/год")
        
        self.heatmap_info_label.config(text=info_text)

    def update_heatmap_calculations(self):
        """Обновление расчетов по тепловой карте при изменении цен"""
        self.update_heatmap_info()

    def create_placement_tab(self, parent):
        """Создание вкладки с картой размещения ТП"""
        # Основной фрейм с прокруткой
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Заголовок
        title_label = ttk.Label(scrollable_frame, text="Карта размещения трансформаторных подстанций в регионе", 
                               font=("Arial", 12, "bold"))
        title_label.pack(pady=10)
        
        # Создаем таблицу
        table_frame = ttk.Frame(scrollable_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовки таблицы
        headers = ["Строка", "Столбец", "Наименование ТП", "Сетевой район", "Регион", "Адрес", 
                  "Класс напряжения", "Мощность, МВА", "Загрузка, МВА", "Расстояние, м"]
        
        for col, header in enumerate(headers):
            label = ttk.Label(table_frame, text=header, borderwidth=1, relief="solid", 
                             padding=3, background="#f0f0f0", font=('Arial', 8, 'bold'), wraplength=120)
            label.grid(row=0, column=col, sticky="nsew", padx=1, pady=1)
        
        # Заполняем таблицу данными
        self.placement_vars = []
        
        for row, tp_data in enumerate(self.tp_placement_data, 1):
            row_vars = []
            for col, value in enumerate(tp_data):
                if col in [0, 1, 9]:  # Числовые поля: строка, столбец, расстояние
                    var = tk.StringVar(value=str(value))
                    entry = ttk.Entry(table_frame, textvariable=var, width=8)
                    entry.grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                elif col in [7, 8]:  # Мощность и загрузка
                    var = tk.StringVar(value=str(value) if value != "" else "0")
                    entry = ttk.Entry(table_frame, textvariable=var, width=10)
                    entry.grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                else:  # Текстовые поля
                    var = tk.StringVar(value=str(value))
                    entry = ttk.Entry(table_frame, textvariable=var, width=15)
                    entry.grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                row_vars.append(var)
            self.placement_vars.append(row_vars)
        
        # Настраиваем веса столбцов для растягивания
        for col in range(len(headers)):
            table_frame.columnconfigure(col, weight=1)
        
        # Информация о карте
        info_frame = ttk.LabelFrame(scrollable_frame, text="Информация о карте размещения")
        info_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Статистика
        self.placement_stats_label = ttk.Label(info_frame, text="", font=('Arial', 9))
        self.placement_stats_label.pack(anchor=tk.W, padx=5, pady=2, fill=tk.X)
        
        # Кнопка обновления статистики
        ttk.Button(info_frame, text="Обновить статистику", 
                  command=self.update_placement_stats).pack(anchor=tk.W, padx=5, pady=5)
        
        # Обновляем статистику при загрузке
        self.update_placement_stats()

    def update_placement_stats(self):
        """Обновление статистики по карте размещения ТП"""
        try:
            total_power = 0
            total_load = 0
            total_distance = 0
            tps_with_data = 0
            
            for row_vars in self.placement_vars:
                # Мощность
                power_str = row_vars[7].get()
                if power_str and power_str != "":
                    power = float(power_str)
                    total_power += power
                    
                    # Загрузка
                    load_str = row_vars[8].get()
                    load = float(load_str) if load_str and load_str != "" else 0
                    total_load += load
                    
                    # Расстояние
                    distance = float(row_vars[9].get())
                    total_distance += distance
                    
                    tps_with_data += 1
            
            avg_load_factor = (total_load / total_power * 100) if total_power > 0 else 0
            avg_distance = total_distance / len(self.placement_vars) if self.placement_vars else 0
            
            stats_text = (f"Суммарная мощность: {total_power:.2f} МВА | "
                         f"Суммарная загрузка: {total_load:.3f} МВА | "
                         f"Средняя загрузка: {avg_load_factor:.1f}% | "
                         f"Среднее расстояние: {avg_distance:.1f} м")
            
            self.placement_stats_label.config(text=stats_text)
            
        except Exception as e:
            self.placement_stats_label.config(text=f"Ошибка расчета статистики: {str(e)}")

    def create_financial_tab(self, parent):
        """Создание вкладки для финансовых расчетов"""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="Информация для финансовых расчетов по проекту", 
                               font=("Arial", 12, "bold"))
        title_label.pack(pady=10)
        
        # Параметры проекта
        params_frame = ttk.LabelFrame(main_frame, text="Параметры проекта")
        params_frame.pack(fill=tk.X, pady=10)
        
        # Срок окупаемости
        ttk.Label(params_frame, text="Срок окупаемости (лет):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.payback_period_var = tk.IntVar(value=7)
        ttk.Entry(params_frame, textvariable=self.payback_period_var, width=10).grid(row=0, column=1, padx=5, pady=2)
        
        # Бюджет проекта
        ttk.Label(params_frame, text="Бюджет проекта (руб):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.project_budget_var = tk.DoubleVar(value=50000000)
        ttk.Entry(params_frame, textvariable=self.project_budget_var, width=15).grid(row=1, column=1, padx=5, pady=2)
        
        # Ставка дисконтирования
        ttk.Label(params_frame, text="Ставка дисконтирования (%):").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.discount_rate_var = tk.DoubleVar(value=10.0)
        ttk.Entry(params_frame, textvariable=self.discount_rate_var, width=10).grid(row=2, column=1, padx=5, pady=2)
        
        # Расчетные показатели
        calc_frame = ttk.LabelFrame(main_frame, text="Расчетные показатели")
        calc_frame.pack(fill=tk.X, pady=10)
        
        self.financial_info_label = ttk.Label(calc_frame, text="Введите параметры и выполните расчет", 
                                            font=('Arial', 10), justify=tk.LEFT)
        self.financial_info_label.pack(padx=10, pady=10, fill=tk.X)
        
        # Кнопка расчета
        ttk.Button(main_frame, text="Рассчитать финансовые показатели", 
                  command=self.calculate_financial_metrics).pack(pady=10)

    def create_ezs_registry_tab(self, parent):
        """Создание вкладки для формирования реестра ЭЗС"""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="Формирование реестра ЭЗС", 
                               font=("Arial", 12, "bold"))
        title_label.pack(pady=10)
        
        # Параметры размещения ЭЗС
        placement_frame = ttk.LabelFrame(main_frame, text="Параметры размещения ЭЗС")
        placement_frame.pack(fill=tk.X, pady=10)
        
        # Координаты тепловой карты
        ttk.Label(placement_frame, text="Номер строки тепловой карты (1-15):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.heatmap_row_var = tk.IntVar(value=8)
        ttk.Spinbox(placement_frame, from_=1, to=15, textvariable=self.heatmap_row_var, width=5).grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(placement_frame, text="Номер столбца тепловой карты (1-15):").grid(row=0, column=2, sticky=tk.W, padx=5, pady=2)
        self.heatmap_col_var = tk.IntVar(value=5)
        ttk.Spinbox(placement_frame, from_=1, to=15, textvariable=self.heatmap_col_var, width=5).grid(row=0, column=3, padx=5, pady=2)
        
        # Минимальная расчетная мощность
        ttk.Label(placement_frame, text="Минимальная расчетная мощность (кВт):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.min_power_var = tk.DoubleVar(value=150.0)
        ttk.Entry(placement_frame, textvariable=self.min_power_var, width=10).grid(row=1, column=1, padx=5, pady=2)
        
        # Кнопка формирования реестра
        ttk.Button(placement_frame, text="Сформировать реестр ЭЗС", 
                  command=self.generate_ezs_registry).grid(row=1, column=2, columnspan=2, padx=10, pady=5)
        
        # Результаты
        results_frame = ttk.LabelFrame(main_frame, text="Результаты формирования реестра")
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Таблица результатов
        columns = ("ТП", "Строка", "Столбец", "Мощность, МВА", "Загрузка, МВА", "Своб. мощн., МВА", 
                   "Расстояние, м", "Доп. ТП", "Стоимость подкл., руб", "LCOC, руб/кВт·ч")
        
        self.registry_tree = ttk.Treeview(results_frame, columns=columns, show="headings", height=12)
        
        # Настройка заголовков
        column_widths = {
            "ТП": 120, "Строка": 60, "Столбец": 60, "Мощность, МВА": 100, 
            "Загрузка, МВА": 100, "Своб. мощн., МВА": 100, "Расстояние, м": 100,
            "Доп. ТП": 120, "Стоимость подкл., руб": 130, "LCOC, руб/кВт·ч": 100
        }
        
        for col in columns:
            self.registry_tree.heading(col, text=col)
            self.registry_tree.column(col, width=column_widths.get(col, 100))
        
        # Полоса прокрутки для таблицы
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.registry_tree.yview)
        self.registry_tree.configure(yscrollcommand=scrollbar.set)
        
        self.registry_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Информация о выбранной точке
        self.registry_info_label = ttk.Label(main_frame, text="", font=('Arial', 10), wraplength=1000)
        self.registry_info_label.pack(pady=5)

    def generate_ezs_registry(self):
        """Алгоритм формирования реестра ЭЗС"""
        try:
            # Получаем параметры из полей ввода
            heatmap_row = self.heatmap_row_var.get()
            heatmap_col = self.heatmap_col_var.get()
            min_power_kw = self.min_power_var.get()
            
            # Проверяем корректность координат
            if not (1 <= heatmap_row <= 15 and 1 <= heatmap_col <= 15):
                messagebox.showerror("Ошибка", "Координаты должны быть в диапазоне: строка 1-15, столбец 1-15")
                return
            
            # Получаем интенсивность зарядных сессий в выбранной точке
            session_intensity = self.heatmap_data[heatmap_row-1][heatmap_col-1]
            
            # Рассчитываем требуемую мощность на основе интенсивности сессий
            required_power_kw = self.calculate_required_power(session_intensity, min_power_kw)
            required_power_mva = required_power_kw / 1000  # Конвертируем в МВА
            
            # Находим пять наиболее подходящих вариантов подключения
            best_options = self.find_best_connection_options(required_power_mva)
            
            # Очищаем таблицу
            for item in self.registry_tree.get_children():
                self.registry_tree.delete(item)
            
            # Заполняем таблицу результатами
            total_connection_cost = 0
            total_lcoc = 0
            valid_options = 0
            
            for i, option in enumerate(best_options[:5]):  # Берем 5 лучших вариантов
                main_tp_index = option['main_tp_index']
                additional_tps = option['additional_tps']
                total_cost = option['total_cost']
                lcoc = option['lcoc']
                main_tp_free_power = option['main_tp_free_power']
                
                tp_data = self.tp_placement_data[main_tp_index]
                tp_vars = self.placement_vars[main_tp_index]
                
                # Извлекаем данные о основной ТП
                tp_name = tp_data[2]
                tp_row = int(tp_data[0])
                tp_col = int(tp_data[1])
                
                # Мощность и загрузка основной ТП
                power_str = tp_vars[7].get()
                load_str = tp_vars[8].get()
                
                try:
                    power = float(power_str) if power_str and power_str != "" else 0
                    load = float(load_str) if load_str and load_str != "" else 0
                    free_power = power - load
                except ValueError:
                    power = load = free_power = 0
                
                # Расстояние из столбца «Расстояние, м»
                distance = float(tp_vars[9].get())
                
                # Формируем строку с дополнительными ТП
                additional_tps_str = ""
                additional_costs = []
                if additional_tps:
                    additional_names = []
                    for add_tp_index in additional_tps:
                        add_tp_data = self.tp_placement_data[add_tp_index]
                        add_tp_vars = self.placement_vars[add_tp_index]
                        add_distance = float(add_tp_vars[9].get())
                        add_cost = self.calculate_connection_cost(add_distance, required_power_mva * 1000) * 0.7
                        additional_costs.append(add_cost)
                        additional_names.append(f"{add_tp_data[2]}")
                    additional_tps_str = ", ".join(additional_names)
                
                # Добавляем запись в таблицу
                self.registry_tree.insert("", "end", values=(
                    tp_name,
                    tp_row,
                    tp_col,
                    f"{power:.3f}" if power > 0 else "",
                    f"{load:.3f}" if load > 0 else "",
                    f"{free_power:.3f}" if free_power > 0 else "",
                    f"{distance:.0f}",
                    additional_tps_str,
                    f"{total_cost:,.0f}",
                    f"{lcoc:.2f}"
                ))
                
                total_connection_cost += total_cost
                total_lcoc += lcoc
                valid_options += 1
            
            # Обновляем информацию
            if valid_options > 0:
                avg_connection_cost = total_connection_cost / valid_options
                avg_lcoc = total_lcoc / valid_options
                
                info_text = (f"Выбранная точка: строка {heatmap_row}, столбец {heatmap_col} | "
                            f"Интенсивность сессий: {session_intensity} | "
                            f"Требуемая мощность: {required_power_kw:.1f} кВт ({required_power_mva:.3f} МВА) | "
                            f"Найдено вариантов: {len(best_options)} | "
                            f"Показано лучших: {valid_options} | "
                            f"Средняя стоимость подключения: {avg_connection_cost:,.0f} руб | "
                            f"Средний LCOC: {avg_lcoc:.2f} руб/кВт·ч")
            else:
                info_text = "Не найдено подходящих вариантов подключения для заданных параметров"
            
            self.registry_info_label.config(text=info_text)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка формирования реестра: {str(e)}")
            import traceback
            print(traceback.format_exc())

    def calculate_required_power(self, session_intensity, min_power_kw):
        """Расчет требуемой мощности на основе интенсивности зарядных сессий"""
        intensity_factors = {
            1: 0.3,  # Низкая интенсивность - 30% от минимальной мощности
            2: 0.6,  # Средняя интенсивность - 60% от минимальной мощности  
            3: 1.0   # Высокая интенсивность - 100% от минимальной мощности
        }
        
        factor = intensity_factors.get(session_intensity, 0.5)
        required_power = min_power_kw * factor
        
        return max(required_power, min_power_kw * 0.3)  # Минимум 30% от заданной мощности

    def find_best_connection_options(self, required_power_mva):
        """Поиск лучших вариантов подключения с учетом дополнительных ТП по минимальной стоимости"""
        
        connection_options = []
        
        # Проходим по всем ТП как по основным точкам подключения
        for main_tp_index in range(len(self.tp_placement_data)):
            tp_vars = self.placement_vars[main_tp_index]
            
            # Получаем свободную мощность основной ТП
            power_str = tp_vars[7].get()
            load_str = tp_vars[8].get()
            
            try:
                power = float(power_str) if power_str and power_str != "" else 0
                load = float(load_str) if load_str and load_str != "" else 0
                main_free_power = power - load
            except ValueError:
                continue
            
            # Расстояние и стоимость подключения к основной ТП
            main_distance = float(tp_vars[9].get())
            main_connection_cost = self.calculate_connection_cost(main_distance, required_power_mva * 1000)
            
            # Если в основной ТП достаточно мощности
            if main_free_power >= required_power_mva:
                lcoc = self.calculate_lcoc(main_connection_cost, required_power_mva * 1000, 2)
                
                connection_options.append({
                    'main_tp_index': main_tp_index,
                    'additional_tps': [],
                    'total_cost': main_connection_cost,
                    'lcoc': lcoc,
                    'total_distance': main_distance,
                    'main_tp_free_power': main_free_power
                })
            
            else:
                # Недостаточно мощности в основной ТП - ищем дополнительные ТП
                needed_power = required_power_mva - main_free_power
                additional_tps = self.find_additional_tps(main_tp_index, needed_power)
                
                if additional_tps:
                    # Рассчитываем общую стоимость подключения
                    total_cost = main_connection_cost
                    
                    # Добавляем стоимость подключения к дополнительным ТП
                    for add_tp_index in additional_tps:
                        add_tp_vars = self.placement_vars[add_tp_index]
                        add_distance = float(add_tp_vars[9].get())
                        # Стоимость подключения к дополнительной ТП
                        additional_cost = self.calculate_connection_cost(add_distance, needed_power * 1000) * 0.7
                        total_cost += additional_cost
                    
                    lcoc = self.calculate_lcoc(total_cost, required_power_mva * 1000, 2)
                    
                    connection_options.append({
                        'main_tp_index': main_tp_index,
                        'additional_tps': additional_tps,
                        'total_cost': total_cost,
                        'lcoc': lcoc,
                        'total_distance': main_distance,
                        'main_tp_free_power': main_free_power
                    })
        
        # Сортируем по общей стоимости подключения (самые дешевые первые)
        connection_options.sort(key=lambda x: x['total_cost'])
        
        return connection_options

    def find_additional_tps(self, main_tp_index, required_additional_power_mva):
        """Поиск дополнительных ТП для компенсации недостающей мощности по минимальной стоимости"""
        
        additional_tps = []
        remaining_power = required_additional_power_mva
        
        # Собираем все доступные ТП (исключая основную) с информацией о стоимости подключения
        available_tps = []
        
        for i in range(len(self.tp_placement_data)):
            if i == main_tp_index:
                continue  # Пропускаем основную ТП
                
            tp_vars = self.placement_vars[i]
            power_str = tp_vars[7].get()
            load_str = tp_vars[8].get()
            
            try:
                power = float(power_str) if power_str and power_str != "" else 0
                load = float(load_str) if load_str and load_str != "" else 0
                free_power = power - load
            except ValueError:
                continue
            
            if free_power > 0:
                # Рассчитываем стоимость подключения к этой дополнительной ТП
                distance = float(tp_vars[9].get())
                # Для дополнительной ТП используем упрощенный расчет стоимости (70% от полной стоимости)
                connection_cost = self.calculate_connection_cost(distance, required_additional_power_mva * 1000) * 0.7
                
                # Стоимость за 1 МВА свободной мощности
                cost_per_mva = connection_cost / free_power if free_power > 0 else float('inf')
                
                available_tps.append({
                    'index': i,
                    'free_power': free_power,
                    'connection_cost': connection_cost,
                    'cost_per_mva': cost_per_mva,
                    'distance': distance
                })
        
        # Сортируем ТП по стоимости за 1 МВА (самые дешевые первые)
        available_tps.sort(key=lambda x: x['cost_per_mva'])
        
        # Выбираем ТП пока не наберем достаточную мощность
        selected_tps = []
        
        for tp_info in available_tps:
            if remaining_power <= 0:
                break
                
            if tp_info['free_power'] > 0:
                used_power = min(tp_info['free_power'], remaining_power)
                selected_tps.append({
                    'index': tp_info['index'],
                    'used_power': used_power,
                    'connection_cost': tp_info['connection_cost']
                })
                remaining_power -= used_power
        
        # Если набрали достаточную мощность, возвращаем список индексов дополнительных ТП
        if remaining_power <= 0:
            return [tp['index'] for tp in selected_tps]
        else:
            return []  # Не удалось найти достаточно дополнительных ТП

    def calculate_connection_cost(self, distance, power_kw):
        """Расчет стоимости подключения на основе расстояния и мощности"""
        # Базовые стоимости из модели калькулятора
        base_costs = {
            'cable_per_meter': 1450,  # руб/м для кабеля 4×95 мм²
            'pipe_per_meter': 550,    # руб/м для трубы 125 мм
            'earth_works_per_meter': 1200,  # руб/м для земляных работ
            'additional_works': 300000  # руб за проектные и пр. работы
        }
        
        # Расчет стоимости компонентов
        cable_cost = distance * base_costs['cable_per_meter']
        pipe_cost = distance * base_costs['pipe_per_meter']
        earth_works_cost = distance * base_costs['earth_works_per_meter']
        
        # Коэффициент мощности (чем больше мощность, тем дороже оборудование)
        power_factor = 1 + (power_kw / 1000) * 0.1
        
        total_cost = (cable_cost + pipe_cost + earth_works_cost) * power_factor + base_costs['additional_works']
        
        return total_cost

    def calculate_lcoc(self, connection_cost, required_power_kw, session_intensity):
    
        # Параметры проекта
        project_lifetime = 10  # лет
        annual_discount_rate = 0.1  # 10%
        
        # Реальные параметры зарядки
        energy_per_session_kwh = 50  # кВт·ч на сессию
        
        # Количество сессий в сутки
        sessions_per_day_factors = {1: 5, 2: 15, 3: 30}
        sessions_per_day = sessions_per_day_factors.get(session_intensity, 10)
        
        # Годовой объем энергии
        annual_energy_kwh = sessions_per_day * energy_per_session_kwh * 365
        
        # Операционные расходы
        electricity_cost_per_kwh = 4.5  # руб/кВт·ч
        annual_electricity_cost = annual_energy_kwh * electricity_cost_per_kwh
        annual_maintenance_cost = connection_cost * 0.015
        annual_other_costs = 120000
        
        annual_opex = annual_electricity_cost + annual_maintenance_cost + annual_other_costs
        
        # Расчет приведенных стоимостей
        present_value_capex = connection_cost
        present_value_opex = 0
        present_value_energy = 0
        
        for year in range(1, project_lifetime + 1):
            discount_factor = 1 / ((1 + annual_discount_rate) ** year)
            present_value_opex += annual_opex * discount_factor
            present_value_energy += annual_energy_kwh * discount_factor
        
        # Final LCOC calculation
        if present_value_energy > 0:
            lcoc = (present_value_capex + present_value_opex) / present_value_energy
        else:
            lcoc = 0
    
        return lcoc

    def calculate_financial_metrics(self):
        """Расчет финансовых показателей проекта"""
        try:
            # Получаем параметры
            payback_period = self.payback_period_var.get()
            project_budget = self.project_budget_var.get()
            discount_rate = self.discount_rate_var.get() / 100
            
            # Получаем данные о доходах из тепловой карты
            total_sessions = sum(sum(row) for row in self.heatmap_data)
            selling_price = self.selling_price_var.get()
            purchase_price = self.purchase_price_var.get()
            margin = selling_price - purchase_price
            energy_per_session = 50  # кВт·ч
            
            daily_revenue = total_sessions * energy_per_session * margin
            yearly_revenue = daily_revenue * 365
            
            # Расчет операционных расходов (примерно 30% от выручки)
            operational_costs = yearly_revenue * 0.3
            yearly_net_income = yearly_revenue - operational_costs
            
            # Расчет срока окупаемости
            simple_payback = project_budget / yearly_net_income if yearly_net_income > 0 else float('inf')
            
            # Расчет NPV (чистой приведенной стоимости)
            npv = 0
            for year in range(1, payback_period + 1):
                npv += yearly_net_income / ((1 + discount_rate) ** year)
            npv -= project_budget
            
            # Расчет IRR (внутренней нормы доходности) - упрощенный
            irr = (yearly_net_income / project_budget) * 100 if project_budget > 0 else 0
            
            # Формируем отчет
            report = f"""ФИНАНСОВЫЕ ПОКАЗАТЕЛИ ПРОЕКТА:

Доходы:
• Выручка в год: {yearly_revenue:,.0f} руб
• Операционные расходы: {operational_costs:,.0f} руб
• Чистый доход в год: {yearly_net_income:,.0f} руб

Показатели эффективности:
• Простой срок окупаемости: {simple_payback:.1f} лет
• NPV (чистая приведенная стоимость): {npv:,.0f} руб
• ROI (рентабельность инвестиций): {irr:.1f}%

Анализ:
"""
            if npv > 0:
                report += "✓ Проект экономически целесообразен (NPV > 0)\n"
            else:
                report += "✗ Проект нецелесообразен (NPV < 0)\n"
                
            if simple_payback <= payback_period:
                report += f"✓ Срок окупаемости соответствует целевым показателям\n"
            else:
                report += f"✗ Срок окупаемости превышает целевые показатели\n"
                
            if irr > discount_rate * 100:
                report += f"✓ Внутренняя норма доходности превышает ставку дисконтирования"
            else:
                report += f"✗ Внутренняя норма доходности ниже ставки дисконтирования"
            
            self.financial_info_label.config(text=report)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка расчета финансовых показателей: {str(e)}")

    def update_power_info(self, *args):
        """Обновление информации о расчетной мощности"""
        fast_charging, slow_charging = self.get_ezs_parameters()
        
        total_power = 0
        for ezs_type, quantity in fast_charging.items():
            power = self.calculator.physical_model['ezs_parameters']['fast_charging'][ezs_type]['power']
            total_power += power * quantity
        
        for ezs_type, quantity in slow_charging.items():
            power = self.calculator.physical_model['ezs_parameters']['slow_charging'][ezs_type]['power']
            total_power += power * quantity
        
        simultaneity = self.simult_var.get()
        calculated_power = total_power * simultaneity
        
        self.power_info_label.config(text=f"Расчетная мощность: {total_power} кВт (с учетом коэффициента {simultaneity}: {calculated_power:.1f} кВт)")
        
        # Автоматически обновляем информацию об оборудовании
        if total_power > 0:
            cable_params = self.calculator.calculate_cable_parameters(calculated_power)
            equipment_info = f"Автоматически подобрано: {cable_params['cable_type']} {cable_params['cable_section']}, труба Ø{cable_params['pipe_diameter']} мм\n"
            equipment_info += f"Нормативный документ: ПУЭ 7 изд. гл. 1.3, СНиП 3.05.06-85"
            self.equipment_info_label.config(text=equipment_info)
        else:
            self.equipment_info_label.config(text="")

    def get_ezs_parameters(self):
        """Получение параметров ЭЗС из полей ввода"""
        fast_charging = {}
        for ezs_type, var in self.fast_vars.items():
            quantity = var.get()
            if quantity > 0:
                fast_charging[ezs_type] = quantity
        
        slow_charging = {}
        for ezs_type, var in self.slow_vars.items():
            quantity = var.get()
            if quantity > 0:
                slow_charging[ezs_type] = quantity
        
        return fast_charging, slow_charging

    def update_operational_total(self, station_model):
        """Обновление итоговой суммы операционных расходов для конкретной станции"""
        if station_model in self.operational_vars:
            row_vars = self.operational_vars[station_model]
            total = (row_vars['electricity'].get() + row_vars['amortization'].get() + 
                    row_vars['maintenance'].get() + row_vars['rent'].get())
            row_vars['total'].set(total)

    def calculate_estimate(self):
        """Выполнение расчета и вывод результатов"""
        try:
            # Получаем параметры из полей ввода
            fast_charging, slow_charging = self.get_ezs_parameters()
            route_params = self.get_route_parameters()
            operational_costs = self.get_operational_costs()
            
            # Проверяем, что указана хотя бы одна ЭЗС
            if not fast_charging and not slow_charging:
                messagebox.showerror("Ошибка", "Необходимо указать хотя бы одну зарядную станцию")
                return
            
            # Проверяем, что указана длина трассы
            if route_params['cable_length'] <= 0:
                messagebox.showerror("Ошибка", "Длина кабельной трассы должна быть больше 0")
                return
            
            # Проверяем, что длина ГНБ не превышает общую длину
            if route_params['hdd_length'] > route_params['cable_length']:
                messagebox.showerror("Ошибка", "Длина ГНБ не может превышать общую длину трассы")
                return
            
            # Рассчитываем параметры кабеля и трубы
            total_power = 0
            for ezs_type, quantity in fast_charging.items():
                power = self.calculator.physical_model['ezs_parameters']['fast_charging'][ezs_type]['power']
                total_power += power * quantity
            
            for ezs_type, quantity in slow_charging.items():
                power = self.calculator.physical_model['ezs_parameters']['slow_charging'][ezs_type]['power']
                total_power += power * quantity
            
            calculated_power = total_power * self.simult_var.get()
            cable_params = self.calculator.calculate_cable_parameters(calculated_power)
            
            # Устанавливаем параметры в калькулятор
            self.calculator.set_project_parameters(
                cable_length=route_params['cable_length'],
                hdd_length=route_params['hdd_length'],
                historical_center=route_params['historical_center'],
                num_servitudes=route_params['num_servitudes'],
                restoration_area=route_params['restoration_area']
            )
            
            self.calculator.set_ezs_parameters(fast_charging, slow_charging)
            self.calculator.set_operational_costs(operational_costs)
            
            # Обновляем дополнительные параметры в модели
            self.calculator.physical_model['route_parameters']['cable_type'] = cable_params['cable_type']
            self.calculator.physical_model['route_parameters']['cable_section'] = cable_params['cable_section']
            self.calculator.physical_model['route_parameters']['pipe_diameter'] = cable_params['pipe_diameter']
            self.calculator.physical_model['route_parameters']['laying_method'] = route_params['laying_method']
            self.calculator.physical_model['ezs_parameters']['simultaneity_factor'] = self.simult_var.get()
            
            # Выполняем расчет
            estimate = self.calculator.generate_complete_estimate()
            
            # Выводим результаты
            self.show_results(estimate, cable_params)
            
        except Exception as e:
            messagebox.showerror("Ошибка расчета", f"Произошла ошибка при расчете: {str(e)}")

    def get_route_parameters(self):
        """Получение параметров трассы из полей ввода"""
        return {
            'cable_length': self.length_var.get(),
            'hdd_length': self.hdd_length_var.get(),
            'historical_center': self.historical_var.get(),
            'num_servitudes': self.servitudes_var.get(),
            'restoration_area': self.restoration_var.get(),
            'laying_method': self.laying_method_var.get()
        }
    
    def get_operational_costs(self):
        """Получение операционных расходов из таблицы"""
        operational_costs = {}
        for station_model, row_vars in self.operational_vars.items():
            operational_costs[station_model] = {
                'electricity': row_vars['electricity'].get(),
                'amortization': row_vars['amortization'].get(),
                'maintenance': row_vars['maintenance'].get(),
                'rent': row_vars['rent'].get(),
                'total': row_vars['total'].get()
            }
        return operational_costs

    def show_results(self, estimate, cable_params):
        """Отображение результатов расчета в новом окне"""
        # Создаем новое окно для результатов
        result_window = tk.Toplevel(self.root)
        result_window.title("Результаты расчета сметы")
        result_window.geometry("1200x800")
        
        # Создаем текстовое поле с прокруткой
        text_frame = ttk.Frame(result_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_scroll = ttk.Scrollbar(text_frame)
        text_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        result_text = tk.Text(text_frame, yscrollcommand=text_scroll.set, wrap=tk.WORD, font=("Courier New", 9))
        result_text.pack(fill=tk.BOTH, expand=True)
        
        text_scroll.config(command=result_text.yview)
        
        # Перенаправляем вывод в текстовое поле
        import sys
        from io import StringIO
        
        old_stdout = sys.stdout
        sys.stdout = StringIO()
        
        # Выводим полную смету
        self.calculator.print_detailed_estimate()
        
        # Получаем вывод
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout
        
        # Вставляем вывод в текстовое поле
        result_text.insert(tk.END, output)
        result_text.config(state=tk.DISABLED)  # Делаем поле только для чтения
        
        # Кнопка закрытия
        button_frame = ttk.Frame(result_window)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="Закрыть", command=result_window.destroy).pack(side=tk.RIGHT)
        ttk.Button(button_frame, text="Сохранить в файл", 
                  command=lambda: self.save_to_file(output)).pack(side=tk.RIGHT, padx=5)
    
    def save_to_file(self, content):
        """Сохранение результатов в файл"""
        from tkinter import filedialog
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")],
            title="Сохранить смету"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Успех", "Смета успешно сохранена")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {str(e)}")
    
    def clear_fields(self):
        """Очистка всех полей ввода"""
        # Очищаем поля ЭЗС
        for var in self.fast_vars.values():
            var.set(0)
        for var in self.slow_vars.values():
            var.set(0)
        
        # Очищаем поля трассы
        self.length_var.set(250.0)
        self.hdd_length_var.set(40.0)
        self.laying_method_var.set("В земле")
        self.historical_var.set(True)
        self.servitudes_var.set(2)
        self.restoration_var.set(30.0)
        self.simult_var.set(0.8)
        self.power_info_label.config(text="Расчетная мощность: 0 кВт")
        self.equipment_info_label.config(text="")
        
        # Сбрасываем операционные расходы к значениям по умолчанию
        operational_data = self.calculator.get_operational_costs_data()
        for station_model, row_vars in self.operational_vars.items():
            if station_model in operational_data:
                costs = operational_data[station_model]
                row_vars['electricity'].set(costs['electricity'])
                row_vars['amortization'].set(costs['amortization'])
                row_vars['maintenance'].set(costs['maintenance'])
                row_vars['rent'].set(costs['rent'])


# Класс EZSCableRouteCalculator остается без изменений
class EZSCableRouteCalculator:
    """Комплексный калькулятор стоимости технологического присоединения ЭЗС с учетом физической модели трассы"""
    
    def __init__(self):
        self.init_physical_model_db()
        self.init_cost_databases()
        self.init_cable_selection_db()
        self.init_operational_costs_db()
    
    def init_physical_model_db(self):
        """Инициализация базы данных физической модели трассы"""
        
        self.physical_model = {
            'project_parameters': {
                'project_name': 'Технологическое присоединение ЭЗС',
                'location': 'Санкт-Петербург',
                'calculation_date': datetime.now().strftime("%d.%m.%Y")
            },
            
            'ezs_parameters': {
                'fast_charging': {
                    'ABB Terra 23 CJG': {'power': 22, 'quantity': 0, 'unit_cost': 1500000, 'ports': 'CCS Combo', 'simultaneous': 1},
                    'ABB Terra 53 CJG': {'power': 52, 'quantity': 0, 'unit_cost': 1950000, 'ports': 'CCS Combo', 'simultaneous': 1},
                    'ABB Terra 53 CJG (модернизированная)': {'power': 52, 'quantity': 0, 'unit_cost': 2100000, 'ports': 'CCS Combo', 'simultaneous': 1},
                    'Е-пром 150': {'power': 150, 'quantity': 1, 'unit_cost': 3000000, 'ports': 'CCS Combo 2, CHAdeMO, GB/T', 'simultaneous': 3},
                },
                'slow_charging': {
                    'АЭГ B1160': {'power': 3.7, 'quantity': 0, 'unit_cost': 90000, 'ports': 'Cable-Type 1, Type 2', 'simultaneous': 1},
                    'АЭГ B1320': {'power': 7.4, 'quantity': 0, 'unit_cost': 110000, 'ports': 'Cable-Type 1, Type 2', 'simultaneous': 1},
                    'АЭГ B3160': {'power': 11, 'quantity': 0, 'unit_cost': 135000, 'ports': 'Cable-Type 1, Type 2', 'simultaneous': 1},
                    'АЭГ B3320': {'power': 22, 'quantity': 0, 'unit_cost': 185000, 'ports': 'Cable-Type 1, Type 2', 'simultaneous': 1},
                    'АЭГ B3630': {'power': 43, 'quantity': 0, 'unit_cost': 300000, 'ports': 'Cable-Type 1, Type 2', 'simultaneous': 1},
                    'Terra 53 CJG (AC)': {'power': 43, 'quantity': 0, 'unit_cost': 1400000, 'ports': 'Type 2', 'simultaneous': 1},
                    'АЭГ B1161': {'power': 3.7, 'quantity': 0, 'unit_cost': 90000, 'ports': 'Type 2', 'simultaneous': 1},
                    'АЭГ B1321': {'power': 7.4, 'quantity': 0, 'unit_cost': 110000, 'ports': 'Type 2', 'simultaneous': 1},
                    'АЭГ B3161': {'power': 11, 'quantity': 0, 'unit_cost': 135000, 'ports': 'Type 2', 'simultaneous': 1},
                    'АЭГ B3321': {'power': 22, 'quantity': 1, 'unit_cost': 185000, 'ports': 'Type 2', 'simultaneous': 1},
                    'АЭГ B1162': {'power': 7.4, 'quantity': 0, 'unit_cost': 160000, 'ports': '2xType 2', 'simultaneous': 2},
                    'АЭГ B1322': {'power': 14.8, 'quantity': 0, 'unit_cost': 210000, 'ports': '2xType 2', 'simultaneous': 2},
                    'АЭГ B3162': {'power': 22, 'quantity': 0, 'unit_cost': 270000, 'ports': '2xType 2', 'simultaneous': 2},
                    'АЭГ B3322 (EV-Box) (модернизированная)': {'power': 44, 'quantity': 0, 'unit_cost': 375000, 'ports': '2xType 2', 'simultaneous': 2},
                    'АЭГ B3632': {'power': 44, 'quantity': 0, 'unit_cost': 425000, 'ports': '2xType 2 (с кабелем)', 'simultaneous': 2},
                    'Ensto EVC100-49': {'power': 7.4, 'quantity': 0, 'unit_cost': 120000, 'ports': 'Type 2', 'simultaneous': 1},
                },
                'simultaneity_factor': 0.8
            },
            
            'route_parameters': {
                'total_length': 250.0,
                'hdd_length': 40.0,
                'cable_type': 'ААБл',
                'cable_section': '4×95 мм²',
                'pipe_diameter': 110,
                'laying_method': 'В земле',
                'historical_center': True,
                'num_servitudes': 2,
                'restoration_area': 30.0
            },
            
            'operational_costs': {}
        }
    
    def init_operational_costs_db(self):
        """Инициализация базы данных операционных расходов"""
        self.operational_costs_db = {
            'ABB Terra 23 CJG': {
                'electricity': 6862.64,
                'amortization': 16275.7,
                'maintenance': 8500.0,
                'rent': 2000.0
            },
            'ABB Terra 53 CJG': {
                'electricity': 7027.91,
                'amortization': 52729.53,
                'maintenance': 8500.0,
                'rent': 3615.03
            },
            'ABB Terra 53 CJG (модернизированная)': {
                'electricity': 6429.79,
                'amortization': 52729.53,
                'maintenance': 8500.0,
                'rent': 8780.68
            },
            'Е-пром 150': {
                'electricity': 26616.34,
                'amortization': 76438.33,
                'maintenance': 8500.0,
                'rent': 3826.59
            },
            'АЭГ B3322 (EV-Box) (модернизированная)': {
                'electricity': 1015.23,
                'amortization': 17348.79,
                'maintenance': 8500.0,
                'rent': 1500.0
            },
            'Ensto EVC100-49': {
                'electricity': 519.42,
                'amortization': 1388.54,
                'maintenance': 8500.0,
                'rent': 1000.0
            },
            'АЭГ B1160': {
                'electricity': 500.0,
                'amortization': 1500.0,
                'maintenance': 3000.0,
                'rent': 500.0
            },
            'АЭГ B1320': {
                'electricity': 600.0,
                'amortization': 1800.0,
                'maintenance': 3500.0,
                'rent': 600.0
            },
            'АЭГ B3160': {
                'electricity': 800.0,
                'amortization': 2200.0,
                'maintenance': 4000.0,
                'rent': 700.0
            },
            'АЭГ B3320': {
                'electricity': 1200.0,
                'amortization': 2800.0,
                'maintenance': 4500.0,
                'rent': 800.0
            },
            'АЭГ B3630': {
                'electricity': 2000.0,
                'amortization': 4500.0,
                'maintenance': 5000.0,
                'rent': 1000.0
            },
            'Terra 53 CJG (AC)': {
                'electricity': 2500.0,
                'amortization': 18000.0,
                'maintenance': 6000.0,
                'rent': 2000.0
            },
            'АЭГ B1161': {
                'electricity': 500.0,
                'amortization': 1500.0,
                'maintenance': 3000.0,
                'rent': 500.0
            },
            'АЭГ B1321': {
                'electricity': 600.0,
                'amortization': 1800.0,
                'maintenance': 3500.0,
                'rent': 600.0
            },
            'АЭГ B3161': {
                'electricity': 800.0,
                'amortization': 2200.0,
                'maintenance': 4000.0,
                'rent': 700.0
            },
            'АЭГ B3321': {
                'electricity': 1200.0,
                'amortization': 2800.0,
                'maintenance': 4500.0,
                'rent': 800.0
            },
            'АЭГ B1162': {
                'electricity': 700.0,
                'amortization': 2500.0,
                'maintenance': 4000.0,
                'rent': 600.0
            },
            'АЭГ B1322': {
                'electricity': 900.0,
                'amortization': 3200.0,
                'maintenance': 4500.0,
                'rent': 700.0
            },
            'АЭГ B3162': {
                'electricity': 1100.0,
                'amortization': 4000.0,
                'maintenance': 5000.0,
                'rent': 800.0
            },
            'АЭГ B3632': {
                'electricity': 2200.0,
                'amortization': 6500.0,
                'maintenance': 5500.0,
                'rent': 1200.0
            }
        }
    
    def get_operational_costs_data(self):
        """Получение данных об операционных расходах"""
        return self.operational_costs_db
    
    def set_operational_costs(self, operational_costs):
        """Установка операционных расходов"""
        self.physical_model['operational_costs'] = operational_costs
    
    def init_cable_selection_db(self):
        """Инициализация базы данных для выбора кабеля по нормативам"""
        
        self.cable_selection_db = {
            # Выбор кабеля по мощности и способу прокладки (ПУЭ 7, глава 1.3)
            'cable_selection': {
                'В земле': {
                    'ААБл': {
                        '4×16 мм²': {'max_power': 22, 'max_current': 90},
                        '4×25 мм²': {'max_power': 35, 'max_current': 115},
                        '4×35 мм²': {'max_power': 50, 'max_current': 140},
                        '4×50 мм²': {'max_power': 70, 'max_current': 165},
                        '4×70 мм²': {'max_power': 100, 'max_current': 200},
                        '4×95 мм²': {'max_power': 135, 'max_current': 240},
                        '4×120 мм²': {'max_power': 165, 'max_current': 275},
                        '4×150 мм²': {'max_power': 200, 'max_current': 310},
                        '4×185 мм²': {'max_power': 240, 'max_current': 355},
                        '4×240 мм²': {'max_power': 300, 'max_current': 415}
                    }
                }
            },
            
            # Выбор диаметра трубы по сечению кабеля (СНиП 3.05.06-85)
            'pipe_selection': {
                '4×16 мм²': 50,
                '4×25 мм²': 63,
                '4×35 мм²': 75,
                '4×50 мм²': 90,
                '4×70 мм²': 110,
                '4×95 мм²': 125,
                '4×120 мм²': 140,
                '4×150 мм²': 160,
                '4×185 мм²': 180,
                '4×240 мм²': 200
            },
            
            # Рекомендации по типам кабелей для разных условий
            'cable_recommendations': {
                'В земле': 'ААБл',
                'В трубах': 'ААБл',
                'В лотках': 'АВБбШв'
            }
        }
    
    def calculate_cable_parameters(self, power_kw):
        """Автоматический расчет параметров кабеля и трубы по нормативам"""
        
        laying_method = self.physical_model['route_parameters']['laying_method']
        
        # Определяем рекомендуемый тип кабеля
        recommended_cable_type = self.cable_selection_db['cable_recommendations'].get(
            laying_method, 'ААБл'
        )
        
        # Получаем доступные сечения для выбранного типа кабеля и способа прокладки
        available_cables = self.cable_selection_db['cable_selection'].get(
            laying_method, self.cable_selection_db['cable_selection']['В земле']
        ).get(recommended_cable_type, {})
        
        # Выбираем минимальное сечение, удовлетворяющее требуемой мощности
        selected_section = None
        for section, params in available_cables.items():
            if params['max_power'] >= power_kw:
                selected_section = section
                break
        
        # Если не нашли подходящее сечение, берем максимальное доступное
        if not selected_section:
            selected_section = list(available_cables.keys())[-1]
        
        # Определяем диаметр трубы по сечению кабеля
        pipe_diameter = self.cable_selection_db['pipe_selection'].get(
            selected_section, 110
        )
        
        return {
            'cable_type': recommended_cable_type,
            'cable_section': selected_section,
            'pipe_diameter': pipe_diameter,
            'calculated_power': power_kw
        }
    
    def init_cost_databases(self):
        """Инициализация баз данных стоимостных параметров с указанием источников"""
        
        self.cost_db = {
            'cable_costs': {
                'ААБл 4×16 мм²': {'cost_per_m': 450, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
                'ААБл 4×25 мм²': {'cost_per_m': 620, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
                'ААБл 4×35 мм²': {'cost_per_m': 780, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
                'ААБл 4×50 мм²': {'cost_per_m': 950, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
                'ААБл 4×70 мм²': {'cost_per_m': 1150, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
                'ААБл 4×95 мм²': {'cost_per_m': 1450, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
                'ААБл 4×120 мм²': {'cost_per_m': 1750, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
                'ААБл 4×150 мм²': {'cost_per_m': 2100, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
                'ААБл 4×185 мм²': {'cost_per_m': 2500, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
                'ААБл 4×240 мм²': {'cost_per_m': 3100, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.1'},
            },
            
            'pipe_costs': {
                'ПНД 50 мм': {'cost_per_m': 180, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
                'ПНД 63 мм': {'cost_per_m': 220, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
                'ПНД 75 мм': {'cost_per_m': 280, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
                'ПНД 90 мм': {'cost_per_m': 350, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
                'ПНД 110 мм': {'cost_per_m': 450, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
                'ПНД 125 мм': {'cost_per_m': 550, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
                'ПНД 140 мм': {'cost_per_m': 680, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
                'ПНД 160 мм': {'cost_per_m': 820, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
                'ПНД 180 мм': {'cost_per_m': 980, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
                'ПНД 200 мм': {'cost_per_m': 1150, 'source': 'Приказ Минэнерго №131, Прил.2, Табл.2.3'},
            },
            
            'earth_works_costs': {
                'ГНБ': {
                    'cost_per_m': 2500,
                    'historical_center_increase': 0.4,
                    'source': 'Приказ Минэнерго №131, Прил.1, Табл.3.5'
                },
                'Траншея': {
                    'cost_per_m': 1200,
                    'historical_center_increase': 0.3,
                    'source': 'Приказ Минэнерго №131, Прил.1, Табл.3.2'
                },
                'Восстановление покрытия': {
                    'cost_per_m2': 3500,
                    'historical_center_increase': 0.5,
                    'source': 'Приказ Минэнерго №131, Прил.1, Разд.2'
                }
            },
            
            'additional_works_costs': {
                'Оформление сервитута': {
                    'base_cost': 150000,
                    'historical_center_increase': 0.5,
                    'source': 'Приказ Минэнерго №131, Прил.1, Разд.8'
                },
                'Проектные работы': {
                    'base_cost': 300000,
                    'historical_center_increase': 0.3,
                    'source': 'Приказ Минэнерго №131, Прил.1, Разд.9'
                },
                'Монтажные работы': {
                    'cost_per_m': 800,
                    'historical_center_increase': 0.25,
                    'source': 'Приказ Минэнерго №131, Прил.1, Разд.3'
                },
                'Пусконаладочные работы': {
                    'base_cost': 150000,
                    'historical_center_increase': 0.2,
                    'source': 'Приказ Минэнерго №131, Прил.1, Разд.6'
                },
                'Дополнительные материалы': {
                    'base_cost': 80000,
                    'historical_center_increase': 0.25,
                    'source': 'Приказ Минэнерго №131, Прил.1, Разд.4'
                },
                'Автомат вводной': {
                    'base_cost': 20000,
                    'historical_center_increase': 0.0,
                    'source': 'Приказ Минэнерго №131, Прил.1, Разд.5'
                }
            }
        }
    
    def set_project_parameters(self, cable_length, hdd_length=0, historical_center=False, 
                              num_servitudes=0, restoration_area=0):
        """Установка основных параметров проекта"""
        
        self.physical_model['route_parameters'].update({
            'total_length': cable_length,
            'hdd_length': hdd_length,
            'historical_center': historical_center,
            'num_servitudes': num_servitudes,
            'restoration_area': restoration_area
        })
    
    def set_ezs_parameters(self, fast_charging, slow_charging):
        """Установка параметров ЭЗС"""
        
        for ezs_type, quantity in fast_charging.items():
            if ezs_type in self.physical_model['ezs_parameters']['fast_charging']:
                self.physical_model['ezs_parameters']['fast_charging'][ezs_type]['quantity'] = quantity
        
        for ezs_type, quantity in slow_charging.items():
            if ezs_type in self.physical_model['ezs_parameters']['slow_charging']:
                self.physical_model['ezs_parameters']['slow_charging'][ezs_type]['quantity'] = quantity
    
    def calculate_ezs_costs(self):
        """Расчет стоимости зарядных станций"""
        
        total_cost = 0
        cost_details = []
        
        for ezs_type, data in self.physical_model['ezs_parameters']['fast_charging'].items():
            quantity = data['quantity']
            if quantity > 0:
                unit_cost = data['unit_cost']
                total_ezs_cost = unit_cost * quantity
                total_cost += total_ezs_cost
                
                cost_details.append({
                    'name': f"{ezs_type}",
                    'quantity': quantity,
                    'unit_cost': unit_cost,
                    'total_cost': total_ezs_cost,
                    'type': 'equipment'
                })
        
        for ezs_type, data in self.physical_model['ezs_parameters']['slow_charging'].items():
            quantity = data['quantity']
            if quantity > 0:
                unit_cost = data['unit_cost']
                total_ezs_cost = unit_cost * quantity
                total_cost += total_ezs_cost
                
                cost_details.append({
                    'name': f"{ezs_type}",
                    'quantity': quantity,
                    'unit_cost': unit_cost,
                    'total_cost': total_ezs_cost,
                    'type': 'equipment'
                })
        
        return total_cost, cost_details
    
    def calculate_cable_costs(self):
        """Расчет стоимости кабельной продукции"""
        
        cable_type = self.physical_model['route_parameters']['cable_type']
        cable_section = self.physical_model['route_parameters']['cable_section']
        total_length = self.physical_model['route_parameters']['total_length']
        historical_center = self.physical_model['route_parameters']['historical_center']
        
        cable_key = f"{cable_type} {cable_section}"
        base_cost_per_m = self.cost_db['cable_costs'][cable_key]['cost_per_m']
        
        if historical_center:
            cost_per_m = base_cost_per_m * 1.3  # +30% для исторического центра
        else:
            cost_per_m = base_cost_per_m
        
        total_cable_cost = cost_per_m * total_length
        
        cost_details = [{
            'name': f"Кабель {cable_key}",
            'quantity': total_length,
            'unit_cost': cost_per_m,
            'total_cost': total_cable_cost,
            'source': self.cost_db['cable_costs'][cable_key]['source'],
            'type': 'cable'
        }]
        
        return total_cable_cost, cost_details
    
    def calculate_pipe_costs(self):
        """Расчет стоимости труб"""
        
        pipe_diameter = self.physical_model['route_parameters']['pipe_diameter']
        total_length = self.physical_model['route_parameters']['total_length']
        historical_center = self.physical_model['route_parameters']['historical_center']
        
        pipe_key = f"ПНД {pipe_diameter} мм"
        base_cost_per_m = self.cost_db['pipe_costs'][pipe_key]['cost_per_m']
        
        if historical_center:
            cost_per_m = base_cost_per_m * 1.15  # +15% для исторического центра
        else:
            cost_per_m = base_cost_per_m
        
        total_pipe_cost = cost_per_m * total_length
        
        cost_details = [{
            'name': f"Труба {pipe_key}",
            'quantity': total_length,
            'unit_cost': cost_per_m,
            'total_cost': total_pipe_cost,
            'source': self.cost_db['pipe_costs'][pipe_key]['source'],
            'type': 'pipe'
        }]
        
        return total_pipe_cost, cost_details
    
    def calculate_earth_works_costs(self):
        """Расчет стоимости земляных работ"""
        
        total_cost = 0
        cost_details = []
        historical_center = self.physical_model['route_parameters']['historical_center']
        total_length = self.physical_model['route_parameters']['total_length']
        hdd_length = self.physical_model['route_parameters']['hdd_length']
        trench_length = total_length - hdd_length
        
        # Стоимость ГНБ
        if hdd_length > 0:
            base_cost_per_m = self.cost_db['earth_works_costs']['ГНБ']['cost_per_m']
            if historical_center:
                cost_per_m = base_cost_per_m * (1 + self.cost_db['earth_works_costs']['ГНБ']['historical_center_increase'])
            else:
                cost_per_m = base_cost_per_m
            
            total_hdd_cost = cost_per_m * hdd_length
            total_cost += total_hdd_cost
            
            cost_details.append({
                'name': "Горизонтально-направленное бурение (ГНБ)",
                'quantity': hdd_length,
                'unit_cost': cost_per_m,
                'total_cost': total_hdd_cost,
                'source': self.cost_db['earth_works_costs']['ГНБ']['source'],
                'type': 'earth_works'
            })
        
        # Стоимость траншеи
        if trench_length > 0:
            base_cost_per_m = self.cost_db['earth_works_costs']['Траншея']['cost_per_m']
            if historical_center:
                cost_per_m = base_cost_per_m * (1 + self.cost_db['earth_works_costs']['Траншея']['historical_center_increase'])
            else:
                cost_per_m = base_cost_per_m
            
            total_trench_cost = cost_per_m * trench_length
            total_cost += total_trench_cost
            
            cost_details.append({
                'name': "Разработка траншеи",
                'quantity': trench_length,
                'unit_cost': cost_per_m,
                'total_cost': total_trench_cost,
                'source': self.cost_db['earth_works_costs']['Траншея']['source'],
                'type': 'earth_works'
            })
        
        # Стоимость восстановления покрытия
        restoration_area = self.physical_model['route_parameters']['restoration_area']
        if restoration_area > 0:
            base_cost_per_m2 = self.cost_db['earth_works_costs']['Восстановление покрытия']['cost_per_m2']
            if historical_center:
                cost_per_m2 = base_cost_per_m2 * (1 + self.cost_db['earth_works_costs']['Восстановление покрытия']['historical_center_increase'])
            else:
                cost_per_m2 = base_cost_per_m2
            
            total_restoration_cost = cost_per_m2 * restoration_area
            total_cost += total_restoration_cost
            
            cost_details.append({
                'name': "Восстановление покрытия",
                'quantity': restoration_area,
                'unit_cost': cost_per_m2,
                'total_cost': total_restoration_cost,
                'source': self.cost_db['earth_works_costs']['Восстановление покрытия']['source'],
                'type': 'earth_works'
            })
        
        return total_cost, cost_details
    
    def calculate_additional_costs(self):
        """Расчет дополнительных затрат"""
        
        total_cost = 0
        cost_details = []
        historical_center = self.physical_model['route_parameters']['historical_center']
        total_length = self.physical_model['route_parameters']['total_length']
        
        # Все дополнительные работы
        additional_works = [
            'Оформление сервитута', 'Проектные работы', 'Монтажные работы',
            'Пусконаладочные работы', 'Дополнительные материалы', 'Автомат вводной'
        ]
        
        for work in additional_works:
            config = self.cost_db['additional_works_costs'][work]
            
            if 'cost_per_m' in config:
                # Работы с оплатой за метр
                base_cost = config['cost_per_m'] * total_length
                quantity = total_length
                unit_type = "м"
            else:
                # Работы с фиксированной стоимостью
                base_cost = config['base_cost']
                quantity = 1
                unit_type = "шт"
            
            if historical_center:
                final_cost = base_cost * (1 + config['historical_center_increase'])
            else:
                final_cost = base_cost
            
            total_cost += final_cost
            
            cost_details.append({
                'name': work,
                'quantity': quantity,
                'unit_cost': final_cost / quantity if quantity > 0 else final_cost,
                'total_cost': final_cost,
                'source': config['source'],
                'type': 'additional',
                'unit_type': unit_type
            })
        
        return total_cost, cost_details
    
    def calculate_operational_costs(self):
        """Расчет операционных расходов"""
        operational_costs = self.physical_model['operational_costs']
        ezs_quantities = {}
        
        # Собираем количества станций
        for ezs_type, data in self.physical_model['ezs_parameters']['fast_charging'].items():
            if data['quantity'] > 0:
                ezs_quantities[ezs_type] = data['quantity']
        
        for ezs_type, data in self.physical_model['ezs_parameters']['slow_charging'].items():
            if data['quantity'] > 0:
                ezs_quantities[ezs_type] = data['quantity']
        
        # Рассчитываем операционные расходы
        total_monthly_cost = 0
        cost_details = []
        
        for station_model, quantity in ezs_quantities.items():
            if station_model in operational_costs:
                costs = operational_costs[station_model]
                monthly_cost = costs['total'] * quantity
                total_monthly_cost += monthly_cost
                
                cost_details.append({
                    'name': station_model,
                    'quantity': quantity,
                    'electricity': costs['electricity'],
                    'amortization': costs['amortization'],
                    'maintenance': costs['maintenance'],
                    'rent': costs['rent'],
                    'total_per_unit': costs['total'],
                    'total_monthly': monthly_cost
                })
        
        return total_monthly_cost, cost_details
    
    def generate_complete_estimate(self):
        """Генерация полной сметы проекта"""
        
        ezs_total, ezs_details = self.calculate_ezs_costs()
        cable_total, cable_details = self.calculate_cable_costs()
        pipe_total, pipe_details = self.calculate_pipe_costs()
        earth_works_total, earth_works_details = self.calculate_earth_works_costs()
        additional_total, additional_details = self.calculate_additional_costs()
        operational_monthly, operational_details = self.calculate_operational_costs()
        
        total_project_cost = (ezs_total + cable_total + pipe_total + 
                            earth_works_total + additional_total)
        
        estimate = {
            'total_cost': total_project_cost,
            'operational_monthly': operational_monthly,
            'sections': {
                'Зарядные станции': {
                    'total': ezs_total,
                    'details': ezs_details
                },
                'Кабельная продукция': {
                    'total': cable_total,
                    'details': cable_details
                },
                'Трубы': {
                    'total': pipe_total,
                    'details': pipe_details
                },
                'Земляные работы': {
                    'total': earth_works_total,
                    'details': earth_works_details
                },
                'Дополнительные работы и материалы': {
                    'total': additional_total,
                    'details': additional_details
                }
            },
            'operational_details': operational_details,
            'project_info': self.physical_model['project_parameters'],
            'route_info': self.physical_model['route_parameters'],
            'ezs_info': self.physical_model['ezs_parameters']
        }
        
        return estimate
    
    def print_detailed_estimate(self):
        """Вывод детализированной сметы в консоль"""
        
        estimate = self.generate_complete_estimate()
        
        # Увеличиваем ширину таблицы для полного отображения ссылок
        table_width = 120
        
        print("=" * table_width)
        print("ДЕТАЛИЗИРОВАННАЯ СМЕТА ТЕХНОЛОГИЧЕСКОГО ПРИСОЕДИНЕНИЯ ЭЗС")
        print("=" * table_width)
        print(f"Проект: {estimate['project_info']['project_name']}")
        print(f"Местоположение: {estimate['project_info']['location']}")
        print(f"Дата расчета: {estimate['project_info']['calculation_date']}")
        print("-" * table_width)
        
        # Информация о трассе
        route_info = estimate['route_info']
        print("ПАРАМЕТРЫ ТРАССЫ:")
        print(f"  Общая длина кабельной трассы: {route_info['total_length']:>10.1f} м")
        print(f"  Длина ГНБ: {route_info['hdd_length']:>28.1f} м")
        print(f"  Длина траншеи: {route_info['total_length'] - route_info['hdd_length']:>24.1f} м")
        print(f"  Способ прокладки: {route_info['laying_method']:>23}")
        print(f"  Исторический центр: {'Да' if route_info['historical_center'] else 'Нет':>22}")
        print(f"  Количество сервитутов: {route_info['num_servitudes']:>20}")
        print(f"  Площадь восстановления: {route_info['restoration_area']:>18.1f} м²")
        print("-" * table_width)
        
        # Информация о кабеле
        print("ПАРАМЕТРЫ КАБЕЛЬНОЙ ЛИНИИ:")
        print(f"  Тип кабеля: {route_info['cable_type']:>30}")
        print(f"  Сечение кабеля: {route_info['cable_section']:>26}")
        print(f"  Диаметр трубы: {route_info['pipe_diameter']:>27} мм")
        print("-" * table_width)
        
        # Информация о ЭЗС
        ezs_info = estimate['ezs_info']
        print("ЗАРЯДНЫЕ СТАНЦИИ:")
        
        total_power = 0
        total_stations = 0
        
        # Быстрые зарядные станции
        fast_count = 0
        for ezs_type, data in ezs_info['fast_charging'].items():
            quantity = data['quantity']
            if quantity > 0:
                power = data['power']
                total_power += power * quantity
                total_stations += quantity
                fast_count += quantity
                print(f"  {ezs_type}: {quantity:>2} шт. ({power} кВт)")
        
        # Медленные зарядные станции
        slow_count = 0
        for ezs_type, data in ezs_info['slow_charging'].items():
            quantity = data['quantity']
            if quantity > 0:
                power = data['power']
                total_power += power * quantity
                total_stations += quantity
                slow_count += quantity
                print(f"  {ezs_type}: {quantity:>2} шт. ({power} кВт)")
        
        print(f"  Всего станций: {total_stations:>22} шт.")
        print(f"  - Быстрых (DC): {fast_count:>21} шт.")
        print(f"  - Медленных (AC): {slow_count:>19} шт.")
        print(f"  Суммарная мощность: {total_power:>18.1f} кВт")
        print(f"  Коэффициент одновременности: {ezs_info['simultaneity_factor']:>8.2f}")
        print(f"  Расчетная мощность: {total_power * ezs_info['simultaneity_factor']:>17.1f} кВт")
        
        # Операционные расходы
        if estimate['operational_details']:
            print("-" * table_width)
            print("ЭКСПЛУАТАЦИОННЫЕ РАСХОДЫ (в месяц):")
            monthly_total = estimate['operational_monthly']
            monthly_total_str = f"{monthly_total:>15,.0f}".replace(',', ' ')
            print(f"  Общие эксплуатационные расходы: {monthly_total_str} руб./мес.")
            print(f"  Общие эксплуатационные расходы за год: {monthly_total * 12:>8,.0f} руб./год")
        
        print("=" * table_width)
        print()
        
        # ТАБЛИЦА 1: Зарядные станции
        print("ТАБЛИЦА 1. СТОИМОСТЬ ЗАРЯДНЫХ СТАНЦИЙ")
        print("-" * table_width)
        print(f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}")
        print(f"{'':<3} {'':<40} {'шт.':>8} {'руб.':>15} {'':>15} {'':<25}")
        print("-" * table_width)
        
        section_total = 0
        line_number = 1
        for item in estimate['sections']['Зарядные станции']['details']:
            cost_str = f"{item['total_cost']:>15,.0f}".replace(',', ' ')
            unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(',', ' ')
            print(f"{line_number:<3} {item['name']:<40} {item['quantity']:>8} {unit_cost_str} {cost_str} {'Рыночные данные':<25}")
            section_total += item['total_cost']
            line_number += 1
        
        section_total_str = f"{section_total:>15,.0f}".replace(',', ' ')
        print("-" * table_width)
        print(f"{'ИТОГО по разделу 1:':<81} {section_total_str} {'':<25}")
        print()
        
        # ТАБЛИЦА 2: Кабельная продукция
        print("ТАБЛИЦА 2. СТОИМОСТЬ КАБЕЛЬНОЙ ПРОДУКЦИИ")
        print("-" * table_width)
        print(f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}")
        print(f"{'':<3} {'':<40} {'м':>8} {'руб./м':>15} {'':>15} {'':<25}")
        print("-" * table_width)
        
        section_total = 0
        line_number = 1
        for item in estimate['sections']['Кабельная продукция']['details']:
            cost_str = f"{item['total_cost']:>15,.0f}".replace(',', ' ')
            unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(',', ' ')
            print(f"{line_number:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}")
            section_total += item['total_cost']
            line_number += 1
        
        section_total_str = f"{section_total:>15,.0f}".replace(',', ' ')
        print("-" * table_width)
        print(f"{'ИТОГО по разделу 2:':<81} {section_total_str} {'':<25}")
        print()
        
        # ТАБЛИЦА 3: Трубы
        print("ТАБЛИЦА 3. СТОИМОСТЬ ТРУБ")
        print("-" * table_width)
        print(f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}")
        print(f"{'':<3} {'':<40} {'м':>8} {'руб./м':>15} {'':>15} {'':<25}")
        print("-" * table_width)
        
        section_total = 0
        line_number = 1
        for item in estimate['sections']['Трубы']['details']:
            cost_str = f"{item['total_cost']:>15,.0f}".replace(',', ' ')
            unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(',', ' ')
            print(f"{line_number:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}")
            section_total += item['total_cost']
            line_number += 1
        
        section_total_str = f"{section_total:>15,.0f}".replace(',', ' ')
        print("-" * table_width)
        print(f"{'ИТОГО по разделу 3:':<81} {section_total_str} {'':<25}")
        print()
        
        # ТАБЛИЦА 4: Земляные работы
        print("ТАБЛИЦА 4. СТОИМОСТЬ ЗЕМЛЯНЫХ РАБОТ")
        print("-" * table_width)
        print(f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}")
        print(f"{'':<3} {'':<40} {'':>8} {'':>15} {'':>15} {'':<25}")
        print("-" * table_width)
        
        section_total = 0
        line_number = 1
        for item in estimate['sections']['Земляные работы']['details']:
            cost_str = f"{item['total_cost']:>15,.0f}".replace(',', ' ')
            if item['quantity'] > 1:
                unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(',', ' ')
                if 'ГНБ' in item['name'] or 'транше' in item['name']:
                    print(f"{line_number:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}")
                else:
                    print(f"{line_number:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}")
            else:
                print(f"{line_number:<3} {item['name']:<40} {'':>8} {'':>15} {cost_str} {item['source']:<25}")
            section_total += item['total_cost']
            line_number += 1
        
        section_total_str = f"{section_total:>15,.0f}".replace(',', ' ')
        print("-" * table_width)
        print(f"{'ИТОГО по разделу 4:':<81} {section_total_str} {'':<25}")
        print()
        
        # ТАБЛИЦА 5: Дополнительные работы и материалы
        print("ТАБЛИЦА 5. ДОПОЛНИТЕЛЬНЫЕ РАБОТЫ И МАТЕРИАЛЫ")
        print("-" * table_width)
        print(f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}")
        print(f"{'':<3} {'':<40} {'':>8} {'':>15} {'':>15} {'':<25}")
        print("-" * table_width)
        
        section_total = 0
        line_number = 1
        for item in estimate['sections']['Дополнительные работы и материалы']['details']:
            cost_str = f"{item['total_cost']:>15,.0f}".replace(',', ' ')
            if item['quantity'] > 1 and item.get('unit_type') == 'м':
                unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(',', ' ')
                print(f"{line_number:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}")
            else:
                print(f"{line_number:<3} {item['name']:<40} {'':>8} {'':>15} {cost_str} {item['source']:<25}")
            section_total += item['total_cost']
            line_number += 1
        
        section_total_str = f"{section_total:>15,.0f}".replace(',', ' ')
        print("-" * table_width)
        print(f"{'ИТОГО по разделу 5:':<81} {section_total_str} {'':<25}")
        print()
        
        # ТАБЛИЦА 6: Операционные расходы (если есть)
        if estimate['operational_details']:
            print("ТАБЛИЦА 6. ЭКСПЛУАТАЦИОННЫЕ РАСХОДЫ (в месяц)")
            print("-" * table_width)
            print(f"{'№':<3} {'Модель станции':<30} {'Кол-во':>8} {'Электро-':>12} {'Аморти-':>12} {'Тех.обсл.,':>12} {'Аренда,':>12} {'Итого на':>12} {'Всего,':>12}")
            print(f"{'':<3} {'':<30} {'':>8} {'энергия,':>12} {'зация,':>12} {'':>12} {'':>12} {'1 станцию,':>12} {'':>12}")
            print(f"{'':<3} {'':<30} {'':>8} {'руб.':>12} {'руб.':>12} {'руб.':>12} {'руб.':>12} {'руб.':>12} {'руб.':>12}")
            print("-" * table_width)
            
            line_number = 1
            for item in estimate['operational_details']:
                electricity_str = f"{item['electricity']:>12.0f}"
                amortization_str = f"{item['amortization']:>12.0f}"
                maintenance_str = f"{item['maintenance']:>12.0f}"
                rent_str = f"{item['rent']:>12.0f}"
                total_per_unit_str = f"{item['total_per_unit']:>12.0f}"
                total_monthly_str = f"{item['total_monthly']:>12.0f}"
                
                print(f"{line_number:<3} {item['name']:<30} {item['quantity']:>8} {electricity_str} {amortization_str} {maintenance_str} {rent_str} {total_per_unit_str} {total_monthly_str}")
                line_number += 1
            
            monthly_total_str = f"{estimate['operational_monthly']:>12.0f}"
            print("-" * table_width)
            print(f"{'ИТОГО эксплуатационные расходы в месяц:':<93} {monthly_total_str}")
            yearly_total = estimate['operational_monthly'] * 12
            yearly_total_str = f"{yearly_total:>12.0f}"
            print(f"{'ИТОГО эксплуатационные расходы в год:':<93} {yearly_total_str}")
            print()
        
        # СВОДНАЯ ТАБЛИЦА
        print("СВОДНАЯ ТАБЛИЦА СТОИМОСТИ ПРОЕКТА")
        print("=" * table_width)
        print(f"{'№':<3} {'Наименование раздела':<50} {'Сумма, руб.':>20}")
        print("=" * table_width)
        
        total_cost = 0
        section_numbers = {
            'Зарядные станции': '1',
            'Кабельная продукция': '2', 
            'Трубы': '3',
            'Земляные работы': '4',
            'Дополнительные работы и материалы': '5'
        }
        
        line_number = 1
        for section_name, section_data in estimate['sections'].items():
            section_number = section_numbers.get(section_name, '')
            cost_str = f"{section_data['total']:>20,.0f}".replace(',', ' ')
            print(f"{line_number:<3} {section_name:<50} {cost_str}")
            total_cost += section_data['total']
            line_number += 1
        
        print("-" * table_width)
        total_cost_str = f"{total_cost:>20,.0f}".replace(',', ' ')
        print(f"{'':<3} {'ВСЕГО К ОПЛАТЕ:':<50} {total_cost_str}")
        
        # Добавляем информацию об операционных расходах
        if estimate['operational_monthly'] > 0:
            print("-" * table_width)
            monthly_str = f"{estimate['operational_monthly']:>20,.0f}".replace(',', ' ')
            yearly_str = f"{estimate['operational_monthly'] * 12:>20,.0f}".replace(',', ' ')
            print(f"{'':<3} {'Эксплуатационные расходы (в месяц):':<50} {monthly_str}")
            print(f"{'':<3} {'Эксплуатационные расходы (в год):':<50} {yearly_str}")
        
        print("=" * table_width)
        
        # Примечания
        print("\nПРИМЕЧАНИЯ:")
        print("1. Стоимость указана в рублях без учета НДС")
        print("2. Расчет выполнен на основе нормативной базы:")
        print("   - Приказ Минэнерго России №131 от 11.02.2021")
        print("   - ПУЭ 7 изд. (Правила устройства электроустановок)")
        print("   - СНиП 3.05.06-85 (Электротехнические устройства)")
        print("3. Для исторического центра применены повышающие коэффициенты согласно КГИОП")
        print("4. Стоимость зарядных станций приведена по рыночным данным производителей")
        print("5. Смета может быть скорректирована по результатам проектно-изыскательских работ")
        if estimate['operational_monthly'] > 0:
            print("6. Эксплуатационные расходы рассчитаны на основе введенных данных")


def main():
    """Основная функция запуска приложения"""
    root = tk.Tk()
    app = EZSCableRouteCalculatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()