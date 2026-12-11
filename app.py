import csv
import io
import random
import sqlite3
from datetime import datetime
from flask import Flask, request, redirect, url_for, render_template, Response

app = Flask(__name__)
DB = "tatitneft.db"

CATS = {
    "Сервисы АЗС": "https://unsplash.com",
    "1С и АСУ": "https://unsplash.com",
    "TANECO": "https://unsplash.com",
    "Корп. ПО": "https://unsplash.com",
}

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = db()
    conn.execute("CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT, category TEXT, name TEXT, description TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER, author TEXT, rating INTEGER, comment TEXT, reply TEXT DEFAULT '', likes INTEGER DEFAULT 0, created_at TEXT, FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE)")
    if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        conn.executemany("INSERT INTO products (code, category, name, description) VALUES (?, ?, ?, ?)", [
            ("TIT-01", "Сервисы АЗС", "Мобильное приложение АЗС Татнефть", "Бесконтактная заправка и бонусная карта"),
            ("TIT-02", "1С и АСУ", "Модуль 1С:УАТ Нефтесервис", "Учёт путевых листов, ГСМ и спецтехники"),
            ("TIT-03", "TANECO", "Моторное масло TANECO Premium 5W-40", "Синтетическое моторное масло"),
            ("TIT-04", "Корп. ПО", "Корпоративный портал ИТ-поддержки", "Единое окно заявок сотрудников ТатИТнефть"),
        ])
        conn.executemany("INSERT INTO reviews (product_id, author, rating, comment, reply, likes, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)", [
            (1, "Рустем Галеев", 5, "Удобно заправляться не выходя из машины.", "Благодарим за отзыв!", 5, "10.12.2026"),
            (1, "Елена Соколова", 4, "Отличное приложение, бонусы приходят сразу.", "", 2, "09.12.2026"),
            (2, "Марат Хабибуллин", 5, "Обработка путевых листов ускорилась в 3 раза.", "", 7, "08.12.2026"),
            (3, "Дмитрий Волков", 5, "Отличный запуск двигателя в сильные морозы.", "", 6, "07.12.2026"),
            (4, "Алина Миннуллина", 5, "Понятный интерфейс, заявки решаются быстро.", "Спасибо за оценку!", 3, "11.12.2026"),
        ])
    conn.commit()
    conn.close()

@app.route("/")
def index():
    theme = request.args.get("theme", "dark")
    cat = request.args.get("cat", "all")
    q = request.args.get("q", "").strip()
    sort = request.args.get("sort", "id")
    pid = request.args.get("pid", type=int)
    conn = db()
    all_p = conn.execute("SELECT id, name FROM products").fetchall()
    cstats = []
    for k, img in CATS.items():
        row = conn.execute("SELECT COUNT(r.id) cnt, COALESCE(ROUND(AVG(r.rating),1),0.0) avg FROM products p LEFT JOIN reviews r ON p.id=r.product_id WHERE p.category=?", (k,)).fetchone()
        cstats.append({"name": k, "img": img, "cnt": row["cnt"], "avg": row["avg"]})

    sql = "SELECT p.*, COALESCE(ROUND(AVG(r.rating),1),0.0) avg, COUNT(r.id) cnt FROM products p LEFT JOIN reviews r ON p.id=r.product_id WHERE 1=1"
    prm = []
    if cat != "all":
        sql += " AND p.category=?"
        prm.append(cat)
    if q:
        sql += " AND (p.name LIKE ? OR p.code LIKE ?)"
        prm.extend([f"%{q}%", f"%{q}%"])
    sql += " GROUP BY p.id ORDER BY " + ("avg DESC" if sort == "rate" else ("cnt DESC" if sort == "revs" else "p.id ASC"))
    prods = conn.execute(sql, prm).fetchall()

    rsql = "SELECT r.*, p.name pname FROM reviews r JOIN products p ON r.product_id=p.id" + (" WHERE r.product_id=?" if pid else "") + " ORDER BY r.id DESC"
    revs = conn.execute(rsql, [pid] if pid else []).fetchall()
    t = conn.execute("SELECT (SELECT COUNT(*) FROM products) p, COUNT(*) r, COALESCE(ROUND(AVG(rating),1),0.0) avg, SUM(CASE WHEN reply!='' THEN 1 ELSE 0 END) rep FROM reviews").fetchone()
    conn.close()return render_template("index.html", prods=prods, all_p=all_p, revs=revs, cstats=cstats, cats=list(CATS.keys()), totals={"p": t["p"], "r": t["r"], "avg": t["avg"], "rep": t["rep"] or 0}, theme=theme, cat=cat, q=q, sort=sort, pid=pid)

