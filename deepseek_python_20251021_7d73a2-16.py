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
                "ТП_1": {"power": 3.2, "load": 0.288},
                "ТП_2": {"power": 3.2, "load": 0.016},
                "ТП_3": {"power": 2.5, "load": 0.3},
                "ТП_4": {"power": 2.5, "load": 0.188},
                "ТП_5": {"power": 5, "load": 0.25},
                "ТП_6": {"power": 5, "load": 0.188},
                "ТП_7": {"power": 5, "load": 0.325},
                "ТП_8": {"power": 5, "load": 0},
                "ТП_9": {"power": 2.5, "load": 0},
                "ТП_10": {"power": 2.5, "load": 0.1},
                "ТП_11": {"power": 2.5, "load": 0.405},
                "ТП_12": {"power": 2.5, "load": 0.575},
                "ТП_13": {"power": 2.5, "load": 0.725},
                "ТП_14": {"power": 1.26, "load": 0.422},
                "ТП_15": {"power": 1.26, "load": 0.032},
                "ТП_16": {"power": 3.2, "load": 0.608},
                "ТП_17": {"power": 2.5, "load": 0.425},
                "ТП_18": {"power": 1.26, "load": 0.145},
                "ТП_19": {"power": 2.5, "load": 0.413},
                "ТП_20": {"power": 5, "load": 0.825},
                "ТП_21": {"power": 2.5, "load": 0.238},
                "ТП_22": {"power": 2, "load": 0.25},
                "ТП_23": {"power": 2.5, "load": 0.35},
                "ТП_24": {"power": 2.5, "load": 0.25},
                "ТП_25": {"power": 5, "load": 0},
                "ТП_26": {"power": 0, "load": 0},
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
                [1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1],
            ]

            # Загружаем данные о размещении ТП
            self.tp_placement_data = [
                # строка, столбец, НАИМЕНОВАНИЕ, Сетевой район, Регион, Адрес, Класс напряжения, Мощность, Загрузка, расстояние
                [
                    8,
                    5,
                    "БКРП 22650",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ГЛУХАРСКАЯ, д.11 к.1 Стр.1",
                    "10",
                    "",
                    "",
                    320,
                ],
                [
                    3,
                    12,
                    "БКРП 29360",
                    "Западный",
                    "Санкт-Петербург",
                    "просп. КОРОЛЕВА, д.57 к.2",
                    "10/0.4",
                    "0.126",
                    "",
                    275,
                ],
                [
                    11,
                    7,
                    "БКРП Газпромнефть",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ВЫСОТНАЯ, д.1а Стр.1",
                    "20",
                    "",
                    "",
                    480,
                ],
                [
                    6,
                    9,
                    "БКРТП 22250",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. НОВОСЕЛЬКОВСКАЯ, д.46",
                    "10/0.4",
                    "2.5",
                    "",
                    190,
                ],
                [
                    14,
                    3,
                    "БКРТП 22280",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ИЛЬЮШИНА, д.22 Лит.А",
                    "10/0.4",
                    "2.5",
                    "0.1",
                    450,
                ],
                [
                    2,
                    8,
                    "БКРТП 22300",
                    "Западный",
                    "Санкт-Петербург",
                    "просп. КОРОЛЕВА, д.7 Лит.А",
                    "10/0.4",
                    "2.5",
                    "0.063",
                    380,
                ],
                [
                    9,
                    11,
                    "БКРТП 22500",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. АКАДЕМИКА ХАРИТОНА, д.8 Лит.У",
                    "10/0.4",
                    "5.126",
                    "",
                    290,
                ],
                [
                    5,
                    6,
                    "БКРТП 22505",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. АКАДЕМИКА ХАРИТОНА, д.8 Лит.У",
                    "10/0.4",
                    "5",
                    "0",
                    410,
                ],
                [
                    12,
                    4,
                    "БКРТП 22510",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ПЛЕСЕЦКАЯ, д.10",
                    "10/0.4",
                    "3.2",
                    "0.288",
                    340,
                ],
                [
                    7,
                    10,
                    "БКРТП 22520",
                    "Западный",
                    "Санкт-Петербург",
                    "просп. КОМЕНДАНТСКИЙ, д.69 Стр.1",
                    "10/0.4",
                    "3.2",
                    "0.016",
                    260,
                ],
                [
                    4,
                    7,
                    "БКРТП 22530",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ГЛУХАРСКАЯ, д.27 к.1 Стр.1",
                    "10/0.4",
                    "2.5",
                    "0.3",
                    390,
                ],
                [
                    10,
                    2,
                    "БКРТП 22540",
                    "Западный",
                    "Санкт-Петербург",
                    "просп. КОРОЛЕВА, д.72 к.1",
                    "10/0.4",
                    "2.5",
                    "0.188",
                    470,
                ],
                [
                    13,
                    9,
                    "БКРТП 22550",
                    "Западный",
                    "Санкт-Петербург",
                    "просп. КОМЕНДАНТСКИЙ, д.66 к.1",
                    "10/0.4",
                    "5",
                    "0.25",
                    220,
                ],
                [
                    1,
                    5,
                    "БКРТП 22560",
                    "Западный",
                    "Санкт-Петербург",
                    "аллея АРЦЕУЛОВСКАЯ, д.19",
                    "10/0.4",
                    "5",
                    "0.188",
                    330,
                ],
                [
                    8,
                    8,
                    "БКРТП 22570",
                    "Западный",
                    "Санкт-Петербург",
                    "",
                    "10/0.4",
                    "5",
                    "0.325",
                    280,
                ],
                [
                    6,
                    3,
                    "БКРТП 22580",
                    "Западный",
                    "Санкт-Петербург",
                    "просп. АВИАКОНСТРУКТОРОВ, д.67 к.1 Стр.1",
                    "10/0.4",
                    "5",
                    "0",
                    360,
                ],
                [
                    11,
                    6,
                    "БКРТП 22660",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ЗАПОВЕДНАЯ, д.30 Лит.А",
                    "10/0.4",
                    "2.5",
                    "0",
                    440,
                ],
                [
                    3,
                    4,
                    "БКРТП 22680",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. НОВООРЛОВСКАЯ, д.94 Лит.В",
                    "10/0.4",
                    "2.5",
                    "0.1",
                    310,
                ],
                [
                    14,
                    11,
                    "БКРТП 22690",
                    "Западный",
                    "Санкт-Петербург",
                    "шоссе СУЗДАЛЬСКОЕ, д.26 к.2",
                    "10/0.4",
                    "2.5",
                    "0.405",
                    270,
                ],
                [
                    5,
                    10,
                    "БКРТП 29000",
                    "Западный",
                    "Санкт-Петербург",
                    "просп. БОГАТЫРСКИЙ, д.60 к.1 Лит.А",
                    "10/0.4",
                    "2.5",
                    "0.575",
                    350,
                ],
                [
                    9,
                    1,
                    "БКРТП 29010",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ОПТИКОВ, д.47 к.1 Лит.А",
                    "10/0.4",
                    "2.5",
                    "0.725",
                    240,
                ],
                [
                    12,
                    8,
                    "БКРТП 29020",
                    "Западный",
                    "Санкт-Петербург",
                    "пер. ЛЫЖНЫЙ, д.5 Лит.А",
                    "10/0.4",
                    "1.26",
                    "0.422",
                    400,
                ],
                [
                    7,
                    5,
                    "БКРТП 29030",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. МЕБЕЛЬНАЯ, д.47 к.1 Лит.А",
                    "10/0.4",
                    "1.26",
                    "0.032",
                    320,
                ],
                [
                    4,
                    9,
                    "БКРТП 29060",
                    "Западный",
                    "Санкт-Петербург",
                    "",
                    "10/0.4",
                    "3.2",
                    "0.608",
                    290,
                ],
                [
                    10,
                    4,
                    "БКРТП 29070",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ТУРИСТСКАЯ, д.15 к.1 Лит.А",
                    "10/0.4",
                    "2.5",
                    "0.425",
                    370,
                ],
                [
                    13,
                    2,
                    "БКРТП 29077",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. МЕБЕЛЬНАЯ, д.11 Лит.А",
                    "10/0.4",
                    "1.26",
                    "0.145",
                    420,
                ],
                [
                    1,
                    7,
                    "БКРТП 29090",
                    "Западный",
                    "Санкт-Петербург",
                    "пер. ГОРОХОВ, д.5 Лит.А",
                    "10/0.4",
                    "2.5",
                    "0.413",
                    250,
                ],
                [
                    8,
                    12,
                    "БКРТП 29110",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ОПТИКОВ, д.54 Лит.И",
                    "10/0.4",
                    "5",
                    "0.825",
                    180,
                ],
                [
                    6,
                    1,
                    "БКРТП 29150",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. 3-Я ЛИНИЯ 2-Й ПОЛОВИНЫ, д.61 Лит.Б",
                    "10/0.4",
                    "2.5",
                    "0.238",
                    460,
                ],
                [
                    11,
                    10,
                    "БКРТП 29170",
                    "Западный",
                    "Санкт-Петербург",
                    "ул. ПОКЛОННОГОРСКАЯ, д.44 Лит.А",
                    "10/0.4",
                    "2",
                    "0.25",
                    300,
                ],
            ]

            # Цены для тепловой карты
            self.selling_price = 8.0  # руб/кВт·ч - цена продажи через ЭЗС
            self.purchase_price = (
                4.5  # руб/кВт·ч - цена покупки у гарантирующего поставщика
            )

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

        # НОВАЯ ВКЛАДКА: Трансформаторные мощности
        transformer_frame = ttk.Frame(notebook)
        notebook.add(transformer_frame, text="Трансформаторные мощности")

        # НОВАЯ ВКЛАДКА: Тепловая карта
        heatmap_frame = ttk.Frame(notebook)
        notebook.add(heatmap_frame, text="Тепловая карта")

        # НОВАЯ ВКЛАДКА: Карта размещения ТП
        placement_frame = ttk.Frame(notebook)
        notebook.add(placement_frame, text="Карта размещения ТП")

        # НОВАЯ ВКЛАДКА: Финансовые расчеты
        financial_frame = ttk.Frame(notebook)
        notebook.add(financial_frame, text="Финансовые расчеты")

        # Заполняем вкладки
        self.create_targets_tab(targets_frame)
        self.create_ezs_tab(ezs_frame)
        self.create_route_tab(route_frame)
        self.create_operational_tab(operational_frame)
        self.create_transformer_tab(transformer_frame)
        self.create_heatmap_tab(heatmap_frame)
        self.create_placement_tab(placement_frame)
        self.create_financial_tab(financial_frame)

        # Кнопка расчета
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)

        self.calculate_btn = ttk.Button(
            button_frame, text="Рассчитать смету", command=self.calculate_estimate
        )
        self.calculate_btn.pack(side=tk.RIGHT, padx=5)

        self.clear_btn = ttk.Button(
            button_frame, text="Очистить поля", command=self.clear_fields
        )
        self.clear_btn.pack(side=tk.RIGHT, padx=5)

    def create_targets_tab(self, parent):
        """Создание вкладки с целевыми показателями"""
        # Основной фрейм с прокруткой
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Заголовок
        title_label = ttk.Label(
            scrollable_frame,
            text="Целевые показатели проекта",
            font=("Arial", 12, "bold"),
        )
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
            ("7", "Минимальная расчетная мощность", "кВт", "150"),
        ]

        for row, (num, name, unit, default_value) in enumerate(targets_data, 1):
            # Номер
            ttk.Label(table_frame, text=num).grid(
                row=row, column=0, padx=5, pady=2, sticky=tk.W
            )

            # Название показателя
            ttk.Label(table_frame, text=name).grid(
                row=row, column=1, padx=5, pady=2, sticky=tk.W
            )

            # Единица измерения
            ttk.Label(table_frame, text=unit).grid(
                row=row, column=2, padx=5, pady=2, sticky=tk.W
            )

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
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Быстрые зарядные станции (DC)
        fast_frame = ttk.LabelFrame(
            scrollable_frame, text="Быстрые зарядные станции (DC)"
        )
        fast_frame.pack(fill=tk.X, padx=5, pady=5)

        self.fast_vars = {}
        row = 0
        for ezs_type, data in self.calculator.physical_model["ezs_parameters"][
            "fast_charging"
        ].items():
            # Создаем фрейм для каждой станции с подробной информацией
            station_frame = ttk.Frame(fast_frame)
            station_frame.grid(
                row=row, column=0, columnspan=3, sticky=tk.W, padx=5, pady=2
            )

            # Название и мощность
            info_text = f"{ezs_type} ({data['power']} кВт) - {data['ports']}"
            ttk.Label(station_frame, text=info_text).pack(side=tk.LEFT)

            # Поле для ввода количества
            var = tk.IntVar(value=0)
            self.fast_vars[ezs_type] = var
            ttk.Spinbox(station_frame, from_=0, to=10, textvariable=var, width=5).pack(
                side=tk.LEFT, padx=5
            )

            row += 1

        # Медленные зарядные станции (AC)
        slow_frame = ttk.LabelFrame(
            scrollable_frame, text="Медленные зарядные станции (AC)"
        )
        slow_frame.pack(fill=tk.X, padx=5, pady=5)

        self.slow_vars = {}
        row = 0
        for ezs_type, data in self.calculator.physical_model["ezs_parameters"][
            "slow_charging"
        ].items():
            # Создаем фрейм для каждой станции с подробной информацией
            station_frame = ttk.Frame(slow_frame)
            station_frame.grid(
                row=row, column=0, columnspan=3, sticky=tk.W, padx=5, pady=2
            )

            # Название и мощность
            info_text = f"{ezs_type} ({data['power']} кВт) - {data['ports']}"
            ttk.Label(station_frame, text=info_text).pack(side=tk.LEFT)

            # Поле для ввода количества
            var = tk.IntVar(value=0)
            self.slow_vars[ezs_type] = var
            ttk.Spinbox(station_frame, from_=0, to=10, textvariable=var, width=5).pack(
                side=tk.LEFT, padx=5
            )

            row += 1

        # Коэффициент одновременности
        simult_frame = ttk.Frame(scrollable_frame)
        simult_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(simult_frame, text="Коэффициент одновременности:").pack(side=tk.LEFT)
        self.simult_var = tk.DoubleVar(value=0.8)
        ttk.Spinbox(
            simult_frame,
            from_=0.1,
            to=1.0,
            increment=0.1,
            textvariable=self.simult_var,
            width=5,
        ).pack(side=tk.LEFT, padx=5)

        # Информация о расчетной мощности
        self.power_info_label = ttk.Label(
            scrollable_frame, text="Расчетная мощность: 0 кВт", foreground="blue"
        )
        self.power_info_label.pack(pady=5)

        # Привязываем обновление мощности к изменению количества станций
        for var in list(self.fast_vars.values()) + list(self.slow_vars.values()):
            var.trace("w", self.update_power_info)

    def create_route_tab(self, parent):
        """Создание вкладки с параметрами трассы"""
        # Основные параметры трассы
        main_frame = ttk.LabelFrame(parent, text="Основные параметры трассы")
        main_frame.pack(fill=tk.X, padx=5, pady=5)

        # Длина кабельной трассы
        ttk.Label(main_frame, text="Общая длина кабельной трассы (м):").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=2
        )
        self.length_var = tk.DoubleVar(value=250.0)
        ttk.Entry(main_frame, textvariable=self.length_var, width=10).grid(
            row=0, column=1, padx=5, pady=2
        )

        # Длина ГНБ (входит в общую длину)
        ttk.Label(main_frame, text="Длина ГНБ (входит в общую):").grid(
            row=1, column=0, sticky=tk.W, padx=5, pady=2
        )
        self.hdd_length_var = tk.DoubleVar(value=40.0)
        ttk.Entry(main_frame, textvariable=self.hdd_length_var, width=10).grid(
            row=1, column=1, padx=5, pady=2
        )

        # Способ прокладки
        ttk.Label(main_frame, text="Способ прокладки:").grid(
            row=2, column=0, sticky=tk.W, padx=5, pady=2
        )
        self.laying_method_var = tk.StringVar(value="В земле")
        laying_combo = ttk.Combobox(
            main_frame,
            textvariable=self.laying_method_var,
            values=["В земле", "В трубах", "В лотках"],
            state="readonly",
            width=10,
        )
        laying_combo.grid(row=2, column=1, padx=5, pady=2)

        # Исторический центр
        self.historical_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            main_frame, text="Исторический центр", variable=self.historical_var
        ).grid(row=3, column=0, columnspan=2, sticky=tk.W, padx=5, pady=2)

        # Дополнительные параметры
        additional_frame = ttk.LabelFrame(parent, text="Дополнительные параметры")
        additional_frame.pack(fill=tk.X, padx=5, pady=5)

        # Количество сервитутов
        ttk.Label(additional_frame, text="Количество сервитутов:").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=2
        )
        self.servitudes_var = tk.IntVar(value=2)
        ttk.Spinbox(
            additional_frame, from_=0, to=10, textvariable=self.servitudes_var, width=5
        ).grid(row=0, column=1, padx=5, pady=2)

        # Площадь восстановления покрытия
        ttk.Label(additional_frame, text="Площадь восстановления (м²):").grid(
            row=1, column=0, sticky=tk.W, padx=5, pady=2
        )
        self.restoration_var = tk.DoubleVar(value=30.0)
        ttk.Entry(additional_frame, textvariable=self.restoration_var, width=10).grid(
            row=1, column=1, padx=5, pady=2
        )

        # Информация о подобранном оборудовании
        self.equipment_info_label = ttk.Label(
            parent, text="", foreground="green", wraplength=700
        )
        self.equipment_info_label.pack(pady=5)

    def create_operational_tab(self, parent):
        """Создание вкладки операционных расходов"""
        # Основной фрейм с прокруткой
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Заголовок
        title_label = ttk.Label(
            scrollable_frame,
            text="Эксплуатационные затраты на обслуживание объектов зарядной инфраструктуры\n(среднее значение за 1 месяц)",
            font=("Arial", 10, "bold"),
        )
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
            "Всего (руб.)",
        ]

        # Создаем заголовки
        for col, header in enumerate(headers):
            label = ttk.Label(
                table_frame,
                text=header,
                borderwidth=1,
                relief="solid",
                padding=5,
                background="#f0f0f0",
                font=("Arial", 9, "bold"),
                justify=tk.CENTER,
            )
            label.grid(row=0, column=col, sticky="nsew", padx=1, pady=1)

        # Словарь для хранения переменных
        self.operational_vars = {}

        # Данные из файла
        operational_data = self.calculator.get_operational_costs_data()

        # Заполняем таблицу данными
        for row, (station_model, costs) in enumerate(operational_data.items(), 1):
            # Название станции
            name_label = ttk.Label(
                table_frame,
                text=station_model,
                borderwidth=1,
                relief="solid",
                padding=5,
                wraplength=200,
            )
            name_label.grid(row=row, column=0, sticky="nsew", padx=1, pady=1)

            # Переменные для стоимости
            row_vars = {}

            # Электроэнергия
            electricity_var = tk.DoubleVar(value=costs["electricity"])
            electricity_entry = ttk.Entry(
                table_frame, textvariable=electricity_var, width=12
            )
            electricity_entry.grid(row=row, column=1, sticky="nsew", padx=1, pady=1)
            row_vars["electricity"] = electricity_var

            # Амортизация
            amortization_var = tk.DoubleVar(value=costs["amortization"])
            amortization_entry = ttk.Entry(
                table_frame, textvariable=amortization_var, width=12
            )
            amortization_entry.grid(row=row, column=2, sticky="nsew", padx=1, pady=1)
            row_vars["amortization"] = amortization_var

            # Техническое обслуживание
            maintenance_var = tk.DoubleVar(value=costs["maintenance"])
            maintenance_entry = ttk.Entry(
                table_frame, textvariable=maintenance_var, width=12
            )
            maintenance_entry.grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
            row_vars["maintenance"] = maintenance_var

            # Аренда земельного участка
            rent_var = tk.DoubleVar(value=costs["rent"])
            rent_entry = ttk.Entry(table_frame, textvariable=rent_var, width=12)
            rent_entry.grid(row=row, column=4, sticky="nsew", padx=1, pady=1)
            row_vars["rent"] = rent_var

            # Итоговая сумма (вычисляемое поле)
            total_var = tk.DoubleVar(
                value=sum(
                    [
                        costs["electricity"],
                        costs["amortization"],
                        costs["maintenance"],
                        costs["rent"],
                    ]
                )
            )
            total_label = ttk.Label(
                table_frame,
                textvariable=total_var,
                borderwidth=1,
                relief="solid",
                padding=5,
            )
            total_label.grid(row=row, column=5, sticky="nsew", padx=1, pady=1)
            row_vars["total"] = total_var

            # Сохраняем переменные
            self.operational_vars[station_model] = row_vars

            # Привязываем обновление итога при изменении значений
            for var in [electricity_var, amortization_var, maintenance_var, rent_var]:
                var.trace(
                    "w",
                    lambda *args, model=station_model: self.update_operational_total(
                        model
                    ),
                )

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
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Заголовок
        title_label = ttk.Label(
            scrollable_frame,
            text="Трансформаторные мощности ТП",
            font=("Arial", 12, "bold"),
        )
        title_label.pack(pady=10)

        # Создаем таблицу
        table_frame = ttk.Frame(scrollable_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Заголовки таблицы
        headers = [
            "ТП",
            "Установленная мощность, МВА",
            "Загрузка, МВА",
            "Свободная мощность, МВА",
            "Коэфф. загрузки",
        ]
        for col, header in enumerate(headers):
            label = ttk.Label(
                table_frame,
                text=header,
                borderwidth=1,
                relief="solid",
                padding=5,
                background="#f0f0f0",
                font=("Arial", 9, "bold"),
            )
            label.grid(row=0, column=col, sticky="nsew", padx=1, pady=1)

        # Заполняем таблицу данными
        row = 1
        total_power = 0
        total_load = 0

        for tp_name, data in self.transformer_data.items():
            power = data["power"]
            load = data["load"]
            free_power = power - load
            load_factor = load / power if power > 0 else 0

            total_power += power
            total_load += load

            # Название ТП
            ttk.Label(
                table_frame, text=tp_name, borderwidth=1, relief="solid", padding=3
            ).grid(row=row, column=0, sticky="nsew", padx=1, pady=1)

            # Установленная мощность
            ttk.Label(
                table_frame,
                text=f"{power:.2f}",
                borderwidth=1,
                relief="solid",
                padding=3,
            ).grid(row=row, column=1, sticky="nsew", padx=1, pady=1)

            # Загрузка
            ttk.Label(
                table_frame,
                text=f"{load:.3f}",
                borderwidth=1,
                relief="solid",
                padding=3,
            ).grid(row=row, column=2, sticky="nsew", padx=1, pady=1)

            # Свободная мощность
            free_power_label = ttk.Label(
                table_frame,
                text=f"{free_power:.3f}",
                borderwidth=1,
                relief="solid",
                padding=3,
            )
            free_power_label.grid(row=row, column=3, sticky="nsew", padx=1, pady=1)

            # Подсвечиваем ТП со значительной свободной мощностью
            if free_power >= 1.0:
                free_power_label.configure(background="#d4edda")

            # Коэффициент загрузки
            load_factor_label = ttk.Label(
                table_frame,
                text=f"{load_factor:.2%}",
                borderwidth=1,
                relief="solid",
                padding=3,
            )
            load_factor_label.grid(row=row, column=4, sticky="nsew", padx=1, pady=1)

            # Подсвечиваем перегруженные ТП
            if load_factor > 0.8:
                load_factor_label.configure(background="#f8d7da")

            row += 1

        # Итоговая строка
        total_free = total_power - total_load
        avg_load_factor = total_load / total_power if total_power > 0 else 0

        ttk.Label(
            table_frame,
            text="ВСЕГО",
            borderwidth=1,
            relief="solid",
            padding=3,
            font=("Arial", 9, "bold"),
        ).grid(row=row, column=0, sticky="nsew", padx=1, pady=1)
        ttk.Label(
            table_frame,
            text=f"{total_power:.2f}",
            borderwidth=1,
            relief="solid",
            padding=3,
            font=("Arial", 9, "bold"),
        ).grid(row=row, column=1, sticky="nsew", padx=1, pady=1)
        ttk.Label(
            table_frame,
            text=f"{total_load:.3f}",
            borderwidth=1,
            relief="solid",
            padding=3,
            font=("Arial", 9, "bold"),
        ).grid(row=row, column=2, sticky="nsew", padx=1, pady=1)
        ttk.Label(
            table_frame,
            text=f"{total_free:.3f}",
            borderwidth=1,
            relief="solid",
            padding=3,
            font=("Arial", 9, "bold"),
        ).grid(row=row, column=3, sticky="nsew", padx=1, pady=1)
        ttk.Label(
            table_frame,
            text=f"{avg_load_factor:.2%}",
            borderwidth=1,
            relief="solid",
            padding=3,
            font=("Arial", 9, "bold"),
        ).grid(row=row, column=4, sticky="nsew", padx=1, pady=1)

        # Настраиваем веса столбцов
        for col in range(5):
            table_frame.columnconfigure(col, weight=1)

    def create_heatmap_tab(self, parent):
        """Создание вкладки с тепловой картой"""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Заголовок
        title_label = ttk.Label(
            main_frame,
            text="Тепловая карта зарядных сессий региона",
            font=("Arial", 12, "bold"),
        )
        title_label.pack(pady=10)

        # Параметры цен
        price_frame = ttk.LabelFrame(main_frame, text="Параметры цен")
        price_frame.pack(fill=tk.X, pady=10)

        ttk.Label(price_frame, text="Цена продажи э/э через ЭЗС (руб/кВт·ч):").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=2
        )
        self.selling_price_var = tk.DoubleVar(value=self.selling_price)
        ttk.Entry(price_frame, textvariable=self.selling_price_var, width=10).grid(
            row=0, column=1, padx=5, pady=2
        )

        ttk.Label(
            price_frame,
            text="Цена покупки э/э у Гарантирующего поставщика (руб/кВт·ч):",
        ).grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.purchase_price_var = tk.DoubleVar(value=self.purchase_price)
        ttk.Entry(price_frame, textvariable=self.purchase_price_var, width=10).grid(
            row=1, column=1, padx=5, pady=2
        )

        # Кнопка обновления расчетов
        ttk.Button(
            price_frame,
            text="Обновить расчеты",
            command=self.update_heatmap_calculations,
        ).grid(row=0, column=2, rowspan=2, padx=10, pady=2)

        # Создаем редактируемую таблицу тепловой карты
        heatmap_table_frame = ttk.LabelFrame(
            main_frame, text="Редактируемая тепловая карта (сессий/сутки)"
        )
        heatmap_table_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # Создаем таблицу для редактирования
        self.heatmap_vars = []
        for i in range(15):
            row_vars = []
            for j in range(15):
                var = tk.StringVar(value=str(self.heatmap_data[i][j]))
                entry = ttk.Entry(
                    heatmap_table_frame, textvariable=var, width=3, justify="center"
                )
                entry.grid(row=i, column=j, padx=1, pady=1)
                row_vars.append(var)
            self.heatmap_vars.append(row_vars)

        # Информация о расчетах
        self.heatmap_info_label = ttk.Label(main_frame, text="", font=("Arial", 10))
        self.heatmap_info_label.pack(pady=5)

        # Кнопка обновления тепловой карты
        ttk.Button(
            main_frame, text="Обновить тепловую карту", command=self.update_heatmap_data
        ).pack(pady=5)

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
        avg_sessions_per_cell = (
            total_sessions / (len(self.heatmap_data) * len(self.heatmap_data[0]))
            if self.heatmap_data
            else 0
        )

        # Расчет потенциального дохода
        selling_price = self.selling_price_var.get()
        purchase_price = self.purchase_price_var.get()
        margin = selling_price - purchase_price

        # Предполагаем, что каждая сессия - это зарядка 50 кВт·ч
        energy_per_session = 50  # кВт·ч
        daily_revenue = total_sessions * energy_per_session * margin
        monthly_revenue = daily_revenue * 30
        yearly_revenue = monthly_revenue * 12

        info_text = (
            f"Всего зарядных сессий в сутки: {total_sessions:.0f} | "
            f"Среднее на ячейку: {avg_sessions_per_cell:.2f} | "
            f"Маржа: {margin:.2f} руб/кВт·ч\n"
            f"Потенциальный доход: {daily_revenue:,.0f} руб/день | "
            f"{monthly_revenue:,.0f} руб/мес | {yearly_revenue:,.0f} руб/год"
        )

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
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Заголовок
        title_label = ttk.Label(
            scrollable_frame,
            text="Карта размещения трансформаторных подстанций в регионе",
            font=("Arial", 12, "bold"),
        )
        title_label.pack(pady=10)

        # Создаем таблицу
        table_frame = ttk.Frame(scrollable_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Заголовки таблицы
        headers = [
            "Строка",
            "Столбец",
            "Наименование ТП",
            "Сетевой район",
            "Регион",
            "Адрес",
            "Класс напряжения",
            "Мощность, МВА",
            "Загрузка, МВА",
            "Расстояние, м",
        ]

        for col, header in enumerate(headers):
            label = ttk.Label(
                table_frame,
                text=header,
                borderwidth=1,
                relief="solid",
                padding=3,
                background="#f0f0f0",
                font=("Arial", 8, "bold"),
                wraplength=120,
            )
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
        info_frame = ttk.LabelFrame(
            scrollable_frame, text="Информация о карте размещения"
        )
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        # Статистика
        self.placement_stats_label = ttk.Label(info_frame, text="", font=("Arial", 9))
        self.placement_stats_label.pack(anchor=tk.W, padx=5, pady=2, fill=tk.X)

        # Кнопка обновления статистики
        ttk.Button(
            info_frame, text="Обновить статистику", command=self.update_placement_stats
        ).pack(anchor=tk.W, padx=5, pady=5)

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
            avg_distance = (
                total_distance / len(self.placement_vars) if self.placement_vars else 0
            )

            stats_text = (
                f"Суммарная мощность: {total_power:.2f} МВА | "
                f"Суммарная загрузка: {total_load:.3f} МВА | "
                f"Средняя загрузка: {avg_load_factor:.1f}% | "
                f"Среднее расстояние: {avg_distance:.1f} м"
            )

            self.placement_stats_label.config(text=stats_text)

        except Exception as e:
            self.placement_stats_label.config(
                text=f"Ошибка расчета статистики: {str(e)}"
            )

    def create_financial_tab(self, parent):
        """Создание вкладки для финансовых расчетов"""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Заголовок
        title_label = ttk.Label(
            main_frame,
            text="Информация для финансовых расчетов по проекту",
            font=("Arial", 12, "bold"),
        )
        title_label.pack(pady=10)

        # Параметры проекта
        params_frame = ttk.LabelFrame(main_frame, text="Параметры проекта")
        params_frame.pack(fill=tk.X, pady=10)

        # Срок окупаемости
        ttk.Label(params_frame, text="Срок окупаемости (лет):").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=2
        )
        self.payback_period_var = tk.IntVar(value=7)
        ttk.Entry(params_frame, textvariable=self.payback_period_var, width=10).grid(
            row=0, column=1, padx=5, pady=2
        )

        # Бюджет проекта
        ttk.Label(params_frame, text="Бюджет проекта (руб):").grid(
            row=1, column=0, sticky=tk.W, padx=5, pady=2
        )
        self.project_budget_var = tk.DoubleVar(value=50000000)
        ttk.Entry(params_frame, textvariable=self.project_budget_var, width=15).grid(
            row=1, column=1, padx=5, pady=2
        )

        # Ставка дисконтирования
        ttk.Label(params_frame, text="Ставка дисконтирования (%):").grid(
            row=2, column=0, sticky=tk.W, padx=5, pady=2
        )
        self.discount_rate_var = tk.DoubleVar(value=10.0)
        ttk.Entry(params_frame, textvariable=self.discount_rate_var, width=10).grid(
            row=2, column=1, padx=5, pady=2
        )

        # Расчетные показатели
        calc_frame = ttk.LabelFrame(main_frame, text="Расчетные показатели")
        calc_frame.pack(fill=tk.X, pady=10)

        self.financial_info_label = ttk.Label(
            calc_frame,
            text="Введите параметры и выполните расчет",
            font=("Arial", 10),
            justify=tk.LEFT,
        )
        self.financial_info_label.pack(padx=10, pady=10, fill=tk.X)

        # Кнопка расчета
        ttk.Button(
            main_frame,
            text="Рассчитать финансовые показатели",
            command=self.calculate_financial_metrics,
        ).pack(pady=10)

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
            simple_payback = (
                project_budget / yearly_net_income
                if yearly_net_income > 0
                else float("inf")
            )

            # Расчет NPV (чистой приведенной стоимости)
            npv = 0
            for year in range(1, payback_period + 1):
                npv += yearly_net_income / ((1 + discount_rate) ** year)
            npv -= project_budget

            # Расчет IRR (внутренней нормы доходности) - упрощенный
            irr = (
                (yearly_net_income / project_budget) * 100 if project_budget > 0 else 0
            )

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
                report += (
                    f"✓ Внутренняя норма доходности превышает ставку дисконтирования"
                )
            else:
                report += f"✗ Внутренняя норма доходности ниже ставки дисконтирования"

            self.financial_info_label.config(text=report)

        except Exception as e:
            messagebox.showerror(
                "Ошибка", f"Ошибка расчета финансовых показателей: {str(e)}"
            )

    def update_power_info(self, *args):
        """Обновление информации о расчетной мощности"""
        fast_charging, slow_charging = self.get_ezs_parameters()

        total_power = 0
        for ezs_type, quantity in fast_charging.items():
            power = self.calculator.physical_model["ezs_parameters"]["fast_charging"][
                ezs_type
            ]["power"]
            total_power += power * quantity

        for ezs_type, quantity in slow_charging.items():
            power = self.calculator.physical_model["ezs_parameters"]["slow_charging"][
                ezs_type
            ]["power"]
            total_power += power * quantity

        simultaneity = self.simult_var.get()
        calculated_power = total_power * simultaneity

        self.power_info_label.config(
            text=f"Расчетная мощность: {total_power} кВт (с учетом коэффициента {simultaneity}: {calculated_power:.1f} кВт)"
        )

        # Автоматически обновляем информацию об оборудовании
        if total_power > 0:
            cable_params = self.calculator.calculate_cable_parameters(calculated_power)
            equipment_info = f"Автоматически подобрано: {cable_params['cable_type']} {cable_params['cable_section']}, труба Ø{cable_params['pipe_diameter']} мм\n"
            equipment_info += (
                f"Нормативный документ: ПУЭ 7 изд. гл. 1.3, СНиП 3.05.06-85"
            )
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
            total = (
                row_vars["electricity"].get()
                + row_vars["amortization"].get()
                + row_vars["maintenance"].get()
                + row_vars["rent"].get()
            )
            row_vars["total"].set(total)

    def calculate_estimate(self):
        """Выполнение расчета и вывод результатов"""
        messagebox.showinfo("Расчет", "Функция расчета сметы будет реализована здесь")

    def clear_fields(self):
        """Очистка всех полей ввода"""
        messagebox.showinfo("Очистка", "Функция очистки полей будет реализована здесь")


