from flask import Flask, jsonify, request
import sqlite3
from math import sqrt

app = Flask(__name__)

def get_real_tp_coords():
    try:
        conn = sqlite3.connect('sourcedb.db')
        c = conn.cursor()
        c.execute("SELECT latitude, longitude FROM substations LIMIT 1")
        row = c.fetchone()
        conn.close()
        if row:
            return row
    except Exception:
        pass
    # fallback координаты
    return (60.005629, 30.261240)

def calculate_route_cost(tp_coords, station_coords, power_kw):
    dx = (tp_coords[0] - station_coords[0]) * 111000
    dy = (tp_coords[1] - station_coords[1]) * 111000
    distance_m = sqrt(dx*dx + dy*dy)

    base_cost_per_meter = 5000
    power_factor = power_kw * 1000

    total_cost = distance_m * base_cost_per_meter + power_factor

    return {
        "distance_m": round(distance_m, 2),
        "power_kw": power_kw,
        "total_cost": round(total_cost, 2),
        "description": f"Расчёт сметы, трасса {round(distance_m ,2)} м, мощность {power_kw} кВт"
    }

@app.route('/calculate')
def calculate():
    power_kw = float(request.args.get('power_kw', 100))
    tp_coords = get_real_tp_coords()
    station_coords = (tp_coords[0] + 0.0022, tp_coords[1] + 0.0012)
    result = calculate_route_cost(tp_coords, station_coords, power_kw)
    return jsonify(result)

@app.route('/heatmap')
def heatmap():
    try:
        conn = sqlite3.connect('sourcedb.db')
        c = conn.cursor()
        c.execute("SELECT latitude, longitude, intensity FROM heatmap LIMIT 100")
        rows = c.fetchall()
        conn.close()
        data = [{'latitude': r[0], 'longitude': r[1], 'intensity': r[2]} for r in rows]
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)