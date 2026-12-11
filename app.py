const catMeta = {
  "Сервисы АЗС": {ic: "⛽  ", img: "https://unsplash.com"},
  "1С и АСУ": {ic: "⚙️  ", img: "https://unsplash.com"},
  "TANECO": {ic: "🛢️  ", img: "https://unsplash.com"},
  "Корп. ПО": {ic: "💻  ", img: "https://unsplash.com"}
};

const iP = [
  {id: 1, code: "TIT-01", cat: "Сервисы АЗС", name: "Мобильное приложение АЗС Татнефть", desc: "Бесконтактная оплата топлива и бонусная программа"},
  {id: 2, code: "TIT-02", cat: "1С и АСУ", name: "Модуль 1С:УАТ Нефтесервис", desc: "Учёт путевых листов, ГСМ и мониторинг спецтехники"},
  {id: 3, code: "TIT-03", cat: "TANECO", name: "Моторное масло TANECO Premium 5W-40", desc: "Синтетическое моторное масло для двигателей"},
  {id: 4, code: "TIT-04", cat: "Корп. ПО", name: "Корпоративный портал ИТ-поддержки", desc: "Единое окно заявок сотрудников ООО ТатИТнефть"}
];const iR = [
  {id: 101, pid: 1, a: "Рустем Галеев", rt: 5, t: "Удобно заправляться не выходя из машины, бонусы начисляются мгновенно.", dt: "11.12.2026", lk: 4, rep: "Благодарим за отзыв!"},
  {id: 102, pid: 1, a: "Елена Соколова", rt: 4, t: "Отличное приложение, работает стабильно на всех АЗС.", dt: "10.12.2026", lk: 2, rep: ""},
  {id: 103, pid: 2, a: "Марат Хабибуллин", rt: 5, t: "Обработка путевых листов ускорилась в 3 раза.", dt: "09.12.2026", lk: 7, rep: ""},
  {id: 104, pid: 3, a: "Дмитрий Волков", rt: 5, t: "Отличный запуск двигателя в сильные морозы.", dt: "08.12.2026", lk: 5, rep: ""},
  {id: 105, pid: 4, a: "Алина Миннуллина", rt: 5, t: "Понятный интерфейс, ИТ-заявки решаются очень быстро.", dt: "07.12.2026", lk: 3, rep: "Спасибо за оценку!"}
];

let p = JSON.parse(localStorage.getItem("tit_idx_p")) || JSON.parse(JSON.stringify(iP));
let r = JSON.parse(localStorage.getItem("tit_idx_r")) || JSON.parse(JSON.stringify(iR));
let cur = null, catF = "Все", rVal = 5, repId = null;
function msg(t) {
  const e = document.getElementById("toast");
  e.textContent = t;
  e.style.display = "block";
  setTimeout(() => e.style.display = "none", 2200);
}
function setTheme(t, el) {
  document.body.className = t;
  document.querySelectorAll("#themeBar .pill").forEach(b => b.classList.remove("on"));
  if (el) el.classList.add("on");
}
function pStar(v) {
  rVal = v;
  document.querySelectorAll("#sBox span").forEach(s => s.classList.toggle("on", +s.dataset.v <= v));
}
function save() {
  localStorage.setItem("tit_idx_p", JSON.stringify(p));
  localStorage.setItem("tit_idx_r", JSON.stringify(r));
}
function st(id) {
  const l = r.filter(x => x.pid === id);
  return l.length ? {a: Number((l.reduce((s, x) => s + x.rt, 0) / l.length).toFixed(1)), c: l.length} : {a: 0, c: 0};
}function openModal(id) { document.getElementById(id).style.display = "flex"; }
function cls() { ["mR", "mP", "mRep"].forEach(id => document.getElementById(id).style.display = "none"); }
function openRev(id) {
  if (!p.length) return;
  cur = id; pStar(5);
  const pr = p.find(x => x.id === id);
  document.getElementById("mRT").textContent = "Отзыв: " + (pr ? pr.name : "");
  openModal("mR");
}
function openRep(id) {
  repId = id;
  const v = r.find(x => x.id === id);
  document.getElementById("repT").value = v ? (v.rep || "") : "";
  openModal("mRep");
}
function delP(id) {if (!confirm("Удалить карточку?")) return;
  p = p.filter(z => z.id !== id);
  r = r.filter(z => z.pid !== id);
  if (cur === id) cur = null;
  save(); draw(); msg("Карточка удалена");
}
function delR(id) {
  r = r.filter(z => z.id !== id);
  save(); draw(); msg("Отзыв удалён");
}
function lkR(id) {
  const v = r.find(x => x.id === id);
  if (v) v.lk = (v.lk || 0) + 1;
  save(); draw();
}
function saveRep() {
  const v = r.find(x => x.id === repId);
  if (v) v.rep = document.getElementById("repT").value.trim();
  save(); cls(); draw(); msg("Ответ сохранён");
}
function expCSV() {
  let c = "\uFEFFКод;Наименование;Категория;Рейтинг;Отзывы\n";
  p.forEach(i => { const x = st(i.id); c += i.code + ";" + i.name + ";" + i.cat + ";" + x.a + ";" + x.c + "\n"; });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([c], {type: "text/csv;charset=utf-8;"}));
  a.download = "tatitneft_report.csv";
  a.click();
  msg("Отчёт Excel скачан");
}
function simRev() {
  if (!p.length) return;
  const pr = p[Math.floor(Math.random() * p.length)];
  const names = ["Айрат Сафин", "Гульназ Валиева", "Ильдар Закиров"];
  r.push({id: Date.now(), pid: pr.id, a: names[Math.floor(Math.random() * names.length)], rt: 5, t: "Интеграция работает отлично, данные обновляются сразу.", dt: new Date().toLocaleDateString("ru-RU"), lk: 0, rep: ""});
  save(); draw(); msg("Добавлен отзыв к «" + pr.name + "»");
}
function addR() {
  const t = document.getElementById("rx").value.trim();
  if (!t) return alert("Введите текст отзыва");
  r.push({id: Date.now(), pid: cur, a: document.getElementById("ra").value.trim() || "Сотрудник Татнефть", rt: rVal, t: t, dt: new Date().toLocaleDateString("ru-RU"), lk: 0, rep: ""});
  save(); document.getElementById("rx").value = ""; cls(); draw(); msg("Отзыв опубликован!");
}
function addP() {
  const n = document.getElementById("pn").value.trim();
  if (!n) return alert("Введите название");
  p.push({id: Date.now(), code: "TIT-0" + (p.length + 1), cat: document.getElementById("pc").value, name: n, desc: document.getElementById("pd").value.trim() || "Сервис компании"});
  save(); document.getElementById("pn").value = ""; document.getElementById("pd").value = ""; cls(); draw(); msg("Карточка добавлена!");
}
function rst() {
  localStorage.removeItem("tit_idx_p");
  localStorage.removeItem("tit_idx_r");
  p = JSON.parse(JSON.stringify(iP));
  r = JSON.parse(JSON.stringify(iR));
  cur = null; catF = "Все"; draw(); msg("Данные сброшены");
}

