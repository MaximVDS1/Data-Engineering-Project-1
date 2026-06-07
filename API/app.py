from flask import Flask, request, jsonify
import pyodbc

app = Flask(__name__)

conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=127.0.0.1,1433;"
    "DATABASE=DigitalMeterDWH;"
    "UID=sa;"
    "PWD=Groep12!"
)

@app.route("/verbruik-injectie", methods=["GET"])
def verbruik_injectie():
    eanid = request.args.get("eanid")
    maand_input = request.args.get("maand")

    if not eanid or not maand_input or len(maand_input) != 2:
        response = jsonify({"error": "Geef 'eanid' en de maand (bv. '05') op"})
        return response, 400

    maand = "2022" + maand_input

    cursor = conn.cursor()
    cursor.execute("EXEC GetMonthlyUsageAndInjection ?, ?", eanid, maand)
    row = cursor.fetchone()

    if not row:
        response = jsonify({"error": "Geen data gevonden"})
        return response, 404

    return jsonify({"verbruik": row[0], "injectie": row[1]})


@app.route("/zonuren", methods=["GET"])
def zonuren():
    stationid = request.args.get("stationid")
    if not stationid:
        return jsonify({"error": "stationid is verplicht"}), 400

    try:
        cursor = conn.cursor()
        cursor.execute("EXEC GetSunHoursLast31Days ?", int(stationid))
        row = cursor.fetchone()
        if row:
            return jsonify({"gem_zonuren": row[0]})
        else:
            return jsonify({"error": "Geen data gevonden"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/belpex", methods=["POST"])
def voeg_belpex_toe():
    data = request.get_json()
    if not all(k in data for k in ("soort", "timestamp", "waarde")):
        return jsonify({"error": "soort, timestamp en waarde zijn verplicht"}), 400

    try:
        cursor = conn.cursor()
        cursor.execute("EXEC AddBelpexValue ?, ?, ?", data["soort"], data["timestamp"], data["waarde"])
        conn.commit()
        return jsonify({"status": "Belpex toegevoegd"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)