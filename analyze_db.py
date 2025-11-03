import sqlite3
import sys

def analyze_database(db_path):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 АНАЛИЗ БАЗЫ ДАННЫХ calculations.db")
        print("=" * 50)
        
        # Список таблиц
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print(f"📋 Найдено таблиц: {len(tables)}")
        
        for table_name, in tables:
            print(f"\n📊 ТАБЛИЦА: {table_name}")
            print("-" * 30)
            
            # Структура таблицы
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            print("Структура:")
            for col in columns:
                print(f"  {col[0]}: {col[1]} ({col[2]})")
            
            # Статистика
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"Записей: {count}")
            
            # Пример данных
            if count > 0:
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
                rows = cursor.fetchall()
                print("Пример данных:")
                for row in rows:
                    # Обрезаем длинные значения для читаемости
                    trimmed_row = [str(x)[:50] + "..." if len(str(x)) > 50 else x for x in row]
                    print(f"  {trimmed_row}")
        
        conn.close()
        print(f"\n✅ Анализ завершен!")
        
    except sqlite3.Error as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    analyze_database('calculations.db')