function draw() {
  const cp = document.getElementById("catPills");
  cp.innerHTML = "";
  ["Все", ...Object.keys(catMeta)].forEach(c => {
    const b = document.createElement("button");
    b.className = "pill" + (catF === c ? " on" : "");
    b.textContent = c;
    b.onclick = () => { catF = c; draw(); };
    cp.append(b);
  });

  const q = document.getElementById("q").value.toLowerCase();
  const sb = document.getElementById("srt").value;
  let items = p.filter(i => (catF === "Все" || i.cat === catF) && (i.name.toLowerCase().includes(q) || (i.code || "").toLowerCase().includes(q))).map(i => ({...i, st: st(i.id)}));
  if (sb === "rate") items.sort((a, b) => b.st.a - a.st.a);
  if (sb === "revs") items.sort((a, b) => b.st.c - a.st.c);
  document.getElementById("cntLbl").textContent = items.length + " записей";

  const pl = document.getElementById("prodList");
  pl.innerHTML = "";
  items.forEach(i => {
    const m = catMeta[i.cat] || catMeta["Корп. ПО"], x = i.st;
    const card = document.createElement("div");
    card.className = "pcard" + (cur === i.id ? " active" : "");
    card.onclick = () => { cur = i.id; draw(); };

    const cov = document.createElement("div");
    cov.className = "pcover";
    cov.style.backgroundImage = 'linear-gradient(180deg,rgba(0,0,0,.2),rgba(0,0,0,.8)),url("' + m.img + '")';
    const tag = document.createElement("span");
    tag.style.cssText = "background:rgba(0,0,0,.55);padding:2px 7px;border-radius:6px;font-size:11px";tag.textContent = i.code + " • " + m.ic + " " + i.cat;
    cov.append(tag);

    const bd = document.createElement("div");
    bd.className = "pbody";
    const nm = document.createElement("b");
    nm.textContent = i.name;
    const ds = document.createElement("p");
    ds.style.cssText = "font-size:12px;color:var(--muted);margin:5px 0 10px";
    ds.textContent = i.desc;

    const r1 = document.createElement("div");
    r1.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-bottom:8px";
    const bdg = document.createElement("span");
    bdg.className = "badge";
    bdg.textContent = x.c ? x.a + " ★" : "—";
    const cnt = document.createElement("small");
    cnt.style.color = "var(--muted)";
    cnt.textContent = "Отзывов: " + x.c;
    r1.append(bdg, cnt);

    const btns = document.createElement("div");
    btns.style.cssText = "display:flex;gap:5px";
    const b1 = document.createElement("button");
    b1.className = "pill";
    b1.style.cssText = "flex:1;padding:4px 8px";
    b1.textContent = "+ Отзыв";
    b1.onclick = e => { e.stopPropagation(); openRev(i.id); };
    const b2 = document.createElement("button");
    b2.className = "pill";
    b2.style.cssText = "padding:4px 8px;color:#EF4444";
    b2.textContent = "✕";
    b2.onclick = e => { e.stopPropagation(); delP(i.id); };
    btns.append(b1, b2);

    bd.append(nm, ds, r1, btns);
    card.append(cov, bd);
    pl.append(card);
  });

  const cg = document.getElementById("catGrid");
  cg.innerHTML = "";
  Object.keys(catMeta).forEach(c => {
    const m = catMeta[c], cIds = p.filter(x => x.cat === c).map(x => x.id), cr = r.filter(x => cIds.includes(x.pid));
    const avg = cr.length ? (cr.reduce((a, b) => a + b.rt, 0) / cr.length).toFixed(1) : "0.0";
    const pct = Math.round((Number(avg) / 5) * 100);

    const cd = document.createElement("div");
    cd.className = "ccard" + (catF === c ? " active" : "");
    cd.style.backgroundImage = 'url("' + m.img + '")';
    cd.onclick = () => { catF = catF === c ? "Все" : c; draw(); };

    const sm = document.createElement("small");
    sm.style.cssText = "text-transform:uppercase;font-weight:bold";
    sm.textContent = m.ic + " " + c;

    const bot = document.createElement("div");
    const big = document.createElement("div");
    big.style.cssText = "font-size:24px;font-weight:800";
    big.textContent = avg + " ★";
    const sub = document.createElement("small");

sub.textContent = cr.length + " отзывов в категории";
const pb = document.createElement("div");
pb.className = "pbar";
const pf = document.createElement("div");
pf.className = "pfill";
pf.style.width = pct + "%";
pb.append(pf);
bot.append(big, sub, pb);
cd.append(sm, bot);
cg.append(cd);
});
document.getElementById("k1").textContent = p.length;
document.getElementById("k4").textContent = r.length;
const allAvg = r.length ? (r.reduce((a, b) => a + b.rt, 0) / r.length).toFixed(1) : "0.0";
document.getElementById("k2").textContent = allAvg + " ★";
const sorted = [...p.map(i => ({...i, st: st(i.id)}))].sort((a, b) => b.st.a - a.st.a);
if (sorted.length && sorted[0].st.c) {
document.getElementById("k3").textContent = sorted[0].name;
document.getElementById("k3s").textContent = sorted[0].st.a + " ★ (" + sorted[0].st.c + " отз.)";
} else {
document.getElementById("k3").textContent = "—";
document.getElementById("k3s").textContent = "Нет оценок";
}
const ap = p.find(x => x.id === cur);
document.getElementById("rt").textContent = ap ? "Отзывы: " + ap.name : "Все отзывы";
document.getElementById("bAll").style.display = ap ? "inline-block" : "none";
let l = cur ? r.filter(x => x.pid === cur) : r;
const rf = document.getElementById("rF").value;
if (rf === "pos") l = l.filter(x => x.rt >= 4);
if (rf === "crit") l = l.filter(x => x.rt <= 3);
const rl = document.getElementById("revList");
rl.innerHTML = "";
l.slice().reverse().forEach(v => {
const pr = p.find(x => x.id === v.pid);const dv = document.createElement("div");
dv.className = "rev";
const hd = document.createElement("div");
hd.style.cssText = "display:flex;justify-content:space-between";
const au = document.createElement("b");
au.textContent = v.a;
const rb = document.createElement("div");
const stB = document.createElement("b");
stB.style.color = "#F59E0B";
stB.textContent = v.rt + " ★ ";
const dl = document.createElement("button");
dl.className = "pill";
dl.style.cssText = "padding:2px 7px;color:#EF4444";
dl.textContent = "✕";
dl.onclick = () => delR(v.id);
rb.append(stB, dl);
hd.append(au, rb);
const sm = document.createElement("small");
sm.style.color = "var(--pri)";
sm.textContent = (pr ? pr.name : "") + " • " + v.dt;
const tx = document.createElement("p");
tx.style.cssText = "margin:6px 0;font-size:13.5px";
tx.textContent = v.t;
dv.append(hd, sm, tx);
if (v.rep) {
const rp = document.createElement("div");
rp.className = "rep";
const rpB = document.createElement("b");
rpB.textContent = "Ответ ТатИТнефть: ";
rp.append(rpB, document.createTextNode(v.rep));
dv.append(rp);
}
const ft = document.createElement("div");
ft.style.cssText = "display:flex;gap:6px;margin-top:6px";
const lkB = document.createElement("button");
lkB.className = "pill";
lkB.style.padding = "3px 9px";
lkB.textContent = "👍 " + (v.lk || 0);
lkB.onclick = () => lkR(v.id);
const rpB = document.createElement("button");
rpB.className = "pill";
rpB.style.padding = "3px 9px";
rpB.textContent = "Ответить";
rpB.onclick = () => openRep(v.id);
ft.append(lkB, rpB);
dv.append(ft);
rl.append(dv);
});
}
draw();
window.draw = () => {
  $("catPills").innerHTML = ["Все", ...Object.keys(catMeta)].map(c => '<button class="pill ' + (catF === c ? 'on' : '') + '" onclick="catF=\'' + c + '\';draw()">' + c + '</button>').join("");
  const q = $("q").value.toLowerCase(), sb = $("srt") ? $("srt").value : "def";
  let items = p.filter(i => (catF === "Все" || i.cat === catF) && i.name.toLowerCase().includes(q)).map(i => ({...i, st: st(i.id)}));
  if (sb === "rate") items.sort((a, b) => b.st.a - a.st.a);
  if (sb === "revs") items.sort((a, b) => b.st.c - a.st.c);
  if ($("cntLbl")) $("cntLbl").textContent = items.length + " шт.";
  $("prodList").innerHTML = items.map(i => {
    const m = catMeta[i.cat] || catMeta["Корп. ПО"], x = i.st;
    return '<div class="pcard ' + (cur === i.id ? 'active' : '') + '" onclick="cur=' + i.id + ';draw()"><div class="pcover" style="background-image:linear-gradient(transparent,rgba(0,0,0,.8)),url(\'' + m.img + '\')"><span style="background:rgba(0,0,0,.6);padding:2px 6px;border-radius:5px;font-size:11px">' + m.ic + ' ' + i.cat + '</span></div><div class="pbody"><b>' + i.name + '</b><p style="font-size:12px;color:var(--muted);margin:4px 0">' + i.desc + '</p><div style="display:flex;justify-content:space-between;margin:6px 0"><span class="badge">' + (x.c ? x.a + ' ★' : '—') + '</span><small>Отзывов: ' + x.c + '</small></div><button class="pill" onclick="event.stopPropagation();openRev(' + i.id + ')">+ Отзыв</button> <button class="pill" style="color:#EF4444" onclick="event.stopPropagation();delP(' + i.id + ')">✕</button></div></div>';
  }).join("");
  $("catGrid").innerHTML = Object.keys(catMeta).map(c => {
    const m = catMeta[c], cIds = p.filter(x => x.cat === c).map(x => x.id), cr = r.filter(x => cIds.includes(x.pid));
    const avg = cr.length ? (cr.reduce((a, b) => a + b.rt, 0) / cr.length).toFixed(1) : "0.0";
    return '<div class="ccard ' + (catF === c ? 'active' : '') + '" style="background-image:url(\'' + m.img + '\')" onclick="catF=catF===\'' + c + '\'?\'Все\':\'' + c + '\';draw()"><small>' + m.ic + ' ' + c + '</small><div><div style="font-size:22px;font-weight:bold">' + avg + ' ★</div><small>' + cr.length + ' отзывов</small></div></div>';
  }).join("");
  $("k1").textContent = p.length; $("k4").textContent = r.length;
  $("k2").textContent = (r.length ? (r.reduce((a, b) => a + b.rt, 0) / r.length).toFixed(1) : "0.0") + " ★";
  const top = [...items].sort((a, b) => b.st.a - a.st.a)[0];
  $("k3").textContent = (top && top.st.c) ? top.name : "—";
  const ap = p.find(x => x.id === cur);
  $("rt").textContent = ap ? "Отзывы: " + ap.name : "Все отзывы";
  $("bAll").style.display = ap ? "inline-block" : "none";
  $("revList").innerHTML = (cur ? r.filter(x => x.pid === cur) : r).slice().reverse().map(v => {
    const pr = p.find(x => x.id === v.pid), rp = v.rep ? '<div class="rep"><b>Ответ:</b> ' + v.rep + '</div>' : '';
    return '<div class="rev"><div style="display:flex;justify-content:space-between"><b>' + v.a + '</b><span><b style="color:#F59E0B">' + v.rt + ' ★</b> <button class="pill" onclick="delR(' + v.id + ')">✕</button></span></div><small style="color:var(--pri)">' + (pr ? pr.name : '') + '</small><p style="margin:5px 0">' + v.t + '</p>' + rp + '<button class="pill" onclick="lkR(' + v.id + ')">👍 ' + (v.lk || 0) + '</button> <button class="pill" onclick="openRep(' + v.id + ')">Ответить</button></div>';
  }).join("");
};
draw();
  
