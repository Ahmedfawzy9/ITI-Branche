from flask import Flask, render_template, request, jsonify
import requests
import psycopg2

app = Flask(__name__)

# إعداد رابط GeoServer
GEOSERVER_URL = "http://localhost:8080/geoserver/isi/wfs"
NAMESPACE = "http://www.opengeospatial.net/isi"

# إعداد الاتصال بقاعدة البيانات PostgreSQL
DB_CONFIG = {
    "host": "localhost",
    "dbname": "fawzy",
    "user": "postgres",
    "password": "admin",  # غيرها للباسورد الحقيقي
    "port": "5432"
}


# ---------- ROUTES ----------
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/add")
def index():
    return render_template("index.html")

@app.route("/wms")
def wms():
    return render_template("wms.html")

@app.route("/wfs")
def wfs():
    return render_template("wfs.html")

@app.route("/table")
def table():
    return render_template("table.html")


# ---------- API (إضافة فرع جديد) ----------
@app.route("/add_branch", methods=["POST"])
def add_branch():
    data = request.json
    name = data.get("name")
    x = data.get("x")
    y = data.get("y")
    tracks = data.get("tracks")

    if not all([name, x, y, tracks]):
        return jsonify({"message": "Missing required fields"}), 400

    try:
        x = float(x)
        y = float(y)
    except ValueError:
        return jsonify({"message": "Invalid coordinates"}), 400

    # -------- إرسال النقطة إلى GeoServer --------
    gml = f"""<?xml version="1.0" encoding="UTF-8"?>
    <wfs:Transaction service="WFS" version="1.0.0"
        xmlns:wfs="http://www.opengis.net/wfs"
        xmlns:gml="http://www.opengis.net/gml"
        xmlns:isi="{NAMESPACE}">
        <wfs:Insert>
            <isi:iti-Branches>
                <isi:geom>
                    <gml:Point srsName="EPSG:4326">
                        <gml:coordinates>{x},{y}</gml:coordinates>
                    </gml:Point>
                </isi:geom>
                <isi:name>{name}</isi:name>
                <isi:tracks>{tracks}</isi:tracks>
            </isi:iti-Branches>
        </wfs:Insert>
    </wfs:Transaction>"""

    headers = {"Content-Type": "text/xml"}
    params = {"service": "WFS", "version": "1.0.0", "request": "Transaction"}

    try:
        response = requests.post(GEOSERVER_URL, params=params, data=gml.encode("utf-8"), headers=headers)
        if response.status_code != 200 or "<wfs:Exception" in response.text:
            return jsonify({"message": "GeoServer Error", "details": response.text}), 500
    except requests.exceptions.RequestException as e:
        return jsonify({"message": "GeoServer Connection Error", "details": str(e)}), 500

    # -------- حفظ البيانات في PostgreSQL --------
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        insert_query = """
            INSERT INTO "iti-Branches" ("Branch", geom, "track", "X", "Y")
                VALUES (%s, ST_SetSRID(ST_Point(%s, %s), 4326), %s, %s, %s)
            """
        cur.execute(insert_query, (name, x, y, tracks, x, y))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("❌ Database Error:", e)
        return jsonify({"message": "Database insert failed", "details": str(e)}), 500


    return jsonify({"message": "Branch added successfully!"})


# ---------- API (عرض كل الفروع من قاعدة البيانات) ----------
@app.route("/get_branches")
def get_branches():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("""
            SELECT id, name, tracks, ST_X(geom), ST_Y(geom)
            FROM branches
            ORDER BY id ASC;
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()

        branches = []
        for r in rows:
            branches.append({
                "id": r[0],
                "name": r[1],
                "tracks": r[2],
                "x": r[3],
                "y": r[4]
            })
        return jsonify(branches)
    except Exception as e:
        return jsonify({"message": "Database read error", "details": str(e)}), 500


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)