# Класс EZSCableRouteCalculator должен быть здесь полностью реализован
class EZSCableRouteCalculator:
    """Комплексный калькулятор стоимости технологического присоединения ЭЗС"""

    def __init__(self):
        self.init_physical_model_db()
        self.init_cost_databases()
        self.init_cable_selection_db()
        self.init_operational_costs_db()

    def init_physical_model_db(self):
        """Инициализация базы данных физической модели трассы"""
        self.physical_model = {
            "ezs_parameters": {
                "fast_charging": {
                    "ABB Terra 23 CJG": {
                        "power": 22,
                        "quantity": 0,
                        "unit_cost": 1500000,
                        "ports": "CCS Combo",
                        "simultaneous": 1,
                    },
                    "ABB Terra 53 CJG": {
                        "power": 52,
                        "quantity": 0,
                        "unit_cost": 1950000,
                        "ports": "CCS Combo",
                        "simultaneous": 1,
                    },
                    "ABB Terra 53 CJG (модернизированная)": {
                        "power": 52,
                        "quantity": 0,
                        "unit_cost": 2100000,
                        "ports": "CCS Combo",
                        "simultaneous": 1,
                    },
                    "Е-пром 150": {
                        "power": 150,
                        "quantity": 1,
                        "unit_cost": 3000000,
                        "ports": "CCS Combo 2, CHAdeMO, GB/T",
                        "simultaneous": 3,
                    },
                },
                "slow_charging": {
                    "АЭГ B1160": {
                        "power": 3.7,
                        "quantity": 0,
                        "unit_cost": 90000,
                        "ports": "Cable-Type 1, Type 2",
                        "simultaneous": 1,
                    },
                    "АЭГ B1320": {
                        "power": 7.4,
                        "quantity": 0,
                        "unit_cost": 110000,
                        "ports": "Cable-Type 1, Type 2",
                        "simultaneous": 1,
                    },
                    "АЭГ B3160": {
                        "power": 11,
                        "quantity": 0,
                        "unit_cost": 135000,
                        "ports": "Cable-Type 1, Type 2",
                        "simultaneous": 1,
                    },
                    "АЭГ B3320": {
                        "power": 22,
                        "quantity": 0,
                        "unit_cost": 185000,
                        "ports": "Cable-Type 1, Type 2",
                        "simultaneous": 1,
                    },
                    "АЭГ B3630": {
                        "power": 43,
                        "quantity": 0,
                        "unit_cost": 300000,
                        "ports": "Cable-Type 1, Type 2",
                        "simultaneous": 1,
                    },
                    "Terra 53 CJG (AC)": {
                        "power": 43,
                        "quantity": 0,
                        "unit_cost": 1400000,
                        "ports": "Type 2",
                        "simultaneous": 1,
                    },
                    "АЭГ B1161": {
                        "power": 3.7,
                        "quantity": 0,
                        "unit_cost": 90000,
                        "ports": "Type 2",
                        "simultaneous": 1,
                    },
                    "АЭГ B1321": {
                        "power": 7.4,
                        "quantity": 0,
                        "unit_cost": 110000,
                        "ports": "Type 2",
                        "simultaneous": 1,
                    },
                    "АЭГ B3161": {
                        "power": 11,
                        "quantity": 0,
                        "unit_cost": 135000,
                        "ports": "Type 2",
                        "simultaneous": 1,
                    },
                    "АЭГ B3321": {
                        "power": 22,
                        "quantity": 1,
                        "unit_cost": 185000,
                        "ports": "Type 2",
                        "simultaneous": 1,
                    },
                    "АЭГ B1162": {
                        "power": 7.4,
                        "quantity": 0,
                        "unit_cost": 160000,
                        "ports": "2xType 2",
                        "simultaneous": 2,
                    },
                    "АЭГ B1322": {
                        "power": 14.8,
                        "quantity": 0,
                        "unit_cost": 210000,
                        "ports": "2xType 2",
                        "simultaneous": 2,
                    },
                    "АЭГ B3162": {
                        "power": 22,
                        "quantity": 0,
                        "unit_cost": 270000,
                        "ports": "2xType 2",
                        "simultaneous": 2,
                    },
                    "АЭГ B3322 (EV-Box) (модернизированная)": {
                        "power": 44,
                        "quantity": 0,
                        "unit_cost": 375000,
                        "ports": "2xType 2",
                        "simultaneous": 2,
                    },
                    "АЭГ B3632": {
                        "power": 44,
                        "quantity": 0,
                        "unit_cost": 425000,
                        "ports": "2xType 2 (с кабелем)",
                        "simultaneous": 2,
                    },
                    "Ensto EVC100-49": {
                        "power": 7.4,
                        "quantity": 0,
                        "unit_cost": 120000,
                        "ports": "Type 2",
                        "simultaneous": 1,
                    },
                },
                "simultaneity_factor": 0.8,
            }
        }

    def init_operational_costs_db(self):
        """Инициализация базы данных операционных расходов"""
        self.operational_costs_db = {
            "ABB Terra 23 CJG": {
                "electricity": 6862.64,
                "amortization": 16275.7,
                "maintenance": 8500.0,
                "rent": 2000.0,
            },
            "ABB Terra 53 CJG": {
                "electricity": 7027.91,
                "amortization": 52729.53,
                "maintenance": 8500.0,
                "rent": 3615.03,
            },
            "ABB Terra 53 CJG (модернизированная)": {
                "electricity": 6429.79,
                "amortization": 52729.53,
                "maintenance": 8500.0,
                "rent": 8780.68,
            },
            "Е-пром 150": {
                "electricity": 26616.34,
                "amortization": 76438.33,
                "maintenance": 8500.0,
                "rent": 3826.59,
            },
            "АЭГ B3322 (EV-Box) (модернизированная)": {
                "electricity": 1015.23,
                "amortization": 17348.79,
                "maintenance": 8500.0,
                "rent": 1500.0,
            },
            "Ensto EVC100-49": {
                "electricity": 519.42,
                "amortization": 1388.54,
                "maintenance": 8500.0,
                "rent": 1000.0,
            },
            "АЭГ B1160": {
                "electricity": 500.0,
                "amortization": 1500.0,
                "maintenance": 3000.0,
                "rent": 500.0,
            },
            "АЭГ B1320": {
                "electricity": 600.0,
                "amortization": 1800.0,
                "maintenance": 3500.0,
                "rent": 600.0,
            },
            "АЭГ B3160": {
                "electricity": 800.0,
                "amortization": 2200.0,
                "maintenance": 4000.0,
                "rent": 700.0,
            },
            "АЭГ B3320": {
                "electricity": 1200.0,
                "amortization": 2800.0,
                "maintenance": 4500.0,
                "rent": 800.0,
            },
            "АЭГ B3630": {
                "electricity": 2000.0,
                "amortization": 4500.0,
                "maintenance": 5000.0,
                "rent": 1000.0,
            },
            "Terra 53 CJG (AC)": {
                "electricity": 2500.0,
                "amortization": 18000.0,
                "maintenance": 6000.0,
                "rent": 2000.0,
            },
            "АЭГ B1161": {
                "electricity": 500.0,
                "amortization": 1500.0,
                "maintenance": 3000.0,
                "rent": 500.0,
            },
            "АЭГ B1321": {
                "electricity": 600.0,
                "amortization": 1800.0,
                "maintenance": 3500.0,
                "rent": 600.0,
            },
            "АЭГ B3161": {
                "electricity": 800.0,
                "amortization": 2200.0,
                "maintenance": 4000.0,
                "rent": 700.0,
            },
            "АЭГ B3321": {
                "electricity": 1200.0,
                "amortization": 2800.0,
                "maintenance": 4500.0,
                "rent": 800.0,
            },
            "АЭГ B1162": {
                "electricity": 700.0,
                "amortization": 2500.0,
                "maintenance": 4000.0,
                "rent": 600.0,
            },
            "АЭГ B1322": {
                "electricity": 900.0,
                "amortization": 3200.0,
                "maintenance": 4500.0,
                "rent": 700.0,
            },
            "АЭГ B3162": {
                "electricity": 1100.0,
                "amortization": 4000.0,
                "maintenance": 5000.0,
                "rent": 800.0,
            },
            "АЭГ B3632": {
                "electricity": 2200.0,
                "amortization": 6500.0,
                "maintenance": 5500.0,
                "rent": 1200.0,
            },
        }

    def get_operational_costs_data(self):
        """Получение данных об операционных расходах"""
        return self.operational_costs_db

    def calculate_cable_parameters(self, power_kw):
        """Автоматический расчет параметров кабеля и трубы"""
        return {
            "cable_type": "ААБл",
            "cable_section": "4×95 мм²",
            "pipe_diameter": 110,
            "calculated_power": power_kw,
        }

    def init_cost_databases(self):
        """Инициализация баз данных стоимостных параметров"""
        self.cost_db = {}

    def init_cable_selection_db(self):
        """Инициализация базы данных для выбора кабеля"""
        self.cable_selection_db = {}


def main():
    """Основная функция запуска приложения"""
    root = tk.Tk()
    app = EZSCableRouteCalculatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