@app.route("/add_p", methods=["POST"])
def add_p():
    conn = db()
    n = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] + 1
    conn.execute("INSERT INTO products (code,category,name,description) VALUES (?,?,?,?)", (f"TIT-0{n}", request.form["category"], request.form["name"], request.form["description"]))
    conn.commit()
    conn.close()
    return redirect(url_for("index", theme=request.form.get("theme", "dark")))

@app.route("/del_p/<int:pid>", methods=["POST"])
def del_p(pid):
    conn = db()
    conn.execute("DELETE FROM products WHERE id=?", (pid,))
    conn.commit()
    conn.close()
    return redirect(url_for("index", theme=request.form.get("theme", "dark")))

@app.route("/add_r", methods=["POST"])
def add_r():
    conn = db()
    conn.execute("INSERT INTO reviews (product_id,author,rating,comment,created_at) VALUES (?,?,?,?,?)", (int(request.form["product_id"]), request.form["author"], int(request.form["rating"]), request.form["comment"], datetime.now().strftime("%d.%m.%Y")))
    conn.commit()
    conn.close()
    return redirect(url_for("index", theme=request.form.get("theme", "dark")))

@app.route("/rep_r/<int:rid>", methods=["POST"])
def rep_r(rid):
    conn = db()
    conn.execute("UPDATE reviews SET reply=? WHERE id=?", (request.form["reply"], rid))
    conn.commit()
    conn.close()
    return redirect(url_for("index", theme=request.form.get("theme", "dark")))

@app.route("/lk_r/<int:rid>", methods=["POST"])
def lk_r(rid):
    conn = db()
    conn.execute("UPDATE reviews SET likes=likes+1 WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return redirect(url_for("index", theme=request.form.get("theme", "dark")))

@app.route("/del_r/<int:rid>", methods=["POST"])
def del_r(rid):
    conn = db()
    conn.execute("DELETE FROM reviews WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return redirect(url_for("index", theme=request.form.get("theme", "dark")))

@app.route("/sim")
def sim():
    conn = db()
    ps = conn.execute("SELECT id FROM products").fetchall()
    if ps:
        conn.execute("INSERT INTO reviews (product_id,author,rating,comment,created_at) VALUES (?,?,?,?,?)", (random.choice(ps)["id"], random.choice(["Айрат Сафин", "Гульназ Валиева", "Ильдар Закиров"]), 5, "Стабильная работа после обновления.", datetime.now().strftime("%d.%m.%Y")))
    conn.commit()
    conn.close()
    return redirect(url_for("index", theme=request.args.get("theme", "dark")))

@app.route("/reset")
def reset():
    conn = db()
    conn.execute("DROP TABLE IF EXISTS reviews")
    conn.execute("DROP TABLE IF EXISTS products")
    conn.commit()
    conn.close()
    init_db()
    return redirect(url_for("index", theme=request.args.get("theme", "dark")))

@app.route("/csv")
def export_csv():
    conn = db()
    rows = conn.execute("SELECT p.code, p.name, p.category, COALESCE(ROUND(AVG(r.rating),1),0.0) avg, COUNT(r.id) cnt FROM products p LEFT JOIN reviews r ON p.id=r.product_id GROUP BY p.id").fetchall()
    conn.close()
    out = io.StringIO()
    w = csv.writer(out, delimiter=";")
    w.writerow(["Код", "Наименование", "Категория", "Рейтинг", "Отзывы"])
    for r in rows:
        w.writerow([r["code"], r["name"], r["category"], r["avg"], r["cnt"]])
    return Response("\ufeff" + out.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment;filename=tatitneft.csv"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
document.getElementById("revList").innerHTML = l.slice().reverse().map(v => {
    const pr = p.find(x => x.id === v.pid), rp = v.rep ? `<div class="rep"><b>Ответ ТатИТнефть:</b> ${v.rep}</div>` : "";
    return `<div class="rev"><div style="display:flex;justify-content:space-between"><b>${v.a}</b><div><b style="color:#F59E0B">${v.rt} ★</b> <button class="pill" style="padding:2px 7px;color:#EF4444" onclick="delR(${v.id})">✕</button></div></div><small style="color:var(--pri)">${pr ? pr.name : ""} • ${v.dt}</small><p style="margin:6px 0;font-size:13.5px">${v.t}</p>${rp}<div style="display:flex;gap:6px;margin-top:6px"><button class="pill" style="padding:3px 9px" onclick="lkR(${v.id})">👍 ${v.lk || 0}</button><button class="pill" style="padding:3px 9px" onclick="openRep(${v.id})">Ответить</button></div></div>`;
  }).join("");
}

draw();
