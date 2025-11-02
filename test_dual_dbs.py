import sqlite3

def get_projects():
    conn = sqlite3.connect('calculations.db')
    c = conn.cursor()
    c.execute("SELECT id, version, totalPowerKWT, totalEstimate, status FROM projects LIMIT 5")
    projects = c.fetchall()
    conn.close()
    return projects

def get_heatmap_points():
    conn = sqlite3.connect('sourcedb.db')
    c = conn.cursor()
    c.execute("SELECT latitude, longitude, intensity, description FROM heatmap LIMIT 10")
    points = c.fetchall()
    conn.close()
    return points

def main():
    projects = get_projects()
    print("Проекты:")
    for p in projects:
        print(p)

    heatmap_points = get_heatmap_points()
    print("\nТочки тепловой карты:")
    for pt in heatmap_points:
        print(pt)

if __name__ == "__main__":
    main()
