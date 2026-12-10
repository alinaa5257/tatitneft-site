import json, os, threading, webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

DB = "tatitneft.json"
INIT = {
    "p": [
        {"id": 1, "cat": "Сервисы АЗС", "name": "Мобильное приложение АЗС Татнефть", "desc": "Бесконтактная заправка и бонусная карта."},
        {"id": 2, "cat": "1С и АСУ", "name": "Модуль 1С:УАТ Нефтесервис", "desc": "Учёт путевых листов, ГСМ и мониторинг техники."},
        {"id": 3, "cat": "TANECO", "name": "Моторное масло TANECO Premium 5W-40", "desc": "Синтетическое моторное масло для двигателей."},
        {"id": 4, "cat": "Корп. ПО", "name": "Корпоративный портал ИТ-поддержки", "desc": "Единое окно обращений сотрудников Татнефть."}
    ],
    "r": [
        {"pid": 1, "a": "Рустем Галеев", "rt": 5, "t": "Удобно заправляться не выходя из машины.", "dt": "02.12.2026"},
        {"pid": 1, "a": "Елена Соколова", "rt": 4, "t": "Отличное приложение, бонусы приходят сразу.", "dt": "05.12.2026"},
        {"pid": 2, "a": "Марат Хабибуллин", "rt": 5, "t": "Обработка путевых листов ускорилась в 3 раза.", "dt": "28.11.2026"},
        {"pid": 3, "a": "Дмитрий Волков", "rt": 5, "t": "Отличный запуск двигателя в морозы.", "dt": "01.12.2026"},
        {"pid": 4, "a": "Алина Миннуллина", "rt": 5, "t": "Понятный интерфейс, заявки решаются быстро.", "dt": "07.12.2026"}
    ]
}

def read_db():
    if os.path.exists(DB):
        with open(DB, "r", encoding="utf-8") as f: return json.load(f)
    write_db(INIT)
    return INIT

def write_db(d):
    with open(DB, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)

