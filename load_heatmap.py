import sqlite3
from datetime import datetime

# Диапазон по Москве с центром в (60.005629, 30.261240) и стороной 3 км
min_lat, max_lat = 59.9921, 60.0191
min_lon, max_lon = 30.2343, 30.2881

rows, cols = 15, 15

# Пример значений интенсивности (можете заменить реальными)
heatmap_values = [((i + j) % 10 + 1) / 10 for i in range(rows) for j in range(cols)]

conn = sqlite3.connect('sourcedb.db')
c = conn.cursor()

# Очистка таблицы перед вставкой новых данных
c.execute("DELETE FROM heatmap")

# Вставка данных по сетке 15x15
for i in range(rows):
    for j in range(cols):
        lat = min_lat + (max_lat - min_lat) * i / (rows - 1)
        lon = min_lon + (max_lon - min_lon) * j / (cols - 1)
        intensity = heatmap_values[i * cols + j]
        record_id = f'hm_{i}_{j}'
        now = datetime.now().isoformat()

        c.execute('''
        INSERT INTO heatmap (id, latitude, longitude, intensity, description, createdAt, updatedAt)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (record_id, lat, lon, intensity, 'Тепловая карта 3x3 км, центр на 60.005629,30.261240', now, now))

conn.commit()
conn.close()
print('Тепловая карта успешно загружена.')