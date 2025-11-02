import sqlite3

def transfer_data(source_path, target_path):
    source_conn = sqlite3.connect(source_path)
    source_cursor = source_conn.cursor()

    target_conn = sqlite3.connect(target_path)
    target_cursor = target_conn.cursor()

    source_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = source_cursor.fetchall()

    for (table_name,) in tables:
        print(f'Перенос данных из таблицы: {table_name}')
        source_cursor.execute(f"SELECT * FROM {table_name}")
        rows = source_cursor.fetchall()

        source_cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [col[1] for col in source_cursor.fetchall()]
        columns_joined = ', '.join(columns)
        placeholders = ', '.join(['?' for _ in columns])

        columns_decl = ', '.join([f"{col} TEXT" for col in columns])
        create_table_query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_decl})"
        target_cursor.execute(create_table_query)

        for row in rows:
            try:
                target_cursor.execute(f"INSERT INTO {table_name} ({columns_joined}) VALUES ({placeholders})", row)
            except Exception as e:
                print(f'Ошибка при вставке данных в таблицу {table_name}:', e)

    target_conn.commit()
    source_conn.close()
    target_conn.close()
    print('Перенос данных завершен')

if __name__ == "__main__":
    source_db = r'C:\Users\АНДРЕЙ\OneDrive\Синх.раб.ст\db.db'
    target_db = 'sourcedb.db'
    transfer_data(source_db, target_db)