PAGE = """<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><title>ООО ТатИТнефть</title>
<style>
body{font-family:Arial;background:#F4F6F9;color:#1E293B;margin:0}
.top{background:#fff;padding:15px 30px;border-bottom:3px solid #007A3D;display:flex;justify-content:space-between;align-items:center}
.wrap{max-width:1100px;margin:20px auto;padding:0 15px}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:15px;margin-bottom:20px}
.kpi,.box{background:#fff;padding:18px;border-radius:10px;border:1px solid #E2E8F0}
.grid{display:grid;grid-template-columns:1.5fr 1fr;gap:20px}
button{background:#007A3D;color:#fff;border:none;padding:8px 14px;border-radius:6px;cursor:pointer;font-weight:bold}
button.sec{background:#E2E8F0;color:#1E293B}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{padding:10px 6px;border-bottom:1px solid #E2E8F0;text-align:left}
.badge{background:#E6F4EC;color:#007A3D;padding:3px 8px;border-radius:10px;font-weight:bold}
.rev{background:#F8FAFC;border:1px solid #E2E8F0;padding:10px;border-radius:8px;margin-bottom:8px}
.modal{display:none;position:fixed;inset:0;background:rgba(0,0,0,0.5);justify-content:center;align-items:center}
.mcard{background:#fff;padding:20px;border-radius:10px;width:360px}
input,select,textarea{width:100%;padding:8px;margin:5px 0 10px;border:1px solid #CBD5E1;border-radius:6px;box-sizing:border-box}
</style></head><body>
<div class="top"><b style="color:#007A3D;font-size:18px">ООО «ТатИТнефть» | Модуль карточек и отзывов</b>
<button onclick="document.getElementById('mA').style.display='flex'">+ Добавить карточку</button></div>
<div class="wrap"><div class="kpis">
<div class="kpi"><small>Всего карточек</small><h2 id="k1" style="margin:5px 0">0</h2></div>
<div class="kpi"><small>Средний рейтинг</small><h2 id="k2" style="margin:5px 0">0.0 ★</h2></div>
<div class="kpi"><small>Всего отзывов</small><h2 id="k3" style="margin:5px 0">0</h2></div>
</div><div class="grid"><div class="box"><h3 style="margin-top:0">Карточки продуктов</h3>
<input id="q" placeholder="Поиск..." oninput="draw()">
<table><thead><tr><th>Название</th><th>Категория</th><th>Рейтинг</th><th>Отзывы</th><th></th></tr></thead><tbody id="tb"></tbody></table></div>
<div class="box"><h3 id="rt" style="margin-top:0">Отзывы</h3><div id="rl" style="max-height:380px;overflow-y:auto"></div></div></div></div>
<div class="modal" id="mR"><div class="mcard"><h3>Оставить отзыв</h3>
<input id="ra" placeholder="Ваше имя"><select id="rr"><option value="5">5 ★</option><option value="4">4 ★</option><option value="3">3 ★</option><option value="2">2 ★</option><option value="1">1 ★</option></select>
<textarea id="rx" rows="3" placeholder="Комментарий..."></textarea>
<button onclick="addR()">Опубликовать</button> <button class="sec" onclick="cls()">Отмена</button></div></div>
<div class="modal" id="mA"><div class="mcard"><h3>Новая карточка</h3>
<input id="pn" placeholder="Название"><select id="pc"><option>Сервисы АЗС</option><option>1С и АСУ</option><option>TANECO</option><option>Корп. ПО</option></select>
<textarea id="pd" rows="2" placeholder="Описание"></textarea>
<button onclick="addP()">Создать</button> <button class="sec" onclick="cls()">Отмена</button></div></div>
<script>
let db={p:[],r:[]}, cur=null;
async function load(){db=await(await fetch('/api')).json();draw();}
function st(id){const l=db.r.filter(x=>x.pid===id);return l.length?{a:(l.reduce((s,x)=>s+x.rt,0)/l.length).toFixed(1),c:l.length}:{a:0,c:0};}
function draw(){
document.getElementById('k1').innerText=db.p.length;document.getElementById('k3').innerText=db.r.length;
const s=db.r.reduce((a,b)=>a+b.rt,0);document.getElementById('k2').innerText=(db.r.length?(s/db.r.length).toFixed(1):'0.0')+' ★';
const q=document.getElementById('q').value.toLowerCase();
document.getElementById('tb').innerHTML=db.p.filter(p=>p.name.toLowerCase().includes(q)).map(p=>{const x=st(p.id);return `<tr><td><b>${p.name}</b><br><small>${p.desc}</small></td><td>${p.cat}</td><td><span class="badge">${x.c?x.a+' ★':'—'}</span></td><td>${x.c}</td><td><button class="sec" onclick="opR(${p.id})">+ Отзыв</button></td></tr>`;}).join('');
const l=cur?db.r.filter(x=>x.pid===cur):db.r;
document.getElementById('rl').innerHTML=l.slice().reverse().map(r=>`<div class="rev"><b>${r.a}</b> — <b style="color:#F59E0B">${r.rt} ★</b><p style="margin:4px 0">${r.t}</p><small>${r.dt}</small></div>`).join('');
}
function opR(id){cur=id;document.getElementById('mR').style.display='flex';draw();}
function cls(){document.getElementById('mR').style.display='none';document.getElementById('mA').style.display='none';}
async function addR(){const t=document.getElementById('rx').value.trim();if(!t)return;await fetch('/rev',{method:'POST',body:JSON.stringify({pid:cur,a:document.getElementById('ra').value||'Сотрудник',rt:+document.getElementById('rr').value,t:t})});document.getElementById('rx').value='';cls();load();}
async function addP(){const n=document.getElementById('pn').value.trim();if(!n)return;await fetch('/prod',{method:'POST',body:JSON.stringify({name:n,cat:document.getElementById('pc').value,desc:document.getElementById('pd').value||'Описание'})});document.getElementById('pn').value='';cls();load();}
load();
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        if self.path == "/api":
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(read_db(), ensure_ascii=False).encode("utf-8"))
        else:
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(PAGE.encode("utf-8"))
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
        db = read_db()
        if self.path == "/rev": db["r"].append({"pid": d["pid"], "a": d["a"], "rt": d["rt"], "t": d["t"], "dt": datetime.now().strftime("%d.%m.%Y")})
        if self.path == "/prod": db["p"].append({"id": len(db["p"])+1, "cat": d["cat"], "name": d["name"], "desc": d["desc"]})
        write_db(db)
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a): pass

srv = HTTPServer(("127.0.0.1", 8085), Handler)
threading.Timer(1.0, lambda: webbrowser.open("http://127.0.0.1:8085")).start()
srv.serve_forever()
