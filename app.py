from flask import Flask, render_template_string, request, jsonify
import sqlite3
from math import sqrt
from datetime import datetime

app = Flask(__name__)

def get_real_tp_data():
    # Получаем данные реальной ТП из второй базы (sourcedb.db)
    conn = sqlite3.connect('sourcedb.db')
    c = conn.cursor()
    # Для примера берем 1-ю подстанцию
    c.execute("SELECT latitude, longitude FROM substations LIMIT 1")
    row = c.fetchone()
    conn.close()
    if row:
        return (row[0], row[1])
    else:
        # Если нет данных - дефолтный центр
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
        "description": f"Расчёт сметы, трасса {round(distance_m,2)} м, мощность {power_kw} кВт"
    }

@app.route('/')
def index():
    html = '''
    <h2>Расчёт сметы для подключения ЭЗС</h2>
    <form id="form">
        Мощность ЭЗС, кВт: <input type="number" name="power_kw" value="100" step="10" required><br>
        <button type="submit">Рассчитать</button>
    </form>
    <div id="result"></div>

    <script>
    document.getElementById('form').onsubmit = async function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        const params = new URLSearchParams(formData);

        const res = await fetch('/calculate?' + params.toString());
        const data = await res.json();

        document.getElementById('result').innerHTML = `
            <p><b>Расстояние:</b> ${data.distance_m} м</p>
            <p><b>Мощность:</b> ${data.power_kw} кВт</p>
            <p><b>Общая стоимость:</b> ${data.total_cost} рублей</p>
            <p>${data.description}</p>
        `;
    };
    </script>
    '''
    return render_template_string(html)

@app.route('/calculate')
def calculate():
    power_kw = float(request.args.get('power_kw', 100))
    tp_coords = get_real_tp_data()
    # Координаты станции - условно 250м от ТП
    station_coords = (tp_coords[0] + 0.0022, tp_coords[1] + 0.0012)
    result = calculate_route_cost(tp_coords, station_coords, power_kw)
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)