import tkinter as tk
from tkinter import ttk, messagebox
from pprint import pprint
import requests
import sqlite3
from datetime import datetime
import json


class EZSCableRouteCalculatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор технологии ЭЗС")
        self.root.geometry("1200x700")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Создание вкладок
        self.targets_tab = ttk.Frame(self.notebook)
        self.ezs_tab = ttk.Frame(self.notebook)
        self.route_tab = ttk.Frame(self.notebook)
        self.operational_tab = ttk.Frame(self.notebook)
        self.heatmap_tab = ttk.Frame(self.notebook)
        self.placement_tab = ttk.Frame(self.notebook)
        self.financial_tab = ttk.Frame(self.notebook)
        self.log_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.targets_tab, text="Целевые показатели")
        self.notebook.add(self.ezs_tab, text="Параметры ЭЗС")
        self.notebook.add(self.route_tab, text="Параметры трассы")
        self.notebook.add(self.operational_tab, text="Операционные расходы")
        self.notebook.add(self.heatmap_tab, text="Тепловая карта")
        self.notebook.add(self.placement_tab, text="Карта размещения ТП")
        self.notebook.add(self.financial_tab, text="Финансовые расчеты")
        self.notebook.add(self.log_tab, text="Логи")

        # Переменные
        self.power_var = tk.DoubleVar(value=0.0)
        self.address_var = tk.StringVar()
        self.route_length_var = tk.DoubleVar(value=0.0)
        self.cable_material_var = tk.StringVar(value="Медь")
        self.selected_ezs_log = tk.StringVar()
        self.ezs_quantity_vars = {}

        # Очистка временных данных при запуске
        if hasattr(self, "ezs_quantities_temp"):
            del self.ezs_quantities_temp
        if hasattr(self, "route_params"):
            del self.route_params

        # Сначала создаем вкладку логов
        self.create_log_tab()

        # Затем создаем остальные вкладки
        self.create_targets_tab()
        self.create_ezs_tab(self.ezs_tab)
        self.create_route_tab()
        self.create_operational_tab()
        self.create_heatmap_tab()
        self.create_ezs_registry_tab()
        self.create_placement_tab()

        self.init_cost_databases()

        self.log("Программа запущена. Все данные инициализированы нулевыми значениями.")
        self.enable_log_ctrl_c()

    def calculate_complete_estimate_detailed(
        self, route_params, selected_ezs, operational_costs, cable_data
    ):
        """Полный расчет сметы в формате как в deepseek_python_20251021_7d73a2-20"""

        # Расчет общей мощности для подбора кабеля
        total_power = sum(ezs["power"] * ezs["quantity"] for ezs in selected_ezs)
        simultaneity = self.simult_var.get()
        calculated_power = total_power * simultaneity

        # Подбор кабеля по мощности
        selected_cable = self.select_cable_by_power(calculated_power, cable_data)

        # 1. Расчет стоимости ЭЗС (ТАБЛИЦА 1)
        ezs_costs = self.calculate_ezs_costs_detailed(selected_ezs)

        # 2. Расчет стоимости кабельной продукции (ТАБЛИЦА 2) - ИСПРАВЛЕНО: 2 аргумента
        cable_costs = self.calculate_cable_costs_detailed(route_params, selected_cable)

        # 3. Расчет стоимости труб (ТАБЛИЦА 3) - ИСПРАВЛЕНО: 2 аргумента
        pipe_costs = self.calculate_pipe_costs_detailed(route_params, selected_cable)

        # 4. Расчет стоимости земляных работ (ТАБЛИЦА 4) - ИСПРАВЛЕНО: 1 аргумент
        earth_works_costs = self.calculate_earth_works_costs_detailed(route_params)

        # 5. Расчет дополнительных работ (ТАБЛИЦА 5) - ИСПРАВЛЕНО: 1 аргумент
        additional_costs = self.calculate_additional_costs_detailed(route_params)

        # 6. Расчет операционных расходов (ТАБЛИЦА 6) - ИСПРАВЛЕНО: 2 аргумента
        operational_total = self.calculate_operational_costs_detailed(
            selected_ezs, operational_costs
        )

        # Итоговая смета
        total_capex = (
            ezs_costs["total"]
            + cable_costs["total"]
            + pipe_costs["total"]
            + earth_works_costs["total"]
            + additional_costs["total"]
        )

        return {
            "project_info": {
                "project_name": "Технологическое присоединение ЭЗС",
                "location": "Санкт-Петербург",
                "calculation_date": datetime.now().strftime("%d.%m.%Y"),
            },
            "route_info": {
                **route_params,
                "cable_type": selected_cable.get("cable_type", "ААБл"),
                "cable_section": selected_cable.get("cable_section", "4x95 мм²"),
                "pipe_diameter": selected_cable.get("pipe_diameter", 110),
            },
            "ezs_info": {
                "total_power": total_power,
                "calculated_power": calculated_power,
                "simultaneity_factor": simultaneity,
                "stations_count": len(selected_ezs),
                "total_stations": sum(ezs["quantity"] for ezs in selected_ezs),
            },
            "sections": {
                "Зарядные станции": ezs_costs,
                "Кабельная продукция": cable_costs,
                "Трубы": pipe_costs,
                "Земляные работы": earth_works_costs,
                "Дополнительные работы и материалы": additional_costs,
            },
            "operational_costs": operational_total,
            "total_estimate": {
                "capex": total_capex,
                "opex_annual": operational_total["annual_total"],
                "total_first_year": total_capex + operational_total["annual_total"],
            },
        }

    def create_log_tab(self):
        self.log_text = tk.Text(self.log_tab, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.config(
            state=tk.DISABLED
        )  # виджет изначально заблокирован для изменения
        self.log_text.bind("<Control-c>", self.copy_selection)  # обработчик копирования

    def copy_selection(self, event):
        try:
            selection = self.log_text.get(tk.SEL_FIRST, tk.SEL_LAST)
            self.root.clipboard_clear()
            self.root.clipboard_append(selection)
        except tk.TclError:
            pass
        return "break"

    def copy_log_text(self, event=None):
        self.log_text.config(state=tk.NORMAL)
        try:
            self.log_text.event_generate("<<Copy>>")
        finally:
            self.log_text.config(state=tk.DISABLED)
        return "break"

    def log(self, message):
        self.log_text.config(state=tk.NORMAL)  # разблокировать виджет для записи
        self.log_text.insert(
            tk.END, message + "\n"
        )  # вставить сообщение с переходом на новую строку
        self.log_text.see(tk.END)  # прокрутить к последнему сообщению
        self.log_text.config(state=tk.DISABLED)  # снова блокировать виджет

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

    def create_ezs_registry_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Формирование реестра ЭЗС")

        controls_frame = ttk.Frame(tab)
        controls_frame.pack(pady=10, padx=10, fill=tk.X)

        # Инициализация переменных для выбора строки, столбца и мин. мощности с нужными значениями
        self.heatmap_row_var = tk.IntVar(value=5)  # строка = 5
        self.heatmap_col_var = tk.IntVar(value=6)  # столбец = 6
        self.min_power_var = tk.DoubleVar(value=100.0)  # минимальная мощность = 100

        ttk.Label(controls_frame, text="Строка тепловой карты:").grid(
            row=0, column=0, sticky=tk.W, padx=5
        )
        row_spin = ttk.Spinbox(
            controls_frame, from_=1, to=15, textvariable=self.heatmap_row_var, width=5
        )
        row_spin.grid(row=0, column=1, padx=5)

        ttk.Label(controls_frame, text="Столбец тепловой карты:").grid(
            row=0, column=2, sticky=tk.W, padx=5
        )
        col_spin = ttk.Spinbox(
            controls_frame, from_=1, to=15, textvariable=self.heatmap_col_var, width=5
        )
        col_spin.grid(row=0, column=3, padx=5)

        ttk.Label(controls_frame, text="Мин. расчетная мощность, кВт:").grid(
            row=0, column=4, sticky=tk.W, padx=5
        )
        min_power_entry = ttk.Entry(
            controls_frame, textvariable=self.min_power_var, width=10
        )
        min_power_entry.grid(row=0, column=5, padx=5)

        btn_calc = ttk.Button(
            controls_frame,
            text="Сформировать реестр ЭЗС",
            command=self.generate_ezs_registry,
        )
        btn_calc.grid(row=0, column=6, padx=10)

        columns = (
            "ТП",
            "Строка",
            "Столбец",
            "Мощность",
            "Загрузка",
            "Свободная мощность",
            "Расстояние",
            "Дополнительные ТП",
            "Стоимость подключения",
            "LCOC",
        )
        self.registry_tree = ttk.Treeview(tab, columns=columns, show="headings")
        for col in columns:
            self.registry_tree.heading(col, text=col)
            self.registry_tree.column(col, width=120, anchor=tk.CENTER)
        self.registry_tree.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)

        self.registry_info_label = ttk.Label(tab, text="")
        self.registry_info_label.pack(pady=5, padx=10)

    def generate_ezs_registry(self):
        """Формирование реестра ЭЗС на основе тепловой карты"""
        try:
            # Проверка доступности данных
            if not self.check_data_availability():
                self.log("Попытка автоматического восстановления данных...")
                if not self.restore_missing_data():
                    self.log(
                        "Ошибка данных: Необходимые данные не загружены. "
                        "Пожалуйста:\n1. Проверьте вкладку 'Карта размещения ТП'\n"
                        "2. Убедитесь что база данных доступна\n3. Перезапустите приложение"
                    )
                    messagebox.showerror(
                        "Ошибка данных",
                        "Необходимые данные не загружены. Пожалуйста:\n"
                        "1. Проверьте вкладку 'Карта размещения ТП'\n"
                        "2. Убедитесь что база данных доступна\n"
                        "3. Перезагрузите приложение",
                    )
                    return

            # Получение и проверка диапазонов значений
            row = self.heatmap_row_var.get()
            col = self.heatmap_col_var.get()
            min_power = self.min_power_var.get()

            if not (1 <= row <= 15 and 1 <= col <= 15):
                self.log("Ошибка: Строка и столбец должны быть в диапазоне 1..15")
                messagebox.showerror(
                    "Ошибка", "Строка и столбец должны быть в диапазоне 1..15"
                )
                return

            if min_power <= 0:
                self.log("Ошибка: Минимальная мощность должна быть положительной")
                messagebox.showerror(
                    "Ошибка", "Минимальная мощность должна быть положительной"
                )
                return

            self.log(
                f"Формирование реестра – Тепловая карта: строка {row}, столбец {col}, мин. мощность {min_power}"
            )

            # Проверка и получение интенсивности из тепловой карты
            try:
                intensity = self.heatmap_data[row - 1][col - 1]
            except IndexError:
                self.log(
                    f"Ошибка: ячейка [{row-1}][{col-1}] недоступна в тепловой карте"
                )
                messagebox.showerror(
                    "Ошибка", f"Ячейка [{row},{col}] недоступна в тепловой карте"
                )
                return

            self.log(f"Интенсивность выбранной ячейки: {intensity:.3f}")

            # Диагностическая информация
            self.log(
                f"Размер тепловой карты: {len(self.heatmap_data)}x{len(self.heatmap_data[0])}"
            )
            self.log(f"Количество ТП в placement_vars: {len(self.placement_vars)}")

            # Расчёт требуемой мощности и лог
            required_power_kw = self.calculate_required_power(intensity, min_power)
            self.log(f"Требуемая мощность рассчитана: {required_power_kw:.3f} кВт")

            required_power_mva = required_power_kw / 1000
            self.log(f"Требуемая мощность в МВА: {required_power_mva:.3f}")

            # Поиск вариантов подключения и лог
            options = self.find_best_connection_options(required_power_mva)
            self.log(f"Найдено вариантов подключения: {len(options)}")

            if not options:
                self.log("Предупреждение: варианты подключения не найдены")
                messagebox.showwarning(
                    "Варианты не найдены",
                    f"Для выбранной точки ({row},{col}) не найдено подходящих ТП.\n"
                    f"Требуемая мощность: {required_power_kw:.1f} кВт\n"
                    f"Попробуйте выбрать другую точку или уменьшить минимальную мощность.",
                )

            self.registry_tree.delete(*self.registry_tree.get_children())

            total_cost = 0.0
            total_lcoc = 0.0
            count = 0

            for i, option in enumerate(options[:5]):
                try:
                    main_tp_idx = option["main_tp_index"]

                    if main_tp_idx >= len(self.placement_vars):
                        self.log(
                            f"Предупреждение: индекс ТП {main_tp_idx} превышает размер placement_vars"
                        )
                        continue

                    additional_tps = option["additional_tps"]
                    total_cost_opt = option["total_cost"]
                    lcoc_opt = option["lcoc"]

                    self.log(
                        f"Обрабатывается вариант {i+1} с главной ТП индексом: {main_tp_idx}"
                    )

                    tp_vars = self.placement_vars[main_tp_idx]

                    power = float(tp_vars[4].get())
                    load = float(tp_vars[5].get())
                    free_power = float(tp_vars[6].get())
                    distance = float(tp_vars[7].get())
                    tp_name = tp_vars[2]
                    tp_row = tp_vars[0]
                    tp_col = tp_vars[1]

                    self.log(
                        f"Ближайшая ЭЗС: '{tp_name}', Расстояние: {distance:.1f} м, Свободная мощность: {free_power:.3f} МВт"
                    )

                    self.registry_tree.insert(
                        "",
                        "end",
                        values=(
                            tp_name,
                            int(tp_row),
                            int(tp_col),
                            f"{power:.3f}",
                            f"{load:.3f}",
                            f"{free_power:.3f}",
                            f"{distance:.0f}",
                            (
                                ", ".join(
                                    [self.placement_vars[j][2] for j in additional_tps]
                                )
                                if additional_tps
                                else ""
                            ),
                            f"{total_cost_opt:,.0f}",
                            f"{lcoc_opt:.2f}",
                        ),
                    )

                    total_cost += total_cost_opt
                    total_lcoc += lcoc_opt
                    count += 1

                except Exception as e:
                    self.log(f"Ошибка обработки варианта {i}: {e}")
                    continue

            if count > 0:
                avg_cost = total_cost / count
                avg_lcoc = total_lcoc / count
                info_text = (
                    f"Выбрана точка: {row},{col} | Интенсивность: {intensity:.2f} | "
                    f"Требуемая мощность: {required_power_kw:.1f} кВт | "
                    f"Показывается {count} из {len(options)} вариантов | "
                    f"Средняя стоимость: {avg_cost:,.0f} руб | "
                    f"Средний LCOC: {avg_lcoc:.2f} руб/кВт·ч"
                )
            else:
                info_text = (
                    f"Выбрана точка: {row},{col} | Интенсивность: {intensity:.2f} | "
                    f"Требуемая мощность: {required_power_kw:.1f} кВт | "
                    f"Варианты не найдены или содержат ошибки"
                )

            self.registry_info_label.config(text=info_text)
            self.log(f"Формирование реестра завершено. Обработано {count} вариантов")

        except Exception as e:
            error_msg = f"Критическая ошибка формирования реестра: {e}"
            self.log(error_msg)
            messagebox.showerror(
                "Критическая ошибка",
                f"Произошла критическая ошибка:\n{error_msg}\n\n"
                "Рекомендуется:\n"
                "1. Проверить целостность данных\n"
                "2. Перезагрузить приложение\n"
                "3. Обратиться к разработчику",
            )

    def check_data_availability(self):
        """Проверка доступности всех необходимых данных с автоматическим восстановлением"""
        self.log("🔍 Проверка доступности данных...")

        # Определяем какие данные необходимы
        required_data = {
            "placement_vars": {
                "check": lambda: hasattr(self, "placement_vars")
                and len(self.placement_vars) > 0,
                "restore": self.load_placement_data,
                "description": "Данные о ТП",
            },
            "heatmap_data": {
                "check": lambda: hasattr(self, "heatmap_data")
                and len(self.heatmap_data) > 0
                and len(self.heatmap_data[0]) > 0,
                "restore": self.initialize_heatmap_data,
                "description": "Тепловая карта",
            },
            "ezs_parameters": {
                "check": lambda: hasattr(self, "ezs_parameters")
                and len(self.ezs_parameters) > 0,
                "restore": self.init_cost_databases,
                "description": "Параметры ЭЗС",
            },
            "cost_databases": {
                "check": lambda: hasattr(self, "pipe_costs")
                and hasattr(self, "cable_costs"),
                "restore": self.init_cost_databases,
                "description": "Базы данных стоимости",
            },
        }

        missing_data = []
        restored_data = []

        # Проверяем и автоматически восстанавливаем данные
        for data_name, data_info in required_data.items():
            if not data_info["check"]():
                self.log(f"⚠️ Отсутствуют: {data_info['description']}")
                missing_data.append(data_info["description"])

                # Автоматическое восстановление
                try:
                    self.log(
                        f"🔄 Автоматическое восстановление: {data_info['description']}"
                    )
                    data_info["restore"]()

                    # Проверяем успешность восстановления
                    if data_info["check"]():
                        restored_data.append(data_info["description"])
                        self.log(
                            f"✅ Успешно восстановлены: {data_info['description']}"
                        )
                    else:
                        self.log(
                            f"❌ Не удалось восстановить: {data_info['description']}"
                        )

                except Exception as e:
                    self.log(
                        f"❌ Ошибка восстановления {data_info['description']}: {e}"
                    )

        # Формируем итоговый отчет
        if restored_data:
            self.log(f"✅ Автоматически восстановлены: {', '.join(restored_data)}")

        if missing_data and not restored_data:
            self.log(f"❌ Критические данные отсутствуют: {', '.join(missing_data)}")
            return False

        if not missing_data:
            self.log("✅ Все необходимые данные доступны")

        return True

    def restore_missing_data(self):
        """Автоматическое восстановление отсутствующих данных"""
        self.log("🔄 Попытка автоматического восстановления данных...")

        restored = []

        # Восстановление placement_vars
        if not hasattr(self, "placement_vars") or not self.placement_vars:
            try:
                self.load_placement_data()
                if hasattr(self, "placement_vars") and self.placement_vars:
                    restored.append("placement_vars")
                    self.log("✓ placement_vars восстановлен")
            except Exception as e:
                self.log(f"✗ Ошибка восстановления placement_vars: {e}")

        # Восстановление heatmap_data
        if not hasattr(self, "heatmap_data") or not self.heatmap_data:
            try:
                # Если у вас есть метод инициализации тепловой карты
                if hasattr(self, "initialize_heatmap_data"):
                    self.initialize_heatmap_data()
                else:
                    # Создаем тестовую тепловую карту 15x15
                    self.heatmap_data = [[1.0 for _ in range(15)] for _ in range(15)]

                if hasattr(self, "heatmap_data") and self.heatmap_data:
                    restored.append("heatmap_data")
                    self.log("✓ heatmap_data восстановлен")
            except Exception as e:
                self.log(f"✗ Ошибка восстановления heatmap_data: {e}")

        # Восстановление ezs_parameters
        if not hasattr(self, "ezs_parameters") or not self.ezs_parameters:
            try:
                # Вызываем метод инициализации данных ЭЗС
                if hasattr(self, "init_cost_databases"):
                    self.init_cost_databases()

                if hasattr(self, "ezs_parameters") and self.ezs_parameters:
                    restored.append("ezs_parameters")
                    self.log("✓ ezs_parameters восстановлен")
            except Exception as e:
                self.log(f"✗ Ошибка восстановления ezs_parameters: {e}")

        # Восстановление cost_databases
        if not hasattr(self, "pipe_costs") or not hasattr(self, "cable_costs"):
            try:
                # Инициализация баз данных стоимости
                if hasattr(self, "init_cost_databases"):
                    self.init_cost_databases()
                else:
                    # Базовые значения по умолчанию
                    self.pipe_costs = {50: 180, 63: 220, 75: 280, 90: 340, 110: 420}
                    self.cable_costs = {
                        "ААБл 4×16 мм²": 450,
                        "ААБл 4×25 мм²": 620,
                        "ААБл 4×35 мм²": 850,
                        "ААБл 4×50 мм²": 1100,
                    }

                if hasattr(self, "pipe_costs") and hasattr(self, "cable_costs"):
                    restored.append("cost_databases")
                    self.log("✓ cost_databases восстановлен")
            except Exception as e:
                self.log(f"✗ Ошибка восстановления cost_databases: {e}")

        if restored:
            self.log(f"✅ Успешно восстановлены: {', '.join(restored)}")
            return True
        else:
            self.log("❌ Не удалось восстановить данные автоматически")
            return False

    def check_data_availability(self):
        """Проверка доступности всех необходимых данных"""
        checks = {
            "placement_vars": hasattr(self, "placement_vars")
            and len(self.placement_vars) > 0,
            "heatmap_data": hasattr(self, "heatmap_data")
            and len(self.heatmap_data) > 0,
            "ezs_parameters": hasattr(self, "ezs_parameters")
            and len(self.ezs_parameters) > 0,
            "cost_databases": hasattr(self, "pipe_costs")
            and hasattr(self, "cable_costs"),
        }

        missing_data = [key for key, available in checks.items() if not available]

        if missing_data:
            self.log(f"Отсутствуют данные: {', '.join(missing_data)}")
            return False

        self.log("Все необходимые данные загружены")
        return True

    def restore_missing_data(self):
        """Автоматическое восстановление отсутствующих данных"""
        self.log("Попытка автоматического восстановления данных...")

        restored = []

        if not hasattr(self, "placement_vars") or not self.placement_vars:
            self.load_placement_data()
            if hasattr(self, "placement_vars") and self.placement_vars:
                restored.append("placement_vars")

        if not hasattr(self, "heatmap_data") or not self.heatmap_data:
            self.initialize_heatmap_data()
            if hasattr(self, "heatmap_data") and self.heatmap_data:
                restored.append("heatmap_data")

        if not hasattr(self, "ezs_parameters") or not self.ezs_parameters:
            self.init_cost_databases()  # или ваш метод инициализации данных ЭЗС
            if hasattr(self, "ezs_parameters") and self.ezs_parameters:
                restored.append("ezs_parameters")

        if restored:
            self.log(f"Успешно восстановлены: {', '.join(restored)}")
            return True
        else:
            self.log("Не удалось восстановить данные автоматически")
            return False

    def calculate_required_power(self, session_intensity, min_power_kw):
        self.log(
            f"Расчет требуемой мощности для интенсивности {session_intensity} и мин мощности {min_power_kw}"
        )
        intensity_factors = {1: 0.3, 2: 0.6, 3: 1.0}
        factor = intensity_factors.get(session_intensity, 0.5)
        power = max(min_power_kw * factor, min_power_kw * 0.3)
        self.log(f"Требуемая мощность рассчитана как {power}")
        return power

    def find_best_connection_options(self, required_power_mva):
        """Поиск лучших вариантов подключения"""
        options = []

        for idx, tp_vars in enumerate(self.placement_vars):
            try:
                # Получаем значения из переменных Tkinter
                power = float(tp_vars[4].get())  # power (индекс 4)
                load = float(tp_vars[5].get())  # load (индекс 5)
                free_power = power - load
                distance = float(tp_vars[7].get())  # distance (индекс 7)

                # Проверяем достаточность свободной мощности
                if free_power >= required_power_mva:
                    # Расчет стоимости подключения
                    connection_cost = self.calculate_connection_cost(
                        distance, required_power_mva * 1000
                    )
                    lcoc = self.calculate_lcoc(
                        connection_cost, required_power_mva * 1000, 2
                    )

                    options.append(
                        {
                            "main_tp_index": idx,
                            "additional_tps": [],
                            "total_cost": connection_cost,
                            "lcoc": lcoc,
                        }
                    )

            except Exception as e:
                # Пропускаем ТП с ошибками данных
                continue

        # Сортируем по стоимости (самые дешевые первые)
        options.sort(key=lambda x: x["total_cost"])
        return options

    def find_additional_tps(self, main_tp_index, needed_power_mva):
        self.log(
            f"Поиск дополнительных ТП для мощности {needed_power_mva}, начиная с основного {main_tp_index}"
        )
        additional = []
        remaining = needed_power_mva
        tps = []
        for i, tp_vars in enumerate(self.placement_vars):
            if i == main_tp_index:
                continue
            try:
                power = float(tp_vars[7].get())
                load = float(tp_vars[8].get())
                free_power = power - load
                distance = float(tp_vars[9].get())
            except Exception:
                continue
            if free_power > 0:
                cost_per_power = (
                    self.calculate_connection_cost(distance, needed_power_mva * 1000)
                    / free_power
                )
                tps.append(
                    {"i": i, "free_power": free_power, "cost_per_power": cost_per_power}
                )
        tps.sort(key=lambda x: x["cost_per_power"])
        for tp_info in tps:
            if remaining <= 0:
                break
            use_power = min(tp_info["free_power"], remaining)
            additional.append(tp_info["i"])
            remaining -= use_power
        if remaining > 0:
            return []
        return additional

    def calculate_connection_cost(self, distance, power_kw):
        self.log(
            f"Расчет стоимости подключения на расстоянии {distance}м, мощность {power_kw}кВт"
        )
        base_costs = {
            "cable_per_meter": 1450,
            "pipe_per_meter": 550,
            "earth_works_per_meter": 1200,
            "additional_works": 300000,
        }
        cost = distance * (
            base_costs["cable_per_meter"]
            + base_costs["pipe_per_meter"]
            + base_costs["earth_works_per_meter"]
        )
        cost = cost * (1 + power_kw / 1000 * 0.1) + base_costs["additional_works"]
        self.log(f"Стоимость подключения рассчитана: {cost}")
        return cost

    def calculate_lcoc(self, connection_cost, power_kw, session_intensity):
        self.log(
            f"Расчет LCOC для стоимости {connection_cost}, мощности {power_kw}, интенсивности {session_intensity}"
        )
        project_lifetime = 10
        discount_rate = 0.1
        energy_per_session = 50
        sessions_per_day_map = {1: 5, 2: 15, 3: 30}
        sessions_per_day = sessions_per_day_map.get(session_intensity, 10)
        annual_energy = energy_per_session * sessions_per_day * 365

        electricity_price = 4.5
        annual_electricity_cost = annual_energy * electricity_price
        maintenance_cost = 0.015 * connection_cost
        other_costs = 120000
        annual_opex = annual_electricity_cost + maintenance_cost + other_costs

        pv_capex = connection_cost
        pv_opex = 0
        pv_energy = 0

        for year in range(1, project_lifetime + 1):
            discount_factor = 1 / ((1 + discount_rate) ** year)
            pv_opex += annual_opex * discount_factor
            pv_energy += annual_energy * discount_factor

        lcoc = (pv_capex + pv_opex) / pv_energy if pv_energy > 0 else 0
        self.log(f"Рассчитанный LCOC: {lcoc}")
        return lcoc

    def create_ezs_tab(self, parent):
        """Создание вкладки с параметрами ЭЗС."""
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

        self.ezs_quantity_vars = {}

        # Заголовки таблицы
        headers_frame = ttk.Frame(scrollable_frame)
        headers_frame.grid(row=0, column=0, columnspan=3, sticky="ew", padx=5, pady=5)

        ttk.Label(
            headers_frame, text="Модель станции", width=30, font=("Arial", 9, "bold")
        ).grid(row=0, column=0, padx=5)
        ttk.Label(
            headers_frame, text="Параметры", width=20, font=("Arial", 9, "bold")
        ).grid(row=0, column=1, padx=5)
        ttk.Label(
            headers_frame, text="Количество", width=10, font=("Arial", 9, "bold")
        ).grid(row=0, column=2, padx=5)

        try:
            resp = requests.get("http://127.0.0.1:5000/api/ezs_list")
            resp.raise_for_status()
            data = resp.json()
            self.log(f"Загружено {len(data)} записей ЭЗС")

            for i, ezs in enumerate(data, start=1):
                # Название станции
                ttk.Label(scrollable_frame, text=ezs["name"], width=30).grid(
                    row=i, column=0, padx=5, pady=2, sticky="w"
                )

                # Параметры (тип, мощность)
                params_text = f"{ezs['station_type']}, {ezs['power']} кВт"
                ttk.Label(scrollable_frame, text=params_text, width=20).grid(
                    row=i, column=1, padx=5, pady=2
                )

                # Поле для количества - используем Spinbox
                qty_var = tk.IntVar(value=0)  # Всегда начинаем с 0

                spinbox = ttk.Spinbox(
                    scrollable_frame,
                    from_=0,
                    to=10,
                    textvariable=qty_var,
                    width=5,
                    command=lambda ezs_id=ezs["id"], var=qty_var: self.save_quantity(
                        ezs_id, var.get()
                    ),
                )
                spinbox.grid(row=i, column=2, padx=5, pady=2)

                # Также сохраняем при ручном вводе и нажатии Enter
                def on_enter(event, ezs_id=ezs["id"], var=qty_var):
                    self.save_quantity(ezs_id, var.get())
                    self.update_power_info()  # Обновляем информацию о мощности

                def on_spinbox_change(*args, ezs_id=ezs["id"], var=qty_var):
                    self.save_quantity(ezs_id, var.get())
                    self.update_power_info()  # Обновляем информацию о мощности

                spinbox.bind("<Return>", on_enter)
                spinbox.bind("<FocusOut>", on_enter)
                qty_var.trace(
                    "w", on_spinbox_change
                )  # Отслеживаем изменения переменной

                self.ezs_quantity_vars[ezs["id"]] = qty_var

            # Добавляем информацию о расчетной мощности
            power_frame = ttk.Frame(scrollable_frame)
            power_frame.grid(
                row=len(data) + 1, column=0, columnspan=3, sticky="ew", pady=10
            )

            # Коэффициент одновременности
            ttk.Label(power_frame, text="Коэффициент одновременности:").grid(
                row=0, column=0, sticky="w", padx=5
            )
            self.simult_var = tk.DoubleVar(value=0.8)
            simult_spinbox = ttk.Spinbox(
                power_frame,
                from_=0.1,
                to=1.0,
                increment=0.1,
                textvariable=self.simult_var,
                width=5,
            )
            simult_spinbox.grid(row=0, column=1, padx=5)
            self.simult_var.trace("w", lambda *args: self.update_power_info())

            # Информация о расчетной мощности
            self.power_info_label = ttk.Label(
                power_frame,
                text="Расчетная мощность: 0 кВт (ЭЗС не выбраны)",
                foreground="red",
                font=("Arial", 9, "bold"),
            )
            self.power_info_label.grid(
                row=1, column=0, columnspan=2, sticky="w", padx=5, pady=5
            )

            # Информация о подобранном оборудовании
            self.equipment_info_label = ttk.Label(
                power_frame,
                text="",
                foreground="green",
                font=("Arial", 8),
                wraplength=400,
            )
            self.equipment_info_label.grid(
                row=2, column=0, columnspan=2, sticky="w", padx=5, pady=2
            )

        except Exception as e:
            self.log(f"Ошибка загрузки ЭЗС: {e}")
            error_label = ttk.Label(
                scrollable_frame, text=f"Ошибка загрузки: {e}", foreground="red"
            )
            error_label.grid(row=1, column=0, columnspan=3)

            import tkinter.messagebox as messagebox

            messagebox.showerror("Ошибка", f"Не удалось загрузить данные ЭЗС: {e}")

    def update_power_info(self, *args):
        """Обновление информации о расчетной мощности с проверкой на нулевые значения"""
        try:
            fast_charging_power = 0
            slow_charging_power = 0
            total_stations = 0

            resp = requests.get("http://127.0.0.1:5000/api/ezs_list")
            if resp.status_code == 200:
                ezs_data = resp.json()
                ezs_power_map = {
                    ezs["id"]: {
                        "power": float(ezs.get("power", 0)),
                        "type": ezs.get("station_type", ""),
                        "name": ezs.get("name", ""),
                    }
                    for ezs in ezs_data
                }

                # Суммируем мощность по типам зарядки
                for ezs_id, qty_var in self.ezs_quantity_vars.items():
                    quantity = qty_var.get()
                    total_stations += quantity
                    if quantity > 0 and ezs_id in ezs_power_map:
                        ezs_info = ezs_power_map[ezs_id]
                        power_per_station = ezs_info["power"]
                        station_type = ezs_info["type"]
                        station_name = ezs_info["name"]

                        is_fast_charging = (
                            any(
                                keyword in station_type.lower()
                                for keyword in ["dc", "быстрая", "fast"]
                            )
                            or power_per_station >= 50
                        )

                        if is_fast_charging:
                            fast_charging_power += power_per_station * quantity
                        else:
                            slow_charging_power += power_per_station * quantity

            total_power = fast_charging_power + slow_charging_power
            simultaneity = self.simult_var.get()
            calculated_power = total_power * simultaneity

            # Формируем детализированную информацию
            power_details = []
            if fast_charging_power > 0:
                power_details.append(f"быстрые: {fast_charging_power} кВт")
            if slow_charging_power > 0:
                power_details.append(f"медленные: {slow_charging_power} кВт")

            details_text = (
                " (" + ", ".join(power_details) + ")" if power_details else ""
            )

            if total_stations == 0:
                power_text = "Расчетная мощность: 0 кВт (ЭЗС не выбраны)"
                self.power_info_label.config(text=power_text, foreground="red")
                self.equipment_info_label.config(text="")
            else:
                power_text = f"Расчетная мощность: {total_power} кВт{details_text}"
                if simultaneity < 1.0:
                    power_text += (
                        f" → {calculated_power:.1f} кВт с коэф. {simultaneity}"
                    )

                self.power_info_label.config(text=power_text, foreground="blue")

                # Автоматический подбор кабеля только если есть выбранные ЭЗС
                if total_power > 0:
                    cable_info = self.calculate_cable_parameters(calculated_power)
                    self.equipment_info_label.config(text=cable_info)
                else:
                    self.equipment_info_label.config(text="")

            self.log(
                f"Итоговая мощность: {total_power} кВт, станций: {total_stations} шт."
            )

        except Exception as e:
            self.log(f"Ошибка в update_power_info: {e}")
            self.power_info_label.config(
                text=f"Ошибка расчета мощности: {e}", foreground="red"
            )

    def calculate_cable_parameters(self, power_kw):
        """Автоматический подбор параметров кабеля на основе мощности"""
        # Упрощенная логика подбора кабеля
        if power_kw <= 50:
            return "Рекомендуется: кабель 4×16 мм², труба Ø50 мм"
        elif power_kw <= 100:
            return "Рекомендуется: кабель 4×25 мм², труба Ø63 мм"
        elif power_kw <= 200:
            return "Рекомендуется: кабель 4×50 мм², труба Ø75 мм"
        else:
            return "Рекомендуется: кабель 4×95 мм², труба Ø110 мм"

    def save_quantity(self, ezs_id, quantity):
        """Сохранение количества ЭЗС - временное решение без БД"""
        try:
            # Временное решение: сохраняем только в памяти
            # В реальном приложении нужно добавить колонку quantity в БД
            self.log(f"Установлено количество {quantity} для ЭЗС {ezs_id} (в памяти)")

            # Если нужно временное хранение, можно использовать словарь
            if not hasattr(self, "ezs_quantities_temp"):
                self.ezs_quantities_temp = {}
            self.ezs_quantities_temp[ezs_id] = quantity

        except Exception as e:
            self.log(f"Ошибка при сохранении количества для ЭЗС {ezs_id}: {e}")

    def update_power_info(self, *args):
        """Обновление информации о расчетной мощности"""
        try:
            fast_charging_power = 0
            slow_charging_power = 0

            resp = requests.get("http://127.0.0.1:5000/api/ezs_list")
            if resp.status_code == 200:
                ezs_data = resp.json()
                ezs_power_map = {
                    ezs["id"]: {
                        "power": float(ezs.get("power", 0)),
                        "type": ezs.get("station_type", ""),
                        "name": ezs.get("name", ""),
                    }
                    for ezs in ezs_data
                }

                # Используем значения из переменных, а не из БД
                for ezs_id, qty_var in self.ezs_quantity_vars.items():
                    quantity = qty_var.get()
                    if quantity > 0 and ezs_id in ezs_power_map:
                        ezs_info = ezs_power_map[ezs_id]
                        power_per_station = ezs_info["power"]
                        station_type = ezs_info["type"]
                        station_name = ezs_info["name"]

                        is_fast_charging = (
                            any(
                                keyword in station_type.lower()
                                for keyword in ["dc", "быстрая", "fast"]
                            )
                            or power_per_station >= 50
                        )

                        if is_fast_charging:
                            fast_charging_power += power_per_station * quantity
                            self.log(
                                f"Быстрая зарядка: {station_name} - {quantity} шт × {power_per_station} кВт"
                            )
                        else:
                            slow_charging_power += power_per_station * quantity
                            self.log(
                                f"Медленная зарядка: {station_name} - {quantity} шт × {power_per_station} кВт"
                            )

            total_power = fast_charging_power + slow_charging_power
            simultaneity = self.simult_var.get()
            calculated_power = total_power * simultaneity

            # Формируем детализированную информацию
            power_details = []
            if fast_charging_power > 0:
                power_details.append(f"быстрые: {fast_charging_power} кВт")
            if slow_charging_power > 0:
                power_details.append(f"медленные: {slow_charging_power} кВт")

            details_text = (
                " (" + ", ".join(power_details) + ")" if power_details else ""
            )

            power_text = f"Расчетная мощность: {total_power} кВт{details_text}"
            if simultaneity < 1.0:
                power_text += f" → {calculated_power:.1f} кВт с коэф. {simultaneity}"

            self.power_info_label.config(text=power_text)

            # Автоматический подбор кабеля
            if total_power > 0:
                cable_info = self.calculate_cable_parameters(calculated_power)
                self.equipment_info_label.config(text=cable_info)
            else:
                self.equipment_info_label.config(text="")

        except Exception as e:
            self.log(f"Ошибка в update_power_info: {e}")
            self.power_info_label.config(
                text=f"Ошибка расчета мощности: {e}", foreground="red"
            )

    def create_route_tab(self):
        """Создание вкладки с параметрами трассы как в оригинальном файле"""
        frame = self.route_tab

        # Основные параметры трассы
        main_frame = ttk.LabelFrame(frame, text="Основные параметры трассы")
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
        additional_frame = ttk.LabelFrame(frame, text="Дополнительные параметры")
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
            frame, text="", foreground="green", wraplength=700
        )
        self.equipment_info_label.pack(pady=5)

        # Кнопка расчета сметы
        ttk.Button(
            frame, text="Рассчитать смету", command=self.calculate_estimate
        ).pack(pady=10)

    def init_cost_databases(self):
        try:
            # Пример загрузки данных по операционным расходам из локальной базы SQLite (если используется)
            self.operational_costs = (
                self.get_operational_costs_from_db()
            )  # если есть такой метод

            # Пример загрузки параметров ЭЗС через API
            url = "http://127.0.0.1:5000/api/ezs_parameters"
            response = requests.get(url)
            if response.status_code == 200:
                self.ezs_parameters = response.json()
                self.log(f"Загружено параметров ЭЗС: {len(self.ezs_parameters)}")
            else:
                self.log(
                    f"Ошибка при загрузке параметров ЭЗС: статус {response.status_code}"
                )

            # Аналогично для других данных, например, кабелей, труб и др.
            cables_url = "http://127.0.0.1:5000/api/cables"
            resp_cables = requests.get(cables_url)
            if resp_cables.status_code == 200:
                self.cable_data = resp_cables.json()
                self.log(f"Загружено данных по кабелям: {len(self.cable_data)}")
            else:
                self.log(
                    f"Ошибка при загрузке данных по кабелям: статус {resp_cables.status_code}"
                )

            # Можно добавить инициализацию других нужных данных

            self.log("Инициализация баз данных стоимости через API выполнена успешно.")

        except Exception as e:
            self.log(f"Ошибка инициализации баз данных стоимости: {e}")

    def save_route_params(self):
        """Сохранение параметров трассы в памяти"""
        try:
            # Сохраняем параметры в памяти
            self.route_params = {
                "total_length": self.length_var.get(),
                "hdd_length": self.hdd_length_var.get(),
                "laying_method": self.laying_method_var.get(),
                "historical_center": self.historical_var.get(),
                "servitudes_count": self.servitudes_var.get(),
                "restoration_area": self.restoration_var.get(),
            }

            # Логируем сохраненные параметры
            params_display = {
                "Общая длина кабельной трассы": f"{self.route_params['total_length']} м",
                "Длина ГНБ": f"{self.route_params['hdd_length']} м",
                "Способ прокладки": self.route_params["laying_method"],
                "Исторический центр": (
                    "Да" if self.route_params["historical_center"] else "Нет"
                ),
                "Количество сервитутов": self.route_params["servitudes_count"],
                "Площадь восстановления": f"{self.route_params['restoration_area']} м²",
            }

            self.log("Параметры трассы сохранены в памяти:")
            for param, value in params_display.items():
                self.log(f"  {param}: {value}")

            messagebox.showinfo(
                "Сохранено", "Параметры трассы успешно сохранены в памяти."
            )

        except Exception as e:
            self.log(f"Ошибка при сохранении параметров трассы: {e}")
            messagebox.showerror(
                "Ошибка", f"Не удалось сохранить параметры трассы: {e}"
            )

    def create_operational_tab(self):
        frame = self.operational_tab

        columns = (
            "id",
            "electricity",
            "amortization",
            "maintenance",
            "station_id",
            "rent",
        )
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col.capitalize())
            tree.column(col, anchor=tk.CENTER)
        tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        try:
            conn = sqlite3.connect("sourcedb.db")
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, electricity, amortization, maintenance, station_id, rent
                FROM ezs_calculator_operationalcosts
            """
            )
            rows = cursor.fetchall()
            conn.close()

            for row in rows:
                tree.insert("", tk.END, values=row)
            self.log(f"Загружено {len(rows)} записей операционных расходов")
        except Exception as e:
            self.log(f"Ошибка загрузки операционных расходов: {e}")
            messagebox.showerror(
                "Ошибка", f"Не удалось загрузить операционные расходы: {e}"
            )

    def create_heatmap_tab(self):
        # Используем готовый фрейм для вкладки тепловой карты
        tab = self.heatmap_tab

        # Создаем заголовки столбцов от 1 до 15
        columns = [str(i) for i in range(1, 16)]

        # Создаем виджет Treeview с 15 колонками
        self.heatmaptree = ttk.Treeview(
            tab, columns=columns, show="headings", height=15
        )
        for col in columns:
            self.heatmaptree.heading(col, text=col)
            self.heatmaptree.column(col, width=40, anchor=tk.CENTER)

        self.heatmaptree.pack(fill=tk.BOTH, expand=True)

        # После инициализации элементов UI вызываем загрузку данных для тепловой карты
        self.load_heatmap()

    def load_heatmap(self):
        self.log("Начинаем загрузку тепловой карты")
        try:
            resp = requests.get("http://127.0.0.1:5000/heatmap", timeout=5)
            resp.raise_for_status()
            data = resp.json()
            self.log(f"Получены данные тепловой карты (первые 5 элементов): {data[:5]}")

            # Обработка формата данных
            if isinstance(data, list) and len(data) >= 225:
                if isinstance(data[0], dict) and "intensity" in data[0]:
                    intensities = [float(item["intensity"]) for item in data]
                else:
                    intensities = [float(val) for val in data]
            else:
                self.log(
                    "Данные тепловой карты не удовлетворяют требованиям (мало элементов)"
                )
                intensities = [0.0] * 225

            self.heatmap_data = []
            for i in range(15):
                row = intensities[i * 15 : (i + 1) * 15]
                self.heatmap_data.append(row)

            self.heatmaptree.delete(*self.heatmaptree.get_children())
            for idx, row in enumerate(self.heatmap_data):
                formatted_row = [f"{val:.1f}" for val in row]
                self.heatmaptree.insert(
                    "", "end", values=[str(idx + 1)] + formatted_row
                )

            self.log("Тепловая карта успешно загружена и отображена")
        except Exception as e:
            self.log(f"Ошибка загрузки тепловой карты: {e}")
            messagebox.showerror("Ошибка", f"Ошибка загрузки тепловой карты:\n{e}")

    def create_placement_tab(self):
        frame = self.placement_tab
        container = tk.Frame(frame)
        container.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        self.placement_vars = []
        # Включаем поле distance
        columns = [
            "num",
            "row",
            "column",
            "name",
            "address",
            "power",
            "load",
            "distance",
            "voltage_class",
        ]

        self.placement_tree = ttk.Treeview(container, columns=columns, show="headings")

        vsb = ttk.Scrollbar(
            container, orient="vertical", command=self.placement_tree.yview
        )
        hsb = ttk.Scrollbar(
            container, orient="horizontal", command=self.placement_tree.xview
        )
        self.placement_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.placement_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.placement_tree.heading("num", text="#")
        self.placement_tree.column("num", width=30, anchor=tk.CENTER)

        for col in columns[1:]:
            self.placement_tree.heading(col, text=col)
            self.placement_tree.column(col, width=100, anchor=tk.W)

        self.load_placement_data()

    def load_placement_data(self):
        """Загрузка данных о размещении ТП из базы данных"""
        self.placement_vars = []
        self.tp_placement_data = []  # 🔧 ДОБАВЛЯЕМ СОЗДАНИЕ tp_placement_data

        try:
            conn = sqlite3.connect("sourcedb.db")
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT row, column, name, address, power, load, distance, voltage_class
                FROM ezs_calculator_tpplacement
            """
            )

            rows = cursor.fetchall()
            conn.close()
        except Exception as e:
            self.log(f"Ошибка загрузки данных о подстанциях: {e}")
            return

        # Очистка Treeview перед загрузкой
        self.placement_tree.delete(*self.placement_tree.get_children())

        for idx, (
            row_val,
            col_val,
            name,
            address,
            power,
            load,
            distance,
            voltage_class,
        ) in enumerate(rows):
            # 🔧 ИСПРАВЛЕНИЕ: заменяем нулевые мощности на тестовые значения
            power_val = float(power) if power and float(power) > 0 else 1.0
            load_val = float(load) if load and float(load) > 0 else 0.3
            free_power_val = power_val - load_val
            distance_val = float(distance) if distance else 100.0

            power_var = tk.DoubleVar(value=power_val)
            load_var = tk.DoubleVar(value=load_val)
            free_power_var = tk.DoubleVar(value=free_power_val)
            distance_var = tk.DoubleVar(value=distance_val)

            # 🔧 СОЗДАЕМ placement_vars (для интерфейса)
            self.placement_vars.append(
                [
                    row_val,
                    col_val,
                    name,
                    address,
                    power_var,
                    load_var,
                    free_power_var,
                    distance_var,
                    voltage_class,
                ]
            )

            # 🔧 СОЗДАЕМ tp_placement_data (для расчетов в generate_ezs_registry)
            tp_record = [
                int(row_val) if str(row_val).isdigit() else 0,
                int(col_val) if str(col_val).isdigit() else 0,
                name,
                "Неизвестный",  # район
                "СПб",  # регион
                address,
                voltage_class,
                float(power_val),
                float(load_val),
                float(distance_val),
            ]
            self.tp_placement_data.append(tp_record)

            self.placement_tree.insert(
                "",
                tk.END,
                values=(
                    idx + 1,
                    row_val,
                    col_val,
                    name,
                    address,
                    f"{power_var.get():.2f}",
                    f"{load_var.get():.2f}",
                    f"{free_power_var.get():.2f}",
                    f"{distance_var.get():.0f}",
                    voltage_class,
                ),
            )

        self.log(
            f"Загружено {len(self.placement_vars)} ТП, создано tp_placement_data: {len(self.tp_placement_data)} записей"
        )

    def calculate_estimate(self):
        """Расчет полной сметы подключения ЭЗС с проверкой на нулевые значения ЭЗС"""
        try:
            # Получаем данные о выбранных ЭЗС
            selected_ezs = self.get_selected_ezs_data()

            # Проверяем, есть ли выбранные ЭЗС
            if not selected_ezs:
                messagebox.showwarning(
                    "Предупреждение",
                    "Не выбрано ни одной зарядной станции. "
                    "Пожалуйста, укажите количество ЭЗС на вкладке 'Параметры ЭЗС'.",
                )
                return

            # Собираем параметры трассы
            route_params = {
                "total_length": self.length_var.get(),
                "hdd_length": self.hdd_length_var.get(),
                "laying_method": self.laying_method_var.get(),
                "historical_center": self.historical_var.get(),
                "servitudes_count": self.servitudes_var.get(),
                "restoration_area": self.restoration_var.get(),
            }

            # Получаем операционные расходы из БД
            operational_costs = self.get_operational_costs_from_db()

            # Получаем данные о кабелях из БД
            cable_data = self.get_cable_data_from_db()

            # ИСПРАВЛЕНО: правильное название метода
            estimate_result = self.calculate_complete_estimate_detailed(
                route_params, selected_ezs, operational_costs, cable_data
            )

            # Отладочная информация
            self.debug_estimate_sections(estimate_result)

            # Выводим результаты в формате как в deepseek_python_20251021_7d73a2-20
            self.show_detailed_estimate(estimate_result)

            self.log("Расчет сметы завершен успешно")

        except Exception as e:
            self.log(f"Ошибка при расчете сметы: {e}")
            messagebox.showerror("Ошибка", f"Не удалось рассчитать смету: {e}")

    def get_cable_data_from_db(self):
        """Получение данных о кабелях из базы данных"""
        cable_data = {}
        try:
            conn = sqlite3.connect("sourcedb.db")
            cursor = conn.cursor()

            # Получаем данные о сечениях кабелей
            cursor.execute(
                """
                SELECT cable_type, section, max_power, min_pipe_diameter, current_carrying_capacity
                FROM ezs_calculator_cablesection
            """
            )
            cable_sections = cursor.fetchall()

            # Получаем параметры кабелей
            cursor.execute(
                """
                SELECT name, parameters FROM ezs_calculator_estimateparameters 
                WHERE category = 'cable'
            """
            )
            cable_params = cursor.fetchall()

            conn.close()

            # Формируем структуру данных для кабелей
            for (
                cable_type,
                section,
                max_power,
                pipe_diameter,
                current_capacity,
            ) in cable_sections:
                if cable_type not in cable_data:
                    cable_data[cable_type] = {}
                cable_data[cable_type][section] = {
                    "max_power": float(max_power) if max_power else 0,
                    "pipe_diameter": int(pipe_diameter) if pipe_diameter else 110,
                    "current_capacity": (
                        float(current_capacity) if current_capacity else 0
                    ),
                }

            # Добавляем стоимость из параметров
            for name, params_json in cable_params:
                try:
                    params = json.loads(params_json)
                    if "sections" in params:
                        for section, section_data in params["sections"].items():
                            # Приводим сечения к единому формату
                            section_normalized = section.replace("×", "x").replace(
                                " ", ""
                            )
                            for cable_type in cable_data:
                                if section_normalized in cable_data[cable_type]:
                                    cable_data[cable_type][section_normalized][
                                        "cost_per_meter"
                                    ] = section_data.get("cost_per_meter", 1000)
                except json.JSONDecodeError:
                    continue

            self.log(f"Загружено данных о {len(cable_data)} типах кабелей")

        except Exception as e:
            self.log(f"Ошибка при получении данных кабелей: {e}")

        return cable_data

    def load_heatmap(self):
        # Очищаем текущие элементы тепловой карты в Treeview
        for item in self.heatmaptree.get_children():
            self.heatmaptree.delete(item)

        try:
            resp = requests.get("http://127.0.0.1:5000/heatmap", timeout=5)
            resp.raise_for_status()
            data = resp.json()

            if isinstance(data[0], dict) and "intensity" in data[0]:
                intensity_values = [item["intensity"] for item in data]
            else:
                intensity_values = data

            # Расширяем до 225 значений (15x15), если необходимо
            if len(intensity_values) < 225:
                intensity_values.extend([0.0] * (225 - len(intensity_values)))

            self.heatmap_data = []
            for i in range(15):
                row_values = intensity_values[i * 15 : (i + 1) * 15]
                self.heatmap_data.append(row_values)
                row_formatted = [f"{v:.1f}" for v in row_values]
                self.heatmaptree.insert("", tk.END, values=[str(i + 1)] + row_formatted)

            self.log("Тепловая карта загружена успешно")
        except Exception as e:
            self.log(f"Ошибка при загрузке тепловой карты: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить тепловую карту: {e}")

    def calculate_cable_costs_detailed(self, route_params, selected_cable):
        """Расчет стоимости кабельной продукции для ТАБЛИЦЫ 2"""
        # Если нет выбранных ЭЗС, возвращаем нулевую стоимость
        selected_ezs = self.get_selected_ezs_data()  # Получаем ЭЗС внутри метода
        if not selected_ezs:
            return {"total": 0, "details": []}

        # Учитываем, что к каждой ЭЗС нужен отдельный кабель от точки подключения
        base_length = route_params["total_length"]
        # Добавляем длину для подводки к каждой станции (примерно 10-20 м на станцию)
        total_stations = sum(ezs["quantity"] for ezs in selected_ezs)
        additional_length = total_stations * 15  # 15 м на станцию
        total_cable_length = base_length + additional_length

        cost_per_meter = selected_cable.get("cost_per_meter", 1450)
        historical_coefficient = 1.3 if route_params["historical_center"] else 1.0

        total_cost = total_cable_length * cost_per_meter * historical_coefficient

        details = [
            {
                "name": f"Кабель {selected_cable['cable_type']} {selected_cable['cable_section']}",
                "quantity": total_cable_length,
                "unit_cost": cost_per_meter * historical_coefficient,
                "total_cost": total_cost,
                "source": "Приказ Минэнерго №131, Прил.2, Табл.2.1",
                "type": "cable",
            }
        ]

        return {"total": total_cost, "details": details}

    def select_cable_by_power(self, power_kw, cable_data):
        """Подбор кабеля по мощности на основе данных из БД"""
        selected_cable = {
            "cable_type": "ААБл",
            "cable_section": "4x95 мм²",
            "pipe_diameter": 110,
        }

        try:
            # Ищем подходящий кабель в данных
            for cable_type, sections in cable_data.items():
                for section, params in sections.items():
                    max_power = params.get("max_power", 0)
                    if max_power >= power_kw:
                        selected_cable = {
                            "cable_type": cable_type,
                            "cable_section": section,
                            "pipe_diameter": params.get("pipe_diameter", 110),
                            "cost_per_meter": params.get("cost_per_meter", 1450),
                        }
                        return selected_cable

            # Если не нашли, берем максимальный доступный
            for cable_type, sections in cable_data.items():
                for section, params in sections.items():
                    selected_cable = {
                        "cable_type": cable_type,
                        "cable_section": section,
                        "pipe_diameter": params.get("pipe_diameter", 110),
                        "cost_per_meter": params.get("cost_per_meter", 1450),
                    }

        except Exception as e:
            self.log(f"Ошибка при подборе кабеля: {e}")

        return selected_cable

    def calculate_ezs_costs_detailed(self, selected_ezs):
        """Расчет стоимости ЭЗС для ТАБЛИЦЫ 1"""
        total_cost = 0
        details = []

        for ezs in selected_ezs:
            cost = ezs["unit_cost"] * ezs["quantity"]
            total_cost += cost
            details.append(
                {
                    "name": ezs["name"],
                    "quantity": ezs["quantity"],
                    "unit_cost": ezs["unit_cost"],
                    "total_cost": cost,
                    "type": "equipment",
                    "source": "Рыночные данные",
                }
            )

        return {"total": total_cost, "details": details}

    def calculate_cable_costs_detailed(self, route_params, selected_cable):
        """Расчет стоимости кабельной продукции для ТАБЛИЦЫ 2 - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
        # Учитываем, что к каждой ЭЗС нужен отдельный кабель от точки подключения
        # Для 6 станций берем общую длину + дополнительные подводки
        base_length = route_params["total_length"]
        # Добавляем длину для подводки к каждой станции (примерно 10-20 м на станцию)
        additional_length = len(self.get_selected_ezs_data()) * 15  # 15 м на станцию
        total_cable_length = base_length + additional_length

        cost_per_meter = selected_cable.get("cost_per_meter", 1450)
        historical_coefficient = 1.3 if route_params["historical_center"] else 1.0

        total_cost = total_cable_length * cost_per_meter * historical_coefficient

        details = [
            {
                "name": f"Кабель {selected_cable['cable_type']} {selected_cable['cable_section']}",
                "quantity": total_cable_length,
                "unit_cost": cost_per_meter * historical_coefficient,
                "total_cost": total_cost,
                "source": "Приказ Минэнерго №131, Прил.2, Табл.2.1",
                "type": "cable",
            }
        ]

        return {"total": total_cost, "details": details}

    def calculate_pipe_costs_detailed(self, route_params, selected_cable):
        """Расчет стоимости труб для ТАБЛИЦЫ 3"""
        # Если нет выбранных ЭЗС, возвращаем нулевую стоимость
        selected_ezs = self.get_selected_ezs_data()  # Получаем ЭЗС внутри метода
        if not selected_ezs:
            return {"total": 0, "details": []}

        total_length = route_params["total_length"]
        pipe_diameter = selected_cable["pipe_diameter"]

        # Базовая стоимость труб в зависимости от диаметра
        pipe_costs = {110: 450, 125: 550, 140: 680, 160: 820}
        base_cost_per_meter = pipe_costs.get(pipe_diameter, 550)
        historical_coefficient = 1.15 if route_params["historical_center"] else 1.0

        total_cost = total_length * base_cost_per_meter * historical_coefficient

        details = [
            {
                "name": f"Труба ПНД {pipe_diameter} мм",
                "quantity": total_length,
                "unit_cost": base_cost_per_meter * historical_coefficient,
                "total_cost": total_cost,
                "source": "Приказ Минэнерго №131, Прил.2, Табл.2.3",
                "type": "pipe",
            }
        ]

        return {"total": total_cost, "details": details}

    def calculate_earth_works_costs_detailed(self, route_params):
        """Расчет стоимости земляных работ для ТАБЛИЦА 4 с данными из БД"""
        # Если нет выбранных ЭЗС, возвращаем нулевую стоимость
        selected_ezs = self.get_selected_ezs_data()
        if not selected_ezs:
            return {"total": 0, "details": []}

        total_cost = 0
        details = []
        historical_center = route_params["historical_center"]
        total_length = route_params["total_length"]
        hdd_length = route_params["hdd_length"]
        trench_length = total_length - hdd_length
        restoration_area = route_params["restoration_area"]

        try:
            conn = sqlite3.connect("sourcedb.db")
            cursor = conn.cursor()

            # Получаем данные земляных работ из БД
            cursor.execute(
                """
                SELECT name, unit, cost, work_type 
                FROM ezs_calculator_unc131 
                WHERE work_type = 'earth_works'
            """
            )
            earth_works_db = cursor.fetchall()

            conn.close()

            # Создаем словарь для быстрого доступа
            earth_works_dict = {work[0]: work for work in earth_works_db}

            # ГНБ
            if hdd_length > 0:
                base_cost_per_m = 2500  # Базовая стоимость если нет в БД
                if "Горизонтально-направленное бурение" in earth_works_dict:
                    work_data = earth_works_dict["Горизонтально-направленное бурение"]
                    base_cost_per_m = float(work_data[2]) if work_data[2] else 2500

                cost_per_m = base_cost_per_m * (1.4 if historical_center else 1.0)
                total_hdd_cost = cost_per_m * hdd_length
                total_cost += total_hdd_cost

                details.append(
                    {
                        "name": "Горизонтально-направленное бурение (ГНБ)",
                        "quantity": hdd_length,
                        "unit_cost": cost_per_m,
                        "total_cost": total_hdd_cost,
                        "source": "Приказ Минэнерго №131, Прил.1, Табл.3.5",
                        "type": "earth_works",
                    }
                )

            # Траншея
            if trench_length > 0:
                base_cost_per_m = 1200  # Базовая стоимость если нет в БД
                if "Разработка траншеи" in earth_works_dict:
                    work_data = earth_works_dict["Разработка траншеи"]
                    base_cost_per_m = float(work_data[2]) if work_data[2] else 1200

                cost_per_m = base_cost_per_m * (1.3 if historical_center else 1.0)
                total_trench_cost = cost_per_m * trench_length
                total_cost += total_trench_cost

                details.append(
                    {
                        "name": "Разработка траншеи",
                        "quantity": trench_length,
                        "unit_cost": cost_per_m,
                        "total_cost": total_trench_cost,
                        "source": "Приказ Минэнерго №131, Прил.1, Табл.3.2",
                        "type": "earth_works",
                    }
                )

            # Восстановление покрытия
            if restoration_area > 0:
                base_cost_per_m2 = 3500  # Базовая стоимость если нет в БД
                if "Восстановление покрытия" in earth_works_dict:
                    work_data = earth_works_dict["Восстановление покрытия"]
                    base_cost_per_m2 = float(work_data[2]) if work_data[2] else 3500

                cost_per_m2 = base_cost_per_m2 * (1.5 if historical_center else 1.0)
                total_restoration_cost = cost_per_m2 * restoration_area
                total_cost += total_restoration_cost

                details.append(
                    {
                        "name": "Восстановление покрытия",
                        "quantity": restoration_area,
                        "unit_cost": cost_per_m2,
                        "total_cost": total_restoration_cost,
                        "source": "Приказ Минэнерго №131, Прил.1, Разд.2",
                        "type": "earth_works",
                    }
                )

            self.log(f"Загружено {len(earth_works_db)} позиций земляных работ из БД")

        except Exception as e:
            self.log(f"Ошибка загрузки данных земляных работ из БД: {e}")
            # Резервный расчет при ошибке БД
            # ... (оставить предыдущую логику как резервную)

        return {"total": total_cost, "details": details}

    def calculate_additional_costs_detailed(self, route_params):
        """Расчет дополнительных затрат для ТАБЛИЦЫ 5 с данными из БД"""
        # Если нет выбранных ЭЗС, возвращаем нулевую стоимость
        selected_ezs = self.get_selected_ezs_data()
        if not selected_ezs:
            return {"total": 0, "details": []}

        total_cost = 0
        details = []
        historical_center = route_params["historical_center"]
        total_length = route_params["total_length"]
        servitudes_count = route_params["servitudes_count"]

        try:
            conn = sqlite3.connect("sourcedb.db")
            cursor = conn.cursor()

            # Получаем данные из таблицы ezs_calculator_unc131
            cursor.execute(
                """
                SELECT name, unit, cost, work_type 
                FROM ezs_calculator_unc131 
                WHERE work_type IN ('servitude', 'design', 'installation', 'commissioning')
            """
            )
            db_works = cursor.fetchall()

            # Получаем данные из таблицы ezs_calculator_estimateparameters для труб
            cursor.execute(
                """
                SELECT name, parameters 
                FROM ezs_calculator_estimateparameters 
                WHERE category = 'pipe'
            """
            )
            pipe_params = cursor.fetchall()

            conn.close()

            # Создаем словарь для быстрого доступа к данным из БД
            db_works_dict = {work[0]: work for work in db_works}

            # Базовые данные с приоритетом на данные из БД
            additional_works = []

            # 1. Оформление сервитута - из БД
            if "Оформление сервитута" in db_works_dict:
                work_data = db_works_dict["Оформление сервитута"]
                additional_works.append(
                    {
                        "name": "Оформление сервитута",
                        "quantity": servitudes_count,
                        "unit_type": work_data[1] if work_data[1] else "шт.",
                        "base_cost": float(work_data[2]) if work_data[2] else 150000,
                        "coefficient": 1.5 if historical_center else 1.0,
                        "source": "Приказ Минэнерго №131, Прил.1, Разд.8",
                        "type": "per_unit",
                    }
                )
            else:
                # Резервные данные если нет в БД
                additional_works.append(
                    {
                        "name": "Оформление сервитута",
                        "quantity": servitudes_count,
                        "unit_type": "шт.",
                        "base_cost": 150000,
                        "coefficient": 1.5 if historical_center else 1.0,
                        "source": "Приказ Минэнерго №131, Прил.1, Разд.8",
                        "type": "per_unit",
                    }
                )

            # 2. Проектные работы - из БД
            if "Проектные работы" in db_works_dict:
                work_data = db_works_dict["Проектные работы"]
                additional_works.append(
                    {
                        "name": "Проектные работы",
                        "quantity": 1,
                        "unit_type": work_data[1] if work_data[1] else "компл.",
                        "base_cost": float(work_data[2]) if work_data[2] else 300000,
                        "coefficient": 1.3 if historical_center else 1.0,
                        "source": "Приказ Минэнерго №131, Прил.1, Разд.9",
                        "type": "fixed",
                    }
                )
            else:
                additional_works.append(
                    {
                        "name": "Проектные работы",
                        "quantity": 1,
                        "unit_type": "компл.",
                        "base_cost": 300000,
                        "coefficient": 1.3 if historical_center else 1.0,
                        "source": "Приказ Минэнерго №131, Прил.1, Разд.9",
                        "type": "fixed",
                    }
                )

            # 3. Монтажные работы - из БД
            if "Монтажные работы" in db_works_dict:
                work_data = db_works_dict["Монтажные работы"]
                additional_works.append(
                    {
                        "name": "Монтажные работы",
                        "quantity": total_length,
                        "unit_type": work_data[1] if work_data[1] else "м",
                        "cost_per_m": float(work_data[2]) if work_data[2] else 800,
                        "coefficient": 1.25 if historical_center else 1.0,
                        "source": "Приказ Минэнерго №131, Прил.1, Разд.3",
                        "type": "per_meter",
                    }
                )
            else:
                additional_works.append(
                    {
                        "name": "Монтажные работы",
                        "quantity": total_length,
                        "unit_type": "м",
                        "cost_per_m": 800,
                        "coefficient": 1.25 if historical_center else 1.0,
                        "source": "Приказ Минэнерго №131, Прил.1, Разд.3",
                        "type": "per_meter",
                    }
                )

            # 4. Пусконаладочные работы - из БД
            if "Пусконаладочные работы" in db_works_dict:
                work_data = db_works_dict["Пусконаладочные работы"]
                additional_works.append(
                    {
                        "name": "Пусконаладочные работы",
                        "quantity": 1,
                        "unit_type": work_data[1] if work_data[1] else "компл.",
                        "base_cost": float(work_data[2]) if work_data[2] else 150000,
                        "coefficient": 1.2 if historical_center else 1.0,
                        "source": "Приказ Минэнерго №131, Прил.1, Разд.6",
                        "type": "fixed",
                    }
                )
            else:
                additional_works.append(
                    {
                        "name": "Пусконаладочные работы",
                        "quantity": 1,
                        "unit_type": "компл.",
                        "base_cost": 150000,
                        "coefficient": 1.2 if historical_center else 1.0,
                        "source": "Приказ Минэнерго №131, Прил.1, Разд.6",
                        "type": "fixed",
                    }
                )

            # 5. Дополнительно: Земляные работы из БД если есть
            earth_works_in_db = [work for work in db_works if work[3] == "earth_works"]
            for work in earth_works_in_db:
                if work[0] not in [
                    "Разработка траншеи",
                    "Обратная засыпка",
                    "Вывоз грунта",
                ]:  # Эти уже учтены в другом разделе
                    additional_works.append(
                        {
                            "name": work[0],
                            "quantity": 1,
                            "unit_type": work[1] if work[1] else "ед.",
                            "base_cost": float(work[2]) if work[2] else 0,
                            "coefficient": 1.2 if historical_center else 1.0,
                            "source": "Приказ Минэнерго №131",
                            "type": "fixed",
                        }
                    )

            self.log(
                f"Загружено {len(additional_works)} позиций дополнительных работ из БД"
            )

        except Exception as e:
            self.log(f"Ошибка загрузки данных из БД для дополнительных работ: {e}")
            # Резервные данные при ошибке БД
            additional_works = [
                {
                    "name": "Оформление сервитута",
                    "quantity": servitudes_count,
                    "unit_type": "шт.",
                    "base_cost": 150000,
                    "coefficient": 1.5 if historical_center else 1.0,
                    "source": "Приказ Минэнерго №131, Прил.1, Разд.8",
                    "type": "per_unit",
                },
                {
                    "name": "Проектные работы",
                    "quantity": 1,
                    "unit_type": "компл.",
                    "base_cost": 300000,
                    "coefficient": 1.3 if historical_center else 1.0,
                    "source": "Приказ Минэнерго №131, Прил.1, Разд.9",
                    "type": "fixed",
                },
                {
                    "name": "Монтажные работы",
                    "quantity": total_length,
                    "unit_type": "м",
                    "cost_per_m": 800,
                    "coefficient": 1.25 if historical_center else 1.0,
                    "source": "Приказ Минэнерго №131, Прил.1, Разд.3",
                    "type": "per_meter",
                },
                {
                    "name": "Пусконаладочные работы",
                    "quantity": 1,
                    "unit_type": "компл.",
                    "base_cost": 150000,
                    "coefficient": 1.2 if historical_center else 1.0,
                    "source": "Приказ Минэнерго №131, Прил.1, Разд.6",
                    "type": "fixed",
                },
            ]

        # Расчет стоимости
        for work in additional_works:
            if work["type"] == "per_meter":
                cost = work["quantity"] * work["cost_per_m"] * work["coefficient"]
                details.append(
                    {
                        "name": work["name"],
                        "quantity": work["quantity"],
                        "unit_cost": work["cost_per_m"] * work["coefficient"],
                        "total_cost": cost,
                        "source": work["source"],
                        "type": "additional",
                    }
                )
                total_cost += cost
            elif work["type"] == "per_unit":
                cost = work["quantity"] * work["base_cost"] * work["coefficient"]
                details.append(
                    {
                        "name": work["name"],
                        "quantity": work["quantity"],
                        "unit_cost": work["base_cost"] * work["coefficient"],
                        "total_cost": cost,
                        "source": work["source"],
                        "type": "additional",
                    }
                )
                total_cost += cost
            else:  # fixed
                cost = work["base_cost"] * work["coefficient"]
                details.append(
                    {
                        "name": work["name"],
                        "quantity": work["quantity"],
                        "unit_cost": cost,
                        "total_cost": cost,
                        "source": work["source"],
                        "type": "additional",
                    }
                )
                total_cost += cost

        return {"total": total_cost, "details": details}

    def calculate_operational_costs_detailed(self, selected_ezs, operational_costs):
        """Расчет операционных расходов для ТАБЛИЦЫ 6"""
        monthly_costs = []
        monthly_total = 0

        for ezs in selected_ezs:
            station_id = ezs["id"]
            quantity = ezs["quantity"]

            if station_id in operational_costs:
                cost_data = operational_costs[station_id]
                electricity = cost_data["electricity"] * quantity
                amortization = cost_data["amortization"] * quantity
                maintenance = cost_data["maintenance"] * quantity
                rent = cost_data["rent"] * quantity
                total_per_station = electricity + amortization + maintenance + rent
                total_monthly = total_per_station

                monthly_costs.append(
                    {
                        "name": ezs["name"],
                        "quantity": quantity,
                        "electricity": electricity,
                        "amortization": amortization,
                        "maintenance": maintenance,
                        "rent": rent,
                        "total_per_unit": (
                            total_per_station / quantity if quantity > 0 else 0
                        ),
                        "total_monthly": total_monthly,
                    }
                )

                monthly_total += total_monthly

        return {
            "monthly_details": monthly_costs,
            "monthly_total": monthly_total,
            "annual_total": monthly_total * 12,
        }

    def show_detailed_estimate(self, estimate_result):
        """Отображение детализированной сметы в формате как в deepseek_python_20251021_7d73a2-20"""
        # Создаем новое окно для результатов
        result_window = tk.Toplevel(self.root)
        result_window.title("Детализированная смета технологического присоединения ЭЗС")
        result_window.geometry("1200x800")

        # Создаем текстовое поле с прокруткой
        text_frame = ttk.Frame(result_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        text_scroll = ttk.Scrollbar(text_frame)
        text_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        result_text = tk.Text(
            text_frame,
            yscrollcommand=text_scroll.set,
            wrap=tk.WORD,
            font=("Courier New", 9),
        )
        result_text.pack(fill=tk.BOTH, expand=True)

        text_scroll.config(command=result_text.yview)

        # Формируем вывод сметы
        output = self.format_detailed_estimate(estimate_result)

        # Вставляем вывод в текстовое поле
        result_text.insert(tk.END, output)
        result_text.config(state=tk.DISABLED)

        # Кнопки
        button_frame = ttk.Frame(result_window)
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(button_frame, text="Закрыть", command=result_window.destroy).pack(
            side=tk.RIGHT
        )

        ttk.Button(
            button_frame,
            text="Сохранить в файл",
            command=lambda: self.save_estimate_to_file(output),
        ).pack(side=tk.RIGHT, padx=5)

    def save_estimate_to_file(self, content):
        """Сохранение сметы в файл"""
        from tkinter import filedialog

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")],
            title="Сохранить смету",
        )

        if filename:
            try:
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(content)
                messagebox.showinfo("Успех", "Смета успешно сохранена")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {str(e)}")

    def debug_estimate_sections(self, estimate_result):
        """Отладочная функция для проверки данных сметы"""
        self.log("=== ОТЛАДОЧНАЯ ИНФОРМАЦИЯ ===")
        self.log(f"Количество разделов: {len(estimate_result['sections'])}")

        for section_name, section_data in estimate_result["sections"].items():
            print(f"\n--- {section_name} ---")
            print(f"Общая стоимость: {section_data['total']:,.0f} руб.")
            print(f"Количество позиций: {len(section_data['details'])}")

            for i, detail in enumerate(section_data["details"], 1):
                print(
                    f"  {i}. {detail['name']}: {detail['quantity']} x {detail['unit_cost']:,.0f} = {detail['total_cost']:,.0f} руб."
                )

        # Проверяем операционные расходы
        if estimate_result["operational_costs"]["monthly_details"]:
            print(f"\n--- Операционные расходы ---")
            print(
                f"Месячные: {estimate_result['operational_costs']['monthly_total']:,.0f} руб."
            )
            print(
                f"Годовые: {estimate_result['operational_costs']['annual_total']:,.0f} руб."
            )

    def format_detailed_estimate(self, estimate):
        """Форматирование детализированной сметы - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
        table_width = 120
        output = []

        # Заголовок (остается без изменений)
        output.append("=" * table_width)
        output.append("ДЕТАЛИЗИРОВАННАЯ СМЕТА ТЕХНОЛОГИЧЕСКОГО ПРИСОЕДИНЕНИЯ ЭЗС")
        output.append("=" * table_width)
        output.append(f"Проект: {estimate['project_info']['project_name']}")
        output.append(f"Местоположение: {estimate['project_info']['location']}")
        output.append(f"Дата расчета: {estimate['project_info']['calculation_date']}")
        output.append("-" * table_width)

        # Информация о трассе
        route_info = estimate["route_info"]
        output.append("ПАРАМЕТРЫ ТРАССЫ:")
        output.append(
            f"  Общая длина кабельной трассы: {route_info['total_length']:>10.1f} м"
        )
        output.append(f"  Длина ГНБ: {route_info['hdd_length']:>28.1f} м")
        output.append(
            f"  Длина траншеи: {route_info['total_length'] - route_info['hdd_length']:>24.1f} м"
        )
        output.append(f"  Способ прокладки: {route_info['laying_method']:>23}")
        output.append(
            f"  Исторический центр: {'Да' if route_info['historical_center'] else 'Нет':>22}"
        )
        output.append(f"  Количество сервитутов: {route_info['servitudes_count']:>20}")
        output.append(
            f"  Площадь восстановления: {route_info['restoration_area']:>18.1f} м²"
        )
        output.append("-" * table_width)

        # Информация о кабеле
        output.append("ПАРАМЕТРЫ КАБЕЛЬНОЙ ЛИНИИ:")
        output.append(f"  Тип кабеля: {route_info['cable_type']:>30}")
        output.append(f"  Сечение кабеля: {route_info['cable_section']:>26}")
        output.append(f"  Диаметр трубы: {route_info['pipe_diameter']:>27} мм")
        output.append("-" * table_width)

        # Информация о ЭЗС
        ezs_info = estimate["ezs_info"]
        output.append("ЗАРЯДНЫЕ СТАНЦИИ:")
        output.append(f"  Суммарная мощность: {ezs_info['total_power']:>18.1f} кВт")
        output.append(
            f"  Коэффициент одновременности: {ezs_info['simultaneity_factor']:>8.2f}"
        )
        output.append(
            f"  Расчетная мощность: {ezs_info['calculated_power']:>17.1f} кВт"
        )
        output.append(
            f"  Количество типов станций: {ezs_info['stations_count']:>13} шт."
        )

        # ТАБЛИЦА 1: Зарядные станции (без изменений)
        output.append("")
        output.append("=" * table_width)
        output.append("ТАБЛИЦА 1. СТОИМОСТЬ ЗАРЯДНЫХ СТАНЦИЙ")
        output.append("-" * table_width)
        output.append(
            f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}"
        )
        output.append(f"{'':<3} {'':<40} {'шт.':>8} {'руб.':>15} {'':>15} {'':<25}")
        output.append("-" * table_width)

        section_data = estimate["sections"]["Зарядные станции"]
        for i, item in enumerate(section_data["details"], 1):
            cost_str = f"{item['total_cost']:>15,.0f}".replace(",", " ")
            unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(",", " ")
            output.append(
                f"{i:<3} {item['name']:<40} {item['quantity']:>8} {unit_cost_str} {cost_str} {item['source']:<25}"
            )

        total_str = f"{section_data['total']:>15,.0f}".replace(",", " ")
        output.append("-" * table_width)
        output.append(f"{'ИТОГО по разделу 1:':<81} {total_str} {'':<25}")
        output.append("")

        # ТАБЛИЦА 2: Кабельная продукция
        output.append("ТАБЛИЦА 2. СТОИМОСТЬ КАБЕЛЬНОЙ ПРОДУКЦИИ")
        output.append("-" * table_width)
        output.append(
            f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}"
        )
        output.append(f"{'':<3} {'':<40} {'м':>8} {'руб./м':>15} {'':>15} {'':<25}")
        output.append("-" * table_width)

        section_data = estimate["sections"]["Кабельная продукция"]
        for i, item in enumerate(section_data["details"], 1):
            cost_str = f"{item['total_cost']:>15,.0f}".replace(",", " ")
            unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(",", " ")
            output.append(
                f"{i:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}"
            )

        total_str = f"{section_data['total']:>15,.0f}".replace(",", " ")
        output.append("-" * table_width)
        output.append(f"{'ИТОГО по разделу 2:':<81} {total_str} {'':<25}")
        output.append("")

        # ТАБЛИЦА 3: Трубы
        output.append("ТАБЛИЦА 3. СТОИМОСТЬ ТРУБ")
        output.append("-" * table_width)
        output.append(
            f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}"
        )
        output.append(f"{'':<3} {'':<40} {'м':>8} {'руб./м':>15} {'':>15} {'':<25}")
        output.append("-" * table_width)

        section_data = estimate["sections"]["Трубы"]
        for i, item in enumerate(section_data["details"], 1):
            cost_str = f"{item['total_cost']:>15,.0f}".replace(",", " ")
            unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(",", " ")
            output.append(
                f"{i:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}"
            )

        total_str = f"{section_data['total']:>15,.0f}".replace(",", " ")
        output.append("-" * table_width)
        output.append(f"{'ИТОГО по разделу 3:':<81} {total_str} {'':<25}")
        output.append("")

        # ТАБЛИЦА 4: Земляные работы
        output.append("ТАБЛИЦА 4. СТОИМОСТЬ ЗЕМЛЯНЫХ РАБОТ")
        output.append("-" * table_width)
        output.append(
            f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}"
        )
        output.append(f"{'':<3} {'':<40} {'':>8} {'':>15} {'':>15} {'':<25}")
        output.append("-" * table_width)

        section_data = estimate["sections"]["Земляные работы"]
        for i, item in enumerate(section_data["details"], 1):
            cost_str = f"{item['total_cost']:>15,.0f}".replace(",", " ")
            if "ГНБ" in item["name"] or "транше" in item["name"]:
                unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(",", " ")
                output.append(
                    f"{i:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}"
                )
            else:
                unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(",", " ")
                output.append(
                    f"{i:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}"
                )

        total_str = f"{section_data['total']:>15,.0f}".replace(",", " ")
        output.append("-" * table_width)
        output.append(f"{'ИТОГО по разделу 4:':<81} {total_str} {'':<25}")
        output.append("")

        # ТАБЛИЦА 5: Дополнительные работы и материалы - ИСПРАВЛЕННАЯ
        output.append("ТАБЛИЦА 5. ДОПОЛНИТЕЛЬНЫЕ РАБОТЫ И МАТЕРИАЛЫ")
        output.append("-" * table_width)
        output.append(
            f"{'№':<3} {'Наименование':<40} {'Кол-во':>8} {'Стоимость ед.,':>15} {'Сумма, руб.':>15} {'Основание':<25}"
        )
        output.append(f"{'':<3} {'':<40} {'':>8} {'':>15} {'':>15} {'':<25}")
        output.append("-" * table_width)

        section_data = estimate["sections"]["Дополнительные работы и материалы"]
        for i, item in enumerate(section_data["details"], 1):
            cost_str = f"{item['total_cost']:>15,.0f}".replace(",", " ")

            # Для работ с количеством > 1 показываем количество и стоимость за единицу
            if item["quantity"] > 1:
                unit_cost_str = f"{item['unit_cost']:>15,.0f}".replace(",", " ")
                # Определяем единицу измерения
                unit_type = "м" if "Монтажные работы" in item["name"] else "шт."
                output.append(
                    f"{i:<3} {item['name']:<40} {item['quantity']:>8.1f} {unit_cost_str} {cost_str} {item['source']:<25}"
                )
            else:
                # Для фиксированных работ показываем только общую стоимость
                output.append(
                    f"{i:<3} {item['name']:<40} {'':>8} {'':>15} {cost_str} {item['source']:<25}"
                )

        total_str = f"{section_data['total']:>15,.0f}".replace(",", " ")
        output.append("-" * table_width)
        output.append(f"{'ИТОГО по разделу 5:':<81} {total_str} {'':<25}")
        output.append("")

        # Остальные таблицы без изменений...
        # ТАБЛИЦА 6: Операционные расходы
        if estimate["operational_costs"]["monthly_details"]:
            output.append("ТАБЛИЦА 6. ЭКСПЛУАТАЦИОННЫЕ РАСХОДЫ (в месяц)")
            output.append("-" * table_width)
            output.append(
                f"{'№':<3} {'Модель станции':<30} {'Кол-во':>8} {'Электро-':>12} {'Аморти-':>12} {'Тех.обсл.,':>12} {'Аренда,':>12} {'Итого на':>12} {'Всего,':>12}"
            )
            output.append(
                f"{'':<3} {'':<30} {'':>8} {'энергия,':>12} {'зация,':>12} {'':>12} {'':>12} {'1 станцию,':>12} {'':>12}"
            )
            output.append(
                f"{'':<3} {'':<30} {'':>8} {'руб.':>12} {'руб.':>12} {'руб.':>12} {'руб.':>12} {'руб.':>12} {'руб.':>12}"
            )
            output.append("-" * table_width)

            for i, item in enumerate(
                estimate["operational_costs"]["monthly_details"], 1
            ):
                electricity_str = f"{item['electricity']:>12.0f}"
                amortization_str = f"{item['amortization']:>12.0f}"
                maintenance_str = f"{item['maintenance']:>12.0f}"
                rent_str = f"{item['rent']:>12.0f}"
                total_per_unit_str = f"{item['total_per_unit']:>12.0f}"
                total_monthly_str = f"{item['total_monthly']:>12.0f}"

                output.append(
                    f"{i:<3} {item['name']:<30} {item['quantity']:>8} {electricity_str} {amortization_str} {maintenance_str} {rent_str} {total_per_unit_str} {total_monthly_str}"
                )

            monthly_total = estimate["operational_costs"]["monthly_total"]
            monthly_total_str = f"{monthly_total:>12.0f}"
            output.append("-" * table_width)
            output.append(
                f"{'ИТОГО эксплуатационные расходы в месяц:':<93} {monthly_total_str}"
            )
            yearly_total = estimate["operational_costs"]["annual_total"]
            yearly_total_str = f"{yearly_total:>12.0f}"
            output.append(
                f"{'ИТОГО эксплуатационные расходы в год:':<93} {yearly_total_str}"
            )
            output.append("")

        # СВОДНАЯ ТАБЛИЦА (без изменений)
        output.append("СВОДНАЯ ТАБЛИЦА СТОИМОСТИ ПРОЕКТА")
        output.append("=" * table_width)
        output.append(f"{'№':<3} {'Наименование раздела':<50} {'Сумма, руб.':>20}")
        output.append("=" * table_width)

        total_cost = 0
        section_names = {
            "Зарядные станции": "1",
            "Кабельная продукция": "2",
            "Трубы": "3",
            "Земляные работы": "4",
            "Дополнительные работы и материалы": "5",
        }

        for i, (section_name, section_data) in enumerate(
            estimate["sections"].items(), 1
        ):
            section_number = section_names.get(section_name, "")
            cost_str = f"{section_data['total']:>20,.0f}".replace(",", " ")
            output.append(f"{i:<3} {section_name:<50} {cost_str}")
            total_cost += section_data["total"]

        output.append("-" * table_width)
        total_cost_str = f"{total_cost:>20,.0f}".replace(",", " ")
        output.append(f"{'':<3} {'ВСЕГО К ОПЛАТЕ (CAPEX):':<50} {total_cost_str}")

        # Операционные расходы
        if estimate["operational_costs"]["monthly_total"] > 0:
            output.append("-" * table_width)
            monthly_str = (
                f"{estimate['operational_costs']['monthly_total']:>20,.0f}".replace(
                    ",", " "
                )
            )
            yearly_str = (
                f"{estimate['operational_costs']['annual_total']:>20,.0f}".replace(
                    ",", " "
                )
            )
            output.append(
                f"{'':<3} {'Эксплуатационные расходы (в месяц):':<50} {monthly_str}"
            )
            output.append(
                f"{'':<3} {'Эксплуатационные расходы (в год):':<50} {yearly_str}"
            )

            # Общие затраты за первый год
            first_year_total = (
                total_cost + estimate["operational_costs"]["annual_total"]
            )
            first_year_str = f"{first_year_total:>20,.0f}".replace(",", " ")
            output.append(
                f"{'':<3} {'Общие затраты за первый год:':<50} {first_year_str}"
            )

        output.append("=" * table_width)

        # Примечания
        output.append("\nПРИМЕЧАНИЯ:")
        output.append("1. Стоимость указана в рублях без учета НДС")
        output.append("2. Расчет выполнен на основе нормативной базы:")
        output.append("   - Приказ Минэнерго России №131 от 26.02.2024")
        output.append("   - ПУЭ 7 изд. (Правила устройства электроустановок)")
        output.append("   - СНиП 3.05.06-85 (Электротехнические устройства)")
        output.append(
            "3. Для исторического центра применены повышающие коэффициенты согласно КГИОП"
        )
        output.append(
            "4. Стоимость зарядных станций приведена по рыночным данным производителей"
        )
        output.append(
            "5. Смета может быть скорректирована по результатам проектно-изыскательских работ"
        )
        if estimate["operational_costs"]["monthly_total"] > 0:
            output.append(
                "6. Эксплуатационные расходы рассчитаны на основе введенных данных"
            )

        return "\n".join(output)

    def get_selected_ezs_data(self):
        """Получение данных о выбранных ЭЗС из базы данных"""
        selected_ezs = []
        try:
            conn = sqlite3.connect("sourcedb.db")
            cursor = conn.cursor()

            # Получаем все ЭЗС из базы
            cursor.execute(
                """
                SELECT id, name, station_type, power, unit_cost, ports 
                FROM ezs_calculator_ezsstation
            """
            )
            all_ezs = cursor.fetchall()
            conn.close()

            # Фильтруем только выбранные ЭЗС (с количеством > 0)
            for ezs_id, name, station_type, power, unit_cost, ports in all_ezs:
                if ezs_id in self.ezs_quantity_vars:
                    quantity = self.ezs_quantity_vars[ezs_id].get()
                    if quantity > 0:
                        selected_ezs.append(
                            {
                                "id": ezs_id,
                                "name": name,
                                "station_type": station_type,
                                "power": float(power),
                                "unit_cost": float(unit_cost) if unit_cost else 0,
                                "ports": ports,
                                "quantity": quantity,
                            }
                        )

            self.log(f"Выбрано {len(selected_ezs)} типов ЭЗС")

        except Exception as e:
            self.log(f"Ошибка при получении данных ЭЗС: {e}")

        return selected_ezs

    def get_operational_costs_from_db(self):
        """Получение операционных расходов из базы данных"""
        operational_costs = {}
        try:
            conn = sqlite3.connect("sourcedb.db")
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT oc.id, oc.electricity, oc.amortization, oc.maintenance, oc.rent, 
                    oc.station_id, es.name
                FROM ezs_calculator_operationalcosts oc
                LEFT JOIN ezs_calculator_ezsstation es ON oc.station_id = es.id
            """
            )
            costs_data = cursor.fetchall()
            conn.close()

            for (
                cost_id,
                electricity,
                amortization,
                maintenance,
                rent,
                station_id,
                station_name,
            ) in costs_data:
                operational_costs[station_id] = {
                    "electricity": float(electricity) if electricity else 0,
                    "amortization": float(amortization) if amortization else 0,
                    "maintenance": float(maintenance) if maintenance else 0,
                    "rent": float(rent) if rent else 0,
                    "station_name": station_name,
                }

            self.log(
                f"Загружено операционных расходов для {len(operational_costs)} станций"
            )

        except Exception as e:
            self.log(f"Ошибка при получении операционных расходов: {e}")

        return operational_costs

    def get_tp_data_from_db(self):
        """Получение данных о трансформаторных подстанциях из базы данных"""
        tp_data = []
        try:
            # Получаем данные через API (как в оригинальном коде)
            import requests

            url = "http://127.0.0.1:5000/api/tpplacement"
            resp = requests.get(url, timeout=5)
            resp.raise_for_status()
            tp_data = resp.json()

            self.log(f"Загружено данных о {len(tp_data)} ТП")

        except Exception as e:
            self.log(f"Ошибка при получении данных ТП: {e}")

        return tp_data

    def calculate_complete_estimate(
        self, route_params, selected_ezs, operational_costs, tp_data
    ):
        """Полный расчет сметы с промежуточными таблицами"""

        # 1. Расчет стоимости ЭЗС
        ezs_costs = self.calculate_ezs_costs(selected_ezs)

        # 2. Расчет стоимости кабельной трассы
        cable_costs = self.calculate_cable_costs(route_params, selected_ezs)

        # 3. Расчет операционных расходов
        operational_total = self.calculate_operational_costs(
            selected_ezs, operational_costs
        )

        # 4. Расчет стоимости подключения к ТП
        connection_costs = self.calculate_connection_costs(route_params, tp_data)

        # 5. Итоговая смета
        total_estimate = self.calculate_total_estimate(
            ezs_costs, cable_costs, operational_total, connection_costs
        )

        return {
            "ezs_costs": ezs_costs,
            "cable_costs": cable_costs,
            "operational_costs": operational_total,
            "connection_costs": connection_costs,
            "total_estimate": total_estimate,
            "route_params": route_params,
            "selected_ezs": selected_ezs,
        }

    def calculate_ezs_costs(self, selected_ezs):
        """Расчет стоимости зарядных станций"""
        total_cost = 0
        details = []

        for ezs in selected_ezs:
            cost = ezs["unit_cost"] * ezs["quantity"]
            total_cost += cost
            details.append(
                {
                    "name": ezs["name"],
                    "quantity": ezs["quantity"],
                    "unit_cost": ezs["unit_cost"],
                    "total_cost": cost,
                }
            )

        return {"total": total_cost, "details": details}

    def calculate_cable_costs(self, route_params, selected_ezs):
        """Расчет стоимости кабельной трассы"""
        # Упрощенный расчет на основе длины и способа прокладки
        base_cost_per_meter = 1500  # руб/метр базовой стоимости

        # Коэффициенты в зависимости от способа прокладки
        method_coefficients = {"В земле": 1.0, "В трубах": 1.3, "В лотках": 1.5}

        # Коэффициент для исторического центра
        historical_coefficient = 1.2 if route_params["historical_center"] else 1.0

        # Расчет общей длины с учетом ГНБ
        total_length = route_params["total_length"]
        hdd_length = route_params["hdd_length"]
        regular_length = total_length - hdd_length

        # Стоимость обычной прокладки
        regular_cost = (
            regular_length
            * base_cost_per_meter
            * method_coefficients.get(route_params["laying_method"], 1.0)
        )

        # Стоимость ГНБ (дороже)
        hdd_cost = hdd_length * base_cost_per_meter * 2.5

        # Стоимость сервитутов
        servitude_cost = route_params["servitudes_count"] * 50000  # 50k руб за сервитут

        # Стоимость восстановления
        restoration_cost = route_params["restoration_area"] * 2000  # 2k руб за м²

        total_cable_cost = (
            regular_cost + hdd_cost + servitude_cost + restoration_cost
        ) * historical_coefficient

        return {
            "total": total_cable_cost,
            "regular_length": regular_length,
            "hdd_length": hdd_length,
            "regular_cost": regular_cost,
            "hdd_cost": hdd_cost,
            "servitude_cost": servitude_cost,
            "restoration_cost": restoration_cost,
            "historical_coefficient": historical_coefficient,
        }

    def calculate_operational_costs(self, selected_ezs, operational_costs):
        """Расчет операционных расходов"""
        monthly_costs = {}
        annual_costs = {}

        for ezs in selected_ezs:
            station_id = ezs["id"]
            quantity = ezs["quantity"]

            if station_id in operational_costs:
                cost_data = operational_costs[station_id]
                monthly_total = (
                    sum(
                        [
                            cost_data["electricity"],
                            cost_data["amortization"],
                            cost_data["maintenance"],
                            cost_data["rent"],
                        ]
                    )
                    * quantity
                )

                monthly_costs[ezs["name"]] = monthly_total
                annual_costs[ezs["name"]] = monthly_total * 12

        return {
            "monthly": monthly_costs,
            "annual": annual_costs,
            "monthly_total": sum(monthly_costs.values()),
            "annual_total": sum(annual_costs.values()),
        }

    def calculate_connection_costs(self, route_params, tp_data):
        """Расчет стоимости подключения к ТП"""
        # Упрощенный расчет - можно добавить логику выбора ближайшей ТП
        base_connection_cost = 100000  # Базовая стоимость подключения
        distance_coefficient = (
            route_params["total_length"] / 1000
        )  # Коэффициент от расстояния

        total_connection_cost = base_connection_cost * (1 + distance_coefficient)

        return {
            "base_cost": base_connection_cost,
            "distance_coefficient": distance_coefficient,
            "total": total_connection_cost,
        }

    def calculate_total_estimate(
        self, ezs_costs, cable_costs, operational_costs, connection_costs
    ):
        """Расчет итоговой смета"""
        capex = ezs_costs["total"] + cable_costs["total"] + connection_costs["total"]
        opex_annual = operational_costs["annual_total"]

        return {
            "capex": capex,
            "opex_annual": opex_annual,
            "total_first_year": capex + opex_annual,
            "payback_period": capex / opex_annual if opex_annual > 0 else 0,
        }

    def show_estimate_results(self, estimate_result):
        """Отображение результатов расчета сметы"""
        # Создаем новое окно для отображения сметы
        result_window = tk.Toplevel(self.root)
        result_window.title("Полная смета подключения ЭЗС")
        result_window.geometry("1000x700")

        # Создаем Notebook для вкладок с результатами
        notebook = ttk.Notebook(result_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладка с итоговой сметой
        summary_frame = ttk.Frame(notebook)
        notebook.add(summary_frame, text="Итоговая смета")

        # Вкладка со стоимостью ЭЗС
        ezs_frame = ttk.Frame(notebook)
        notebook.add(ezs_frame, text="Стоимость ЭЗС")

        # Вкладка со стоимостью трассы
        cable_frame = ttk.Frame(notebook)
        notebook.add(cable_frame, text="Стоимость трассы")

        # Вкладка с операционными расходами
        operational_frame = ttk.Frame(notebook)
        notebook.add(operational_frame, text="Операционные расходы")

        # Заполняем вкладки данными
        self.fill_summary_tab(summary_frame, estimate_result)
        self.fill_ezs_tab(ezs_frame, estimate_result["ezs_costs"])
        self.fill_cable_tab(cable_frame, estimate_result["cable_costs"])
        self.fill_operational_tab(
            operational_frame, estimate_result["operational_costs"]
        )

    def fill_summary_tab(self, parent, estimate_result):
        """Заполнение вкладки с итоговой сметой"""
        # Простая реализация для демонстрации
        text_widget = tk.Text(parent, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        summary_text = f"""
    ИТОГОВАЯ СМЕТА ПОДКЛЮЧЕНИЯ ЭЗС

    Капитальные затраты (CAPEX):
    • Стоимость ЭЗС: {estimate_result['ezs_costs']['total']:,.0f} руб
    • Стоимость кабельной трассы: {estimate_result['cable_costs']['total']:,.0f} руб  
    • Стоимость подключения к ТП: {estimate_result['connection_costs']['total']:,.0f} руб
    • ИТОГО CAPEX: {estimate_result['total_estimate']['capex']:,.0f} руб

    Операционные расходы (OPEX):
    • Годовые операционные расходы: {estimate_result['total_estimate']['opex_annual']:,.0f} руб/год

    Общие затраты за первый год: {estimate_result['total_estimate']['total_first_year']:,.0f} руб
    Срок окупаемости: {estimate_result['total_estimate']['payback_period']:.1f} лет
    """

        text_widget.insert(tk.END, summary_text)
        text_widget.config(state=tk.DISABLED)

    def fill_ezs_tab(self, parent, ezs_costs):
        """Заполнение вкладки со стоимостью ЭЗС"""
        text_widget = tk.Text(parent, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ezs_text = "СТОИМОСТЬ ЗАРЯДНЫХ СТАНЦИЙ\n\n"
        for detail in ezs_costs["details"]:
            ezs_text += f"{detail['name']}: {detail['quantity']} шт × {detail['unit_cost']:,.0f} руб = {detail['total_cost']:,.0f} руб\n"

        ezs_text += f"\nИТОГО: {ezs_costs['total']:,.0f} руб"

        text_widget.insert(tk.END, ezs_text)
        text_widget.config(state=tk.DISABLED)

    def fill_cable_tab(self, parent, cable_costs):
        """Заполнение вкладки со стоимостью трассы"""
        text_widget = tk.Text(parent, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        cable_text = f"""
    СТОИМОСТЬ КАБЕЛЬНОЙ ТРАССЫ

    Длина трассы:
    • Общая длина: {cable_costs['regular_length'] + cable_costs['hdd_length']} м
    • Обычная прокладка: {cable_costs['regular_length']} м
    • ГНБ: {cable_costs['hdd_length']} м

    Стоимость компонентов:
    • Обычная прокладка: {cable_costs['regular_cost']:,.0f} руб
    • ГНБ: {cable_costs['hdd_cost']:,.0f} руб  
    • Сервитуты: {cable_costs['servitude_cost']:,.0f} руб
    • Восстановление: {cable_costs['restoration_cost']:,.0f} руб
    • Коэффициент исторического центра: {cable_costs['historical_coefficient']}

    ИТОГО: {cable_costs['total']:,.0f} руб
    """

        text_widget.insert(tk.END, cable_text)
        text_widget.config(state=tk.DISABLED)

    def fill_operational_tab(self, parent, operational_costs):
        """Заполнение вкладки с операционными расходами"""
        text_widget = tk.Text(parent, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        operational_text = "ОПЕРАЦИОННЫЕ РАСХОДЫ\n\n"
        operational_text += "Ежемесячные расходы:\n"
        for station, cost in operational_costs["monthly"].items():
            operational_text += f"• {station}: {cost:,.0f} руб/мес\n"

        operational_text += (
            f"\nИТОГО в месяц: {operational_costs['monthly_total']:,.0f} руб/мес"
        )
        operational_text += (
            f"\nИТОГО в год: {operational_costs['annual_total']:,.0f} руб/год"
        )

        text_widget.insert(tk.END, operational_text)
        text_widget.config(state=tk.DISABLED)

    def enable_log_ctrl_c(self):
        """Включает копирование по Ctrl+C из вкладки логов"""
        try:
            # Привязываем Ctrl+C к функции копирования
            self.log_text.bind("<Control-c>", self.handle_ctrl_c)
            self.log_text.bind("<Control-C>", self.handle_ctrl_c)  # Для Caps Lock
        except Exception as e:
            print(f"Ошибка привязки Ctrl+C: {e}")

    def handle_ctrl_c(self, event):
        """Обработчик Ctrl+C для копирования текста"""
        try:
            # Временно включаем редактирование для получения выделенного текста
            self.log_text.config(state=tk.NORMAL)

            # Копируем выделенный текст
            selected_text = self.log_text.get(tk.SEL_FIRST, tk.SEL_LAST)
            if selected_text:
                self.root.clipboard_clear()
                self.root.clipboard_append(selected_text)

            # Возвращаем состояние disabled
            self.log_text.config(state=tk.DISABLED)

        except Exception as e:
            # Если ничего не выделено, игнорируем ошибку
            pass

        return "break"  # Предотвращаем стандартное поведение


def main():
    root = tk.Tk()
    app = EZSCableRouteCalculatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
