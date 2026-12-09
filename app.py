import json
import os
from flask import Flask, Response, send_from_directory

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MANIFEST = {
    "id": "/?v=3",
    "name": "نُوا | برنامه‌ریز من",
    "short_name": "نُوا",
    "start_url": "/?v=3",
    "scope": "/",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": "#f3efff",
    "theme_color": "#7651b5",
    "dir": "rtl",
    "lang": "fa",
    "icons": [
        {"src": "/static/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "/static/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "/static/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
    ]
}

SW_JS = """
const CACHE = "nova-v10";
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(["/", "/manifest.json"])).catch(() => {}));
  self.skipWaiting();
});
self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
  );
  self.clients.claim();
});
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.origin !== self.location.origin) return;
  if (e.request.mode === "navigate" || url.pathname === "/") {
    e.respondWith(
      fetch(e.request).then(resp => {
        if (resp.ok) { const clone = resp.clone(); caches.open(CACHE).then(c => c.put(e.request, clone)).catch(() => {}); }
        return resp;
      }).catch(() => caches.match(e.request).then(r => r || caches.match("/")))
    );
  } else {
    e.respondWith(
      caches.match(e.request).then(r => r || fetch(e.request).then(resp => {
        if (resp.ok) { const clone = resp.clone(); caches.open(CACHE).then(c => c.put(e.request, clone)).catch(() => {}); }
        return resp;
      }))
    );
  }
});
self.addEventListener("notificationclick", e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({type: "window"}).then(cs => {
    for (const c of cs) { if (c.url.includes(self.location.origin) && "focus" in c) return c.focus(); }
    if (clients.openWindow) return clients.openWindow("/");
  }));
});
"""

TEMPLATE = r"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#7651b5">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="نُوا">
<link rel="icon" type="image/png" href="/static/icon-192.png">
<link rel="apple-touch-icon" href="/static/icon-192.png">
<link rel="manifest" href="/manifest.json">
<title>نُوا | برنامه‌ریز من</title>
<style>
*{box-sizing:border-box;font-family:Tahoma,sans-serif}
:root{--accent:#7651b5;--accent-dark:#53358c;--accent-soft:#f0eafa;--accent-light:#eee8fa}
body{margin:0;padding:18px 15px 100px;background:#f3efff;color:#30234b;font-size:14px;color-scheme:light}
button,input,select,textarea{font-family:inherit}
button{cursor:pointer;border:0;-webkit-tap-highlight-color:transparent}
button:active{transform:scale(.97)}
.page{display:none;max-width:650px;margin:auto}
.page.active{display:block;animation:fadeIn .25s ease}
@keyframes fadeIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.header{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px}
.header h2,.section-title{color:var(--accent-dark)}
.header h2{margin:0}
.date-small{font-size:12px;color:#806da4}
.welcome{padding:25px 20px;border-radius:22px;color:white;background:linear-gradient(135deg,var(--accent),var(--accent-dark));margin-bottom:20px}
.welcome h2{margin:0 0 10px}.welcome p{margin:5px 0}
.card{background:white;border-radius:18px;padding:17px;margin-bottom:16px;box-shadow:0 3px 14px #60448b12}
.card h3{margin:0 0 14px;color:var(--accent-dark);font-size:16px}
.section-title{margin:22px 2px 12px;font-size:17px}
.task-item,.occasion-item,.habit-item{display:flex;align-items:center;gap:9px;padding:12px 9px;border-bottom:1px solid #eee9f7;font-size:13px;flex-wrap:wrap}
.task-item:last-child,.occasion-item:last-child,.habit-item:last-child{border-bottom:0}
.task-item span.text,.habit-name{flex:1;overflow-wrap:anywhere}
.task-item.done span.text{text-decoration:line-through;color:#aaa}
.delete-btn{background:#fff0f1;color:#d34d66;border-radius:9px;padding:7px 10px;font-size:12px;flex-shrink:0}
.edit-btn{background:#eee8fa;color:#6845a4;border-radius:9px;padding:7px 10px;font-size:12px;flex-shrink:0}
.empty{text-align:center;color:#a398b7;font-size:13px;padding:20px 10px;line-height:2}
.empty strong{display:block;font-size:20px;margin-bottom:6px;opacity:.8}
.primary-btn{width:100%;padding:14px;border-radius:13px;background:var(--accent);color:white;font-size:14px;margin-top:10px}
.type-choice{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.type-choice button{background:#f2edfc;color:#624493;padding:14px 5px;border-radius:15px;line-height:2;font-size:12px}
.type-choice .habit-choice{background:#e8f7f4;color:#238477}
.form-box{display:none;margin-top:15px}.form-box.show{display:block;animation:fadeIn .2s}
.form-box label{display:block;font-size:13px;margin:12px 0 8px;color:#61478c}
.form-box input[type=text],.preset-input-row input,.edit-input{width:100%;border:1px solid #e2d8f1;border-radius:12px;padding:13px;outline:0;font-size:14px;background:#fcfaff;color:#30234b}
.date-input{margin-top:8px;width:100%;padding:13px;border:1px solid #e2d8f1;border-radius:12px;background:#fcfaff;color:#60428f;text-align:right;font-size:13px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;transition:border-color .15s}
.date-input:active{border-color:var(--accent)}
.priority-select{position:relative;width:100%;margin-top:8px}
.priority-trigger{width:100%;padding:13px;border:1px solid #e2d8f1;border-radius:12px;background:#fcfaff;color:#60428f;font-size:14px;text-align:right;display:flex;justify-content:space-between;align-items:center}
.priority-arrow{font-size:12px;color:#9078b4}
.priority-menu{display:none;position:absolute;top:calc(100% + 6px);right:0;left:0;z-index:200;background:white;border:1px solid #e5dcf2;border-radius:13px;padding:6px;box-shadow:0 8px 25px #3e285425}
.priority-select.open .priority-menu{display:block}
.priority-option{display:flex;align-items:center;justify-content:space-between;width:100%;padding:13px;border-radius:9px;background:white;color:#60428f;font-size:13px;text-align:right}
.priority-option.selected{background:#eee7fa;color:#6845a4;font-weight:bold}
.priority-dot{width:9px;height:9px;border-radius:50%;display:inline-block;margin-left:8px}
.priority-normal{background:#3985e8}.priority-important{background:#269b68}.priority-urgent{background:#df4558}
.custom-select{position:relative;width:100%;margin-top:8px}
.custom-select-trigger{width:100%;padding:13px;border:1px solid #e2d8f1;border-radius:12px;background:#fcfaff;color:#60428f;font-size:14px;text-align:right;display:flex;justify-content:space-between;align-items:center;gap:8px}
.custom-select-trigger .cs-label{flex:1;text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.custom-select-trigger .cs-arrow{font-size:12px;color:#9078b4;transition:transform .15s}
.custom-select.open .custom-select-trigger{border-color:var(--accent)}
.custom-select.open .custom-select-trigger .cs-arrow{transform:rotate(180deg)}
.custom-select-menu{display:none;position:absolute;top:calc(100% + 6px);right:0;left:0;z-index:250;background:white;border:1px solid #e5dcf2;border-radius:13px;padding:6px;box-shadow:0 8px 25px #3e285425;max-height:260px;overflow-y:auto}
.custom-select.open .custom-select-menu{display:block;animation:popIn .15s ease}
.custom-select-option{display:flex;align-items:center;justify-content:space-between;width:100%;padding:13px;border-radius:9px;background:white;color:#60428f;font-size:13px;text-align:right;gap:8px}
.custom-select-option .cs-opt-label{flex:1;text-align:right}
.custom-select-option.selected{background:#eee7fa;color:#6845a4;font-weight:bold}
.custom-select-option .cs-tick{color:#6845a4;font-weight:bold;font-size:14px;width:16px;text-align:center}
body[data-theme="dark"] .custom-select-trigger{background:#332d42;color:#eee8fa;border-color:#514663}
body[data-theme="dark"] .custom-select-menu{background:#332d42;border-color:#514663}
body[data-theme="dark"] .custom-select-option{background:#332d42;color:#eee8fa}
body[data-theme="dark"] .custom-select-option.selected{background:#4a3f63;color:#fff}
body[data-theme="dark"] .custom-select-option .cs-tick{color:#d7c5ff}
.habit-days{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0}
.habit-day-option{display:flex!important;align-items:center;justify-content:center;gap:5px;background:#e8f7f4;color:#287f74;border-radius:10px;padding:10px 4px;font-size:11px!important;margin:0!important}
.habit-day-option input{accent-color:#29998b}
.habit-item{background:#f0faf8;border-radius:12px;margin:7px 0;color:#27877b;flex-wrap:wrap}
.habit-item .habit-check{accent-color:#29998b;width:18px;height:18px}
.habit-item.done .habit-name{text-decoration:line-through;color:#8aa9a4}
.habit-badge{font-size:10px;background:#d9f1ec;color:#258779;border-radius:7px;padding:6px 8px;line-height:1.8}
.habit-days-summary{max-width:65%;text-align:center;overflow-wrap:anywhere}
.habit-streak{font-size:11px;font-weight:bold;background:linear-gradient(135deg,#ffb347,#ff8c00);color:white;border-radius:8px;padding:5px 9px;flex-shrink:0;box-shadow:0 2px 6px #ff8c0040}
.habit-streak.best{background:linear-gradient(135deg,#f9d423,#e6a817)}
.habit-streak.zero{background:#e8e4ef;color:#8a7f9e;box-shadow:none}
.heatmap{display:grid;grid-template-columns:repeat(14,1fr);gap:3px;margin-top:10px;direction:ltr;width:100%}
.heat-cell{width:100%;aspect-ratio:1;border-radius:2px;background:#e8e4ef;position:relative}
.heat-cell.active{background:#29998b}
.heat-cell.scheduled{border:1px solid #d0e8e3}
.calendar-top,.report-date-nav{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:15px}
.calendar-top button,.calendar-actions button,.report-date-nav button{background:#eee8fa;color:#60428f;border-radius:9px;padding:9px 12px}
.calendar-top strong,.report-date-nav strong{color:#563a8a;font-size:14px}
.weekdays,.calendar-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:5px}
.weekdays div{text-align:center;font-size:11px;color:#9788ad;padding:8px 0}
.day{position:relative;min-height:39px;border-radius:10px;background:#f7f4fc;color:#51416c;display:flex;align-items:center;justify-content:center;font-size:12px;padding-bottom:7px}
.day-markers{position:absolute;bottom:3px;left:0;right:0;display:flex;justify-content:center;gap:3px}
.day-markers i{width:5px;height:5px;border-radius:50%;display:block}
.day.today{border:2px solid #e6b94d;color:#805c0b}
.day.selected{background:var(--accent);color:white}
.day.selected.today{border:2px solid #e6b94d;color:white}
.calendar-actions{display:flex;justify-content:center;margin-top:12px}
.setting-row{padding:14px 0;border-bottom:1px solid #eee9f7;display:flex;align-items:center;justify-content:space-between;gap:10px}
.setting-row label{font-size:13px;color:#61478c}
.setting-row small{display:block;color:#9a8eac;font-size:11px}
.switch{width:43px;height:24px;position:relative;flex-shrink:0}
.switch input{display:none}
.switch span{position:absolute;inset:0;background:#d8d0e4;border-radius:20px;transition:background .2s}
.switch span:before{content:"";position:absolute;width:18px;height:18px;right:3px;top:3px;background:white;border-radius:50%;transition:transform .2s}
.switch input:checked+span{background:var(--accent)}
.switch input:checked+span:before{transform:translateX(-19px)}
.bottom-nav{position:fixed;bottom:0;left:0;right:0;background:white;display:flex;justify-content:space-around;padding:10px 2px calc(10px + env(safe-area-inset-bottom));box-shadow:0 -4px 18px #3e285414;z-index:20}
.nav-btn{background:transparent;color:#a397b8;font-size:10px;padding:7px 4px;border-radius:12px;min-width:52px}
.nav-btn.active{background:var(--accent-soft);color:var(--accent-dark);font-weight:bold}
.nav-icon{display:block;font-size:18px;margin-bottom:4px}
#datePicker,#timePicker,#occasionPicker{display:none;position:fixed;inset:0;background:#20143280;z-index:99999;align-items:center;justify-content:center;padding:15px}
#datePicker.show,#timePicker.show,#occasionPicker.show{display:flex}
.nova-modal-overlay{display:none;position:fixed;inset:0;background:#20143280;z-index:50;align-items:center;justify-content:center;padding:15px}
.nova-modal-overlay.show{display:flex}
.picker-box,.nova-modal{background:white;width:100%;max-width:390px;padding:18px;border-radius:20px;animation:popIn .2s ease;max-height:90vh;overflow:auto}
@keyframes popIn{from{opacity:0;transform:scale(.94)}to{opacity:1;transform:scale(1)}}
.picker-title{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;color:#563a8a}
.picker-title button{background:#f1ecf8;color:#6845a4;border-radius:9px;padding:8px 12px}
.report-tabs{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin-bottom:15px}
.report-tab{padding:12px 5px;border-radius:12px;background:#f1ecfa;color:#7656a5;font-size:12px}
.report-tab.active{background:var(--accent);color:white;font-weight:bold}
.report-number-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin-bottom:14px}
.report-number{background:#f7f3fd;border-radius:13px;padding:13px 5px;text-align:center}
.report-number strong{display:block;font-size:21px;color:#6845a4;margin-bottom:5px}
.report-number span{font-size:10px;color:#8b7b9f}
.report-progress{height:11px;background:#eee8f7;border-radius:20px;overflow:hidden;margin:12px 0 7px}
.report-progress-fill{height:100%;background:linear-gradient(90deg,#9b7bd2,var(--accent-dark));border-radius:20px;transition:width .3s}
.report-date-button{width:100%;padding:12px;border-radius:11px;background:#f7f3fd;color:#6845a4;margin-bottom:15px;font-size:13px}
.report-task-row{display:flex;align-items:center;gap:8px;padding:11px 5px;border-bottom:1px solid #eee9f7;font-size:12px;flex-wrap:wrap}
.report-task-row .task-name{flex:1;overflow-wrap:anywhere;min-width:70px}
.report-task-row input{width:17px;height:17px;accent-color:var(--accent)}
.report-status{font-size:10px;white-space:nowrap}
.report-status.done{color:#29945c}.report-status.pending{color:#c17c2d}
.report-bar-row{display:flex;align-items:center;gap:8px;margin:13px 0;font-size:11px;padding:5px;border-radius:10px}
.report-bar-label{width:42px;color:#806da4;flex-shrink:0}
.report-bar-track{flex:1;background:#eee8f7;border-radius:20px;height:13px;overflow:hidden;display:flex}
.report-bar-done{height:100%;background:var(--accent)}
.report-bar-undone{height:100%;background:#e8dff4}
.report-bar-row.today{background:#eee5fc}
.report-bar-row.today .report-bar-label{background:var(--accent);color:white;border-radius:7px;padding:5px;text-align:center;font-weight:bold}
.best-day{background:#f3effb;border-radius:13px;padding:13px;color:#6845a4;font-size:13px;line-height:2;margin-top:15px}
.preset-dropdown{position:relative;width:100%;margin-bottom:12px}
.preset-trigger{width:100%;padding:13px;border:1px solid #e2d8f1;border-radius:12px;background:#fcfaff;color:#60428f;font-size:13px;text-align:right}
.preset-menu{display:none;position:absolute;top:100%;right:0;left:0;z-index:30;background:#eee5ff;border-radius:14px;padding:6px;max-height:200px;overflow:auto;box-shadow:0 8px 25px #3e285425}
.preset-dropdown.open .preset-menu{display:block}
.preset-option{display:block;width:100%;text-align:right;background:transparent;color:#50347e;padding:12px;border-radius:9px;font-size:13px}
.preset-option:hover{background:#e0d2f5}
.preset-input-row{display:flex;gap:8px;margin:12px 0}
.preset-input-row input{flex:1;min-width:0}
.preset-input-row button{background:var(--accent);color:white;border-radius:11px;padding:0 15px}
.preset-list{display:flex;flex-wrap:wrap;gap:8px}
.preset-item{display:flex;align-items:center;gap:8px;background:#f3effb;color:#624493;border-radius:10px;padding:8px 10px;font-size:12px}
.preset-item button{background:#fff0f1;color:#d34d66;border-radius:6px;padding:3px 7px}
.setting-accordion{margin-bottom:0}
.setting-accordion summary{cursor:pointer;color:var(--accent-dark);font-size:15px;font-weight:bold;padding:4px 0;list-style:none;display:flex;align-items:center;gap:8px}
.setting-accordion summary::-webkit-details-marker{display:none}
.setting-accordion summary:before{content:"▶";font-size:10px;color:#a99bbd;transition:transform .2s;display:inline-block}
.setting-accordion[open] summary:before{transform:rotate(90deg)}
.nova-modal{text-align:center}
.nova-modal h3{color:#60428f}
.nova-modal p{color:#85769d;font-size:13px;line-height:2}
.nova-modal-actions{display:flex;gap:9px;margin-top:8px}
.nova-modal-actions button{flex:1;padding:12px;border-radius:12px}
.nova-modal-ok{background:var(--accent);color:white}
.nova-modal-cancel{background:#eee8f8;color:#60428f}
.inline-error{display:none;margin-top:12px;padding:10px 12px;background:#fff0f1;color:#c33;border-radius:10px;font-size:12px;text-align:right}
.inline-error.show{display:block;animation:shake .3s}
@keyframes shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
.month-chart-row{display:flex;align-items:center;gap:7px;margin:10px 0;font-size:10px}
.month-chart-label{width:25px;text-align:center;color:#806da4;flex-shrink:0}
.month-chart-track{height:12px;flex:1;border-radius:15px;background:#eee8f7;overflow:hidden;display:flex}
.month-chart-done{height:100%;background:var(--accent)}
.month-chart-pending{height:100%;background:#e8dff4}
.month-chart-row.today{background:#eee5fc;border-radius:9px;padding:5px}
.month-chart-row.today .month-chart-label{background:var(--accent);color:white;border-radius:6px;padding:4px}
.edit-fields{text-align:right}
.edit-fields label{display:block;font-size:12px;color:#61478c;margin:12px 0 6px}
.repeat-toggle{display:flex;align-items:center;gap:10px;margin-top:14px;padding:12px;background:#f7f3fd;border-radius:11px;font-size:12px;color:#61478c}
.repeat-toggle input{width:18px;height:18px;accent-color:var(--accent)}
.backup-info{font-size:12px;color:#8b7b9f;line-height:2}
.backup-btn{width:100%;padding:13px;border-radius:12px;margin-top:9px;font-size:13px}
.backup-export{background:var(--accent);color:white}
.backup-import{background:#eee8fa;color:#60428f}
.priority-badge{display:inline-flex;align-items:center;gap:5px;padding:5px 9px;border-radius:8px;font-size:10px;font-weight:bold;white-space:nowrap;flex-shrink:0}
.priority-badge.normal{background:#e7f0ff;color:#2875d5}
.priority-badge.important{background:#e4f6ec;color:#218653}
.priority-badge.urgent{background:#ffeaed;color:#d63850}
.priority-badge .priority-dot{width:7px;height:7px;border-radius:50%;display:inline-block;margin:0}
.priority-badge.normal .priority-dot{background:#3985e8}
.priority-badge.important .priority-dot{background:#269b68}
.priority-badge.urgent .priority-dot{background:#df4558}
.color-options{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}
.color-choice{width:38px;height:38px;border-radius:50%;border:3px solid white;box-shadow:0 0 0 1px #ddd;position:relative}
.color-choice.active{box-shadow:0 0 0 3px var(--accent)}
.color-choice.active:after{content:"✓";position:absolute;inset:0;display:grid;place-items:center;color:white;font-weight:bold;text-shadow:0 1px 3px #333}
.reset-btn{width:100%;padding:13px;border-radius:12px;background:#fff0f1;color:#cf4058;font-size:13px;margin-top:8px}
body[data-font="small"]{font-size:12px}body[data-font="medium"]{font-size:14px}body[data-font="large"]{font-size:16px}
body[data-font="small"] .task-item,body[data-font="small"] .occasion-item,body[data-font="small"] .habit-item{font-size:11px}
body[data-font="large"] .task-item,body[data-font="large"] .occasion-item,body[data-font="large"] .habit-item{font-size:15px}
body[data-theme="dark"]{background:#171421;color:#eee8fa;color-scheme:dark}
body[data-theme="dark"] .card,body[data-theme="dark"] .bottom-nav,body[data-theme="dark"] .picker-box,body[data-theme="dark"] .nova-modal{background:#262235;color:#eee8fa}
body[data-theme="dark"] .card h3,body[data-theme="dark"] .section-title,body[data-theme="dark"] .header h2,body[data-theme="dark"] .setting-row label,body[data-theme="dark"] .setting-accordion summary{color:#d7c5ff}
body[data-theme="dark"] .task-item,body[data-theme="dark"] .occasion-item,body[data-theme="dark"] .habit-item,body[data-theme="dark"] .setting-row,body[data-theme="dark"] .report-task-row,body[data-theme="dark"] .timeline-item,body[data-theme="dark"] .countdown-item{border-color:#403951}
body[data-theme="dark"] .habit-item{background:#203b38;color:#a5e1d7}
body[data-theme="dark"] .report-number,body[data-theme="dark"] .report-bar-track,body[data-theme="dark"] .month-chart-track,body[data-theme="dark"] .report-progress,body[data-theme="dark"] .repeat-toggle,body[data-theme="dark"] .search-input,body[data-theme="dark"] .filter-chip,body[data-theme="dark"] .timeline-time,body[data-theme="dark"] .task-time{background:#393249;color:#eee8fa;border-color:#514663}
body[data-theme="dark"] .report-number strong{color:#d7c5ff}
body[data-theme="dark"] .day{background:#393249;color:#eee8fa}
body[data-theme="dark"] .day.selected{background:var(--accent)}
body[data-theme="dark"] .calendar-top strong,body[data-theme="dark"] .report-date-nav strong{color:#d7c5ff}
body[data-theme="dark"] .calendar-top button,body[data-theme="dark"] .calendar-actions button,body[data-theme="dark"] .report-date-nav button,body[data-theme="dark"] .report-date-button{background:#393249;color:#d7c5ff}
body[data-theme="dark"] .form-box input[type=text],body[data-theme="dark"] .preset-input-row input,body[data-theme="dark"] .edit-input,body[data-theme="dark"] .date-input,body[data-theme="dark"] .priority-trigger,body[data-theme="dark"] .preset-trigger{background:#332d42;color:#eee8fa;border-color:#514663}
body[data-theme="dark"] .preset-menu,body[data-theme="dark"] .priority-menu,body[data-theme="dark"] .priority-option{background:#332d42;color:#eee8fa;border-color:#514663}
body[data-theme="dark"] .report-tab,body[data-theme="dark"] .type-choice button,body[data-theme="dark"] .edit-btn,body[data-theme="dark"] .nav-btn.active,body[data-theme="dark"] .add-subtask-btn{background:#393249;color:#d7c5ff}
body[data-theme="dark"] .report-tab.active{background:var(--accent);color:white}
body[data-theme="dark"] .best-day,body[data-theme="dark"] .preset-item{background:#393249;color:#d7c5ff}
body[data-theme="dark"] .nova-modal h3,body[data-theme="dark"] .picker-title{color:#d7c5ff}
body[data-theme="dark"] .nova-modal-cancel{background:#393249;color:#d7c5ff}
body[data-theme="dark"] .welcome{background:linear-gradient(135deg,var(--accent),#302344)}
body[data-theme="dark"] .inline-error{background:#4a2530;color:#ffb8c4}
body[data-theme="dark"] .subtask{color:#c0b4d2}
body[data-theme="dark"] .task-repeat-badge{background:#4a3b2a;color:#f0d9a8}
body[data-theme="dark"] .time-grid{background:#393249}
body[data-theme="dark"] .time-cell{background:#332d42;color:#eee8fa}
body[data-theme="dark"] .time-cell.selected{background:var(--accent);color:white}
body[data-theme="dark"] .heat-cell{background:#393249}
body[data-theme="dark"] .heat-cell.active{background:#29998b}
body[data-theme="dark"] .occ-picker-row select,
body[data-theme="dark"] .subtask-edit-row input{background:#332d42;color:#eee8fa;border-color:#514663}
body[data-theme="dark"] .report-bar-row.today,
body[data-theme="dark"] .month-chart-row.today{background:#393249}
body[data-theme="dark"] .weekdays div{color:#b0a2c8}
body[data-theme="dark"] .backup-info,
body[data-theme="dark"] .empty{color:#a99bbd}
body[data-theme="dark"] .search-count{color:#c0b4d2}
select{color-scheme:light}
body[data-theme="dark"] select{color-scheme:dark}
select option{background:#fcfaff;color:#30234b}
body[data-theme="dark"] select option{background:#332d42;color:#eee8fa}
@keyframes checkPulse{
  0%{transform:scale(1);box-shadow:0 0 0 0 rgba(41,153,139,0.5)}
  50%{transform:scale(1.02);box-shadow:0 0 0 10px rgba(41,153,139,0)}
  100%{transform:scale(1);box-shadow:0 0 0 0 rgba(41,153,139,0)}
}
.task-item.just-checked,.habit-item.just-checked,.timeline-item.just-checked,.report-task-row.just-checked{animation:checkPulse .6s ease;position:relative}
.task-item.just-checked .text::after,.habit-item.just-checked .habit-name::after,.timeline-item.just-checked .timeline-text::after{content:" ✓";color:#29945c;font-weight:bold;font-size:14px;animation:checkIn .4s ease}
@keyframes checkIn{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:scale(1)}}
.notif-row{margin-top:6px}
.notif-status{display:flex;align-items:center;gap:8px;padding:12px;border-radius:11px;background:#f7f3fd;font-size:12px;color:#61478c;margin-top:8px;line-height:1.8}
.notif-status .dot{width:10px;height:10px;border-radius:50%;background:#c9bfd8;flex-shrink:0}
.notif-status.granted .dot{background:#29945c;box-shadow:0 0 0 3px #29945c33}
.notif-status.denied .dot{background:#d34d66;box-shadow:0 0 0 3px #d34d6633}
.notif-status.prompt .dot{background:#e6b94d;box-shadow:0 0 0 3px #e6b94d33}
.notif-btn{width:100%;padding:12px;border-radius:11px;background:var(--accent);color:white;font-size:13px;margin-top:8px}
.notif-btn:disabled{background:#d8d0e4;color:#8a7f9e;cursor:not-allowed}
body[data-theme="dark"] .notif-status{background:#393249;color:#d7c5ff}
body[data-theme="dark"] .notif-btn:disabled{background:#403951;color:#8a7f9e}
#notesPage .notes-toolbar{display:flex;gap:8px;margin-bottom:14px;flex-wrap:wrap}
#notesPage .notes-toolbar .search-wrap{flex:1;min-width:150px;margin-bottom:0}
#notesPage .notes-sort{background:#f1ecfa;color:#7656a5;border-radius:12px;padding:11px 14px;font-size:12px;font-weight:bold;display:flex;align-items:center;gap:6px}
#notesPage .notes-sort.active{background:var(--accent);color:white}
#notesPage .new-note-btn{width:100%;padding:14px;border-radius:13px;background:var(--accent);color:white;font-size:14px;margin-bottom:16px;display:flex;align-items:center;justify-content:center;gap:8px;box-shadow:0 3px 12px #7651b540}
#notesPage .new-note-btn:active{transform:scale(.98)}
.note-card{background:white;border-radius:16px;padding:14px 15px;margin-bottom:11px;box-shadow:0 3px 12px #60448b10;cursor:pointer;transition:transform .15s,box-shadow .15s;border-right:4px solid var(--accent);position:relative}
.note-card:active{transform:scale(.985);box-shadow:0 1px 6px #60448b10}
.note-card.pinned{background:linear-gradient(135deg,#fff8e6,#fffbf0);border-right-color:#e6b94d}
.note-card.pinned:before{content:"📌";position:absolute;top:8px;left:8px;font-size:12px}
.note-card .note-title{font-weight:bold;font-size:14px;color:var(--accent-dark);margin-bottom:5px;overflow-wrap:anywhere;padding-left:22px}
.note-card .note-preview{font-size:12px;color:#7a6d8f;line-height:1.7;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;margin-bottom:8px;overflow-wrap:anywhere}
.note-card .note-meta{display:flex;justify-content:space-between;align-items:center;font-size:10px;color:#a397b8}
.note-card .note-actions{display:flex;gap:5px}
.note-card .note-actions button{background:transparent;padding:4px 7px;font-size:13px;border-radius:6px;opacity:.7}
.note-card .note-actions button:active{background:#eee8fa;opacity:1}
.note-card .note-actions .pin-btn.pinned{color:#e6b94d;opacity:1}
.note-editor{display:none;position:fixed;inset:0;background:#f3efff;z-index:60;padding:15px;flex-direction:column;padding-bottom:calc(15px + env(safe-area-inset-bottom))}
.note-editor.show{display:flex}
.note-editor-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;gap:10px}
.note-editor-header .close-editor{background:#eee8fa;color:#6845a4;border-radius:10px;padding:10px 16px;font-size:13px;font-weight:bold;flex-shrink:0}
.note-editor-header .save-status{font-size:11px;color:#8a7f9e;flex:1;text-align:center}
.note-editor-header .save-status.saved{color:#29945c}
.note-editor-header .save-status.saving{color:#c17c2d}
.note-editor-header .save-status.error{color:#d34d66}
.note-editor-header .delete-editor{background:#fff0f1;color:#d34d66;border-radius:10px;padding:10px 12px;font-size:13px}
.note-editor input.note-title-input{width:100%;border:0;outline:0;background:white;color:var(--accent-dark);font-size:18px;font-weight:bold;padding:14px;border-radius:13px;margin-bottom:10px;box-shadow:0 2px 8px #60448b0d}
.note-editor textarea.note-body-input{flex:1;width:100%;border:0;outline:0;background:white;color:#30234b;font-size:14px;line-height:1.9;padding:14px;border-radius:13px;resize:none;box-shadow:0 2px 8px #60448b0d;font-family:Tahoma,sans-serif}
.note-editor .editor-hint{font-size:10px;color:#a397b8;text-align:center;margin-top:8px}
body[data-theme="dark"] .note-card{background:#262235;border-right-color:var(--accent);box-shadow:0 3px 12px #0004}
body[data-theme="dark"] .note-card.pinned{background:linear-gradient(135deg,#3a3222,#2e2a1f);border-right-color:#e6b94d}
body[data-theme="dark"] .note-card .note-title{color:#d7c5ff}
body[data-theme="dark"] .note-card .note-preview{color:#a99bbd}
body[data-theme="dark"] .note-card .note-meta{color:#8a7f9e}
body[data-theme="dark"] .note-card .note-actions button:active{background:#393249}
body[data-theme="dark"] .note-editor{background:#171421}
body[data-theme="dark"] .note-editor input.note-title-input,
body[data-theme="dark"] .note-editor textarea.note-body-input{background:#262235;color:#eee8fa}
body[data-theme="dark"] .note-editor input.note-title-input{color:#d7c5ff}
body[data-theme="dark"] .note-editor-header .close-editor{background:#393249;color:#d7c5ff}
body[data-theme="dark"] .note-editor-header .delete-editor{background:#4a2530;color:#ffb8c4}
.note-empty{padding:30px 15px}
.nova-toast{position:fixed;bottom:90px;left:50%;transform:translateX(-50%) translateY(20px);background:#2e2244;color:white;padding:12px 20px;border-radius:12px;font-size:13px;opacity:0;transition:all .3s;z-index:1000;pointer-events:none;max-width:88%;text-align:center;box-shadow:0 8px 25px #0005}
.nova-toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
.nova-toast.error{background:#c33}.nova-toast.success{background:#2d8a5c}.nova-toast.info{background:#3a6ea5}
.undo-toast{display:flex;align-items:center;gap:12px;padding-left:12px;pointer-events:auto}
.undo-toast .undo-btn{background:#ffffff30;color:white;padding:6px 12px;border-radius:7px;font-size:12px;font-weight:bold}
.search-wrap{position:relative;margin-bottom:12px}
.search-input{width:100%;padding:13px 42px 13px 14px;border:1px solid #e2d8f1;border-radius:13px;background:#fcfaff;color:#30234b;font-size:13px;outline:0;transition:border-color .15s}
.search-input:focus{border-color:var(--accent)}
.search-icon{position:absolute;right:14px;top:50%;transform:translateY(-50%);color:#a99bbd;font-size:16px;pointer-events:none}
.filter-chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.filter-chip{background:#f1ecfa;color:#7656a5;border-radius:20px;padding:7px 14px;font-size:11px;font-weight:bold;transition:all .15s}
.filter-chip.active{background:var(--accent);color:white}
.search-results{margin-bottom:16px}
.search-count{font-size:11px;color:#8b7b9f;margin:0 4px 10px}
.task-subtasks{width:100%;padding-right:25px;margin-top:6px}
.subtask{display:flex;align-items:center;gap:6px;padding:4px 0;font-size:12px;color:#7a6d8f}
.subtask input{accent-color:var(--accent);width:15px;height:15px}
.subtask span.done{text-decoration:line-through;color:#aaa}
.task-time{font-size:11px;color:#7651b5;background:#eee8fa;padding:3px 8px;border-radius:6px;flex-shrink:0}
.task-repeat-badge{font-size:10px;color:#9a7a31;background:#fbf0e4;padding:3px 7px;border-radius:6px;flex-shrink:0}
.timeline-item{display:flex;align-items:center;gap:9px;padding:10px 6px;border-bottom:1px solid #eee9f7;flex-wrap:wrap}
.timeline-item:last-child{border-bottom:0}
.timeline-item.done .timeline-text{text-decoration:line-through;color:#aaa}
.timeline-time{font-size:11px;font-weight:bold;color:#7651b5;background:#eee8fa;padding:4px 9px;border-radius:8px;min-width:56px;text-align:center;flex-shrink:0}
.timeline-text{flex:1;overflow-wrap:anywhere}
.timeline-item input[type=checkbox]{accent-color:var(--accent);width:17px;height:17px}
.countdown-item{display:flex;align-items:center;gap:10px;padding:11px 6px;border-bottom:1px solid #eee9f7}
.countdown-item:last-child{border-bottom:0}
.countdown-days{font-size:12px;font-weight:bold;color:white;background:linear-gradient(135deg,#e6b94d,#dc812c);padding:6px 12px;border-radius:10px;flex-shrink:0;min-width:58px;text-align:center}
.countdown-days.urgent{background:linear-gradient(135deg,#df4558,#c33)}
.countdown-days.today{background:linear-gradient(135deg,#269b68,#176c49)}
.countdown-info{flex:1;overflow-wrap:anywhere}
.countdown-info strong{display:block;margin-bottom:2px;font-size:13px}
.countdown-info small{color:#9a8eac;font-size:11px}
.subtask-edit-row{display:flex;gap:6px;margin:6px 0;align-items:center}
.subtask-edit-row input{flex:1;padding:10px;border:1px solid #e2d8f1;border-radius:9px;font-size:12px;background:#fcfaff;color:#30234b}
.subtask-edit-row .remove-subtask{background:#fff0f1;color:#d34d66;padding:8px 12px;border-radius:8px;font-size:14px;flex-shrink:0}
.add-subtask-btn{background:#eee8fa;color:#60428f;padding:10px 14px;border-radius:10px;font-size:12px;margin-top:8px}
.time-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;max-height:200px;overflow-y:auto;padding:4px;background:#f7f4fc;border-radius:12px}
.time-cell{padding:10px 0;border-radius:8px;background:white;color:#51416c;font-size:13px;text-align:center;cursor:pointer;border:1px solid transparent}
.time-cell.selected{background:var(--accent);color:white;font-weight:bold}
.occ-picker-row{display:flex;gap:10px;margin-bottom:15px}
@media(max-width:390px){.habit-days{grid-template-columns:repeat(2,1fr)}.nav-btn{min-width:50px;padding:6px 3px;font-size:9px}.time-grid{grid-template-columns:repeat(3,1fr)}.nav-icon{font-size:17px}}
</style>
</head>
<body>

<section id="homePage" class="page active">
  <div class="header"><h2>نُوا 🌙</h2><span class="date-small" id="homeDate"></span></div>
  <div class="welcome"><h2>خوش اومدی 🌟</h2><p>به نُوا، برنامه‌ریز شخصی خودت</p><p id="welcomeDate"></p></div>
  <h3 class="section-title">همه کارهای من 📋</h3>
  <div class="card"><div class="report-number-grid">
    <div class="report-number"><strong id="homeAllCount">۰</strong><span>همه کارها</span></div>
    <div class="report-number"><strong id="homeDoneCount">۰</strong><span>انجام‌شده</span></div>
    <div class="report-number"><strong id="homePendingCount">۰</strong><span>انجام‌نشده</span></div>
  </div></div>
  <h3 class="section-title">جستجو و فیلتر 🔍</h3>
  <div class="card">
    <div class="search-wrap">
      <input type="text" class="search-input" id="searchInput" placeholder="جستجو در کارها، مناسبت‌ها و عادت‌ها..." oninput="Handlers.handleSearch(this.value)">
      <span class="search-icon">🔍</span>
    </div>
    <div class="filter-chips" id="filterChips">
      <button class="filter-chip active" data-filter="all" onclick="Handlers.setFilter('all')">همه</button>
      <button class="filter-chip" data-filter="pending" onclick="Handlers.setFilter('pending')">انجام‌نشده</button>
      <button class="filter-chip" data-filter="urgent" onclick="Handlers.setFilter('urgent')">ضروری</button>
      <button class="filter-chip" data-filter="important" onclick="Handlers.setFilter('important')">مهم</button>
      <button class="filter-chip" data-filter="habits" onclick="Handlers.setFilter('habits')">عادت‌ها</button>
    </div>
  </div>
  <div id="searchResults" class="search-results" style="display:none"></div>
  <div id="dayCards">
    <h3 class="section-title">مناسبت‌های نزدیک 🎂</h3>
    <div class="card"><div id="upcomingOccasions"></div></div>
    <h3 class="section-title">برنامه‌های من</h3>
    <div class="card"><h3>دیروز</h3><div id="yesterdayContent"></div></div>
    <div class="card"><h3>امروز (تایم‌لاین) ⏱️</h3><div id="todayTimeline"></div></div>
    <div class="card"><h3>فردا</h3><div id="tomorrowContent"></div></div>
  </div>
</section>

<section id="plannerPage" class="page">
  <div class="header"><h2>برنامه‌ریزی 📝</h2><span class="date-small" id="plannerDate"></span></div>
  <div class="card">
    <div class="calendar-top"><button onclick="Handlers.changeMonth(-1)">ماه قبل</button><strong id="calendarTitle"></strong><button onclick="Handlers.changeMonth(1)">ماه بعد</button></div>
    <div class="weekdays"><div>ش</div><div>ی</div><div>د</div><div>س</div><div>چ</div><div>پ</div><div>ج</div></div>
    <div class="calendar-grid" id="calendarGrid"></div>
    <div class="calendar-actions"><button onclick="Handlers.goToday()">بازگشت به امروز</button></div>
    <div style="display:flex;justify-content:center;gap:15px;flex-wrap:wrap;margin-top:16px;font-size:11px;color:#8f82a5"><span>🔴 کارها</span><span>🟡 مناسبت‌ها</span><span>🟢 عادت‌ها</span></div>
  </div>
  <div class="card">
    <h3 id="selectedDateTitle">برنامه‌های این روز</h3>
    <div id="selectedTasks"></div><div id="selectedOccasions"></div><div id="selectedHabits"></div>
  </div>
  <div class="card">
    <h3>اضافه کردن برنامه</h3>
    <div class="type-choice">
      <button onclick="Handlers.showForm('task')">📋<br>یادآوری کار</button>
      <button onclick="Handlers.showForm('occasion')">🎉<br>مناسبت</button>
      <button class="habit-choice" onclick="Handlers.showForm('habit')">🌱<br>عادت‌ها</button>
    </div>
    <div id="taskForm" class="form-box">
      <h3>یادآوری کار جدید</h3><label>عنوان آماده</label>
      <div class="preset-dropdown" id="taskDropdown"><button class="preset-trigger" onclick="Handlers.togglePreset('task')"><span id="taskPresetLabel">انتخاب عنوان آماده (اختیاری) ⌄</span></button><div class="preset-menu" id="taskPresetMenu"></div></div>
      <label>عنوان کار</label><input id="taskTitle" type="text" placeholder="مثلاً مطالعه پایتون">
      <label>تاریخ شروع</label>
      <div id="taskDate" class="date-input" readonly onclick="Handlers.openPicker('taskDate')"><span>انتخاب تاریخ شمسی</span><i>📅</i></div>
      <label>تاریخ پایان (برای کارهای چند روزه)</label>
      <div id="taskEndDate" class="date-input" readonly onclick="Handlers.openPicker('taskEndDate')"><span>اختیاری (یک‌روزه)</span><i>🏁</i></div>
      <label>ساعت (اختیاری)</label>
      <div id="taskTime" class="date-input" readonly onclick="Handlers.openTimePicker('taskTime')"><span>انتخاب ساعت</span><i>🕐</i></div>
      <label>تکرار</label>
      <div class="custom-select" id="taskRepeatSelect">
        <button type="button" class="custom-select-trigger" onclick="Handlers.toggleCustomSelect('taskRepeatSelect')">
          <span class="cs-label" id="taskRepeatLabel">یک‌بار</span><span class="cs-arrow">⌄</span>
        </button>
        <div class="custom-select-menu">
          <button type="button" class="custom-select-option selected" data-value="once" onclick="Handlers.setCustomSelect('taskRepeat','once')"><span class="cs-opt-label">یک‌بار</span><span class="cs-tick">✓</span></button>
          <button type="button" class="custom-select-option" data-value="daily" onclick="Handlers.setCustomSelect('taskRepeat','daily')"><span class="cs-opt-label">روزانه</span><span class="cs-tick"></span></button>
          <button type="button" class="custom-select-option" data-value="weekly" onclick="Handlers.setCustomSelect('taskRepeat','weekly')"><span class="cs-opt-label">هفتگی</span><span class="cs-tick"></span></button>
          <button type="button" class="custom-select-option" data-value="monthly" onclick="Handlers.setCustomSelect('taskRepeat','monthly')"><span class="cs-opt-label">ماهانه</span><span class="cs-tick"></span></button>
          <button type="button" class="custom-select-option" data-value="yearly" onclick="Handlers.setCustomSelect('taskRepeat','yearly')"><span class="cs-opt-label">سالانه</span><span class="cs-tick"></span></button>
        </div>
        <input type="hidden" id="taskRepeat" value="once">
      </div>
      <label>اولویت کار</label><input type="hidden" id="taskPriority" value="normal">
      <div class="priority-select" id="taskPrioritySelect">
        <button type="button" class="priority-trigger" onclick="Handlers.togglePriorityMenu('taskPrioritySelect')"><span id="taskPriorityLabel">عادی</span><span class="priority-arrow">⌄</span></button>
        <div class="priority-menu">
          <button type="button" class="priority-option selected" onclick="Handlers.setPriority('taskPriority','normal')"><span><i class="priority-dot priority-normal"></i>عادی</span><span>✓</span></button>
          <button type="button" class="priority-option" onclick="Handlers.setPriority('taskPriority','important')"><span><i class="priority-dot priority-important"></i>مهم</span><span></span></button>
          <button type="button" class="priority-option" onclick="Handlers.setPriority('taskPriority','urgent')"><span><i class="priority-dot priority-urgent"></i>ضروری</span><span></span></button>
        </div>
      </div>
      <label>زیرکارها (اختیاری)</label>
      <div id="taskSubtasksList"></div>
      <button type="button" class="add-subtask-btn" onclick="Handlers.addSubtask('create')">+ افزودن زیرکار</button>
      <button class="primary-btn" onclick="Handlers.addTask()">ثبت یادآوری کار</button>
    </div>
    <div id="occasionForm" class="form-box">
      <h3>مناسبت جدید</h3><label>عنوان آماده</label>
      <div class="preset-dropdown" id="occasionDropdown"><button class="preset-trigger" onclick="Handlers.togglePreset('occasion')"><span id="occasionPresetLabel">انتخاب عنوان آماده (اختیاری) ⌄</span></button><div class="preset-menu" id="occasionPresetMenu"></div></div>
      <label>نام مناسبت</label><input id="occasionTitle" type="text" placeholder="مثلاً تولد">
      <label>تاریخ مناسبت (روز و ماه)</label>
      <div id="occasionDate" class="date-input" readonly onclick="Handlers.openOccasionPicker('occasionDate')"><span>انتخاب روز و ماه</span><i>🎂</i></div>
      <button class="primary-btn" onclick="Handlers.addOccasion()">ثبت مناسبت</button>
    </div>
    <div id="habitForm" class="form-box">
      <h3 style="color:#29998b">عادت جدید 🌱</h3>
      <label>عنوان عادت</label><input id="habitTitle" type="text" placeholder="مثلاً مطالعه روزانه">
      <label>روزهای انجام عادت را انتخاب کن</label>
      <div class="habit-days" id="habitDays">
        <label class="habit-day-option"><input type="checkbox" value="0">شنبه</label>
        <label class="habit-day-option"><input type="checkbox" value="1">یکشنبه</label>
        <label class="habit-day-option"><input type="checkbox" value="2">دوشنبه</label>
        <label class="habit-day-option"><input type="checkbox" value="3">سه‌شنبه</label>
        <label class="habit-day-option"><input type="checkbox" value="4">چهارشنبه</label>
        <label class="habit-day-option"><input type="checkbox" value="5">پنجشنبه</label>
        <label class="habit-day-option"><input type="checkbox" value="6">جمعه</label>
      </div>
      <button class="primary-btn" style="background:#29998b" onclick="Handlers.addHabit()">ثبت عادت</button>
    </div>
  </div>
  <div class="card"><h3>همه مناسبت‌ها 🎉</h3><div id="allOccasions"></div></div>
  <div class="card"><h3>همه عادت‌ها (نقشه حرارتی) 🌱</h3><div id="allHabits"></div></div>
</section>

<section id="notesPage" class="page">
  <div class="header"><h2>دفترچه ✎</h2><span class="date-small" id="notesCount">۰ یادداشت</span></div>
  <div class="notes-toolbar">
    <div class="search-wrap">
      <input type="text" class="search-input" id="notesSearch" placeholder="جستجو در یادداشت‌ها..." oninput="Handlers.handleNotesSearch(this.value)">
      <span class="search-icon">🔍</span>
    </div>
    <button class="notes-sort" id="notesSortBtn" onclick="Handlers.cycleNotesSort()">📅 جدیدترین</button>
  </div>
  <button class="new-note-btn" onclick="Handlers.createNote()"><span style="font-size:18px">＋</span> یادداشت جدید</button>
  <div id="notesList"></div>
</section>

<section id="reportsPage" class="page">
  <div class="header"><h2>گزارش‌ها 📊</h2></div>
  <div class="report-tabs">
    <button class="report-tab active" id="dailyTab" onclick="Handlers.switchReport('daily')">📅 روزانه</button>
    <button class="report-tab" id="weeklyTab" onclick="Handlers.switchReport('weekly')">📈 هفتگی</button>
    <button class="report-tab" id="monthlyTab" onclick="Handlers.switchReport('monthly')">📊 ماهانه</button>
  </div>
  <div id="dailyReport">
    <div class="card"><h3>گزارش عملکرد روز</h3>
      <div class="report-date-nav"><button onclick="Handlers.changeReportDate(-1)">روز قبل</button><strong id="dailyReportDate"></strong><button onclick="Handlers.changeReportDate(1)">روز بعد</button></div>
      <button class="report-date-button" onclick="Handlers.openPicker('reportDateInput')">📅 انتخاب تاریخ دلخواه</button><input id="reportDateInput" type="hidden">
      <div class="report-number-grid"><div class="report-number"><strong id="dailyTotal">۰</strong><span>کل فعالیت‌ها</span></div><div class="report-number"><strong id="dailyDone">۰</strong><span>انجام‌شده</span></div><div class="report-number"><strong id="dailyPending">۰</strong><span>باقی‌مانده</span></div></div>
      <div id="dailyPercentText" style="font-size:12px;color:#806da4"></div><div class="report-progress"><div class="report-progress-fill" id="dailyProgressFill"></div></div>
    </div>
    <div class="card"><h3>فعالیت‌های این روز</h3><div id="dailyTaskList"></div></div>
  </div>
  <div id="weeklyReport" style="display:none">
    <div class="card"><h3>گزارش عملکرد هفته</h3>
      <div class="report-date-nav"><button onclick="Handlers.changeReportWeek(-1)">هفته قبل</button><strong id="weeklyReportRange"></strong><button onclick="Handlers.changeReportWeek(1)">هفته بعد</button></div>
      <div class="report-number-grid"><div class="report-number"><strong id="weeklyTotal">۰</strong><span>کل فعالیت‌ها</span></div><div class="report-number"><strong id="weeklyDone">۰</strong><span>انجام‌شده</span></div><div class="report-number"><strong id="weeklyPending">۰</strong><span>باقی‌مانده</span></div></div>
      <div id="weeklyPercentText" style="font-size:12px;color:#806da4"></div><div class="report-progress"><div class="report-progress-fill" id="weeklyProgressFill"></div></div>
    </div>
    <div class="card"><h3>عملکرد روزهای هفته</h3><div id="weeklyChart"></div><div id="bestDayBox"></div></div>
    <div class="card"><h3>فعالیت‌های این هفته</h3><div id="weeklyTaskList"></div></div>
  </div>
  <div id="monthlyReport" style="display:none">
    <div class="card"><h3>گزارش عملکرد ماه</h3>
      <div class="report-date-nav"><button onclick="Handlers.changeReportMonth(-1)">ماه قبل</button><strong id="monthlyReportTitle"></strong><button onclick="Handlers.changeReportMonth(1)">ماه بعد</button></div>
      <div class="report-number-grid"><div class="report-number"><strong id="monthlyTotal">۰</strong><span>کل فعالیت‌ها</span></div><div class="report-number"><strong id="monthlyDone">۰</strong><span>انجام‌شده</span></div><div class="report-number"><strong id="monthlyPending">۰</strong><span>باقی‌مانده</span></div></div>
      <div id="monthlyPercentText" style="font-size:12px;color:#806da4"></div><div class="report-progress"><div class="report-progress-fill" id="monthlyProgressFill"></div></div>
    </div>
    <div class="card"><h3>فعالیت‌های ماه</h3><div class="report-number-grid"><div class="report-number"><strong id="monthlyTaskCount">۰</strong><span>تعداد کارها</span></div><div class="report-number"><strong id="monthlyHabitCount">۰</strong><span>تعداد عادت‌ها</span></div><div class="report-number"><strong id="monthlyHabitDone">۰</strong><span>عادت‌های انجام‌شده</span></div></div></div>
    <div class="card"><h3>نمودار فعالیت روزانه ماه</h3><div id="monthlyChart"></div></div>
    <div class="card"><h3>بهترین روز ماه 🏆</h3><div id="monthlyBestDay" class="best-day"></div></div>
  </div>
</section>

<section id="settingsPage" class="page">
  <div class="header"><h2>تنظیمات ⚙️</h2></div>
  <div class="card">
    <details class="setting-accordion">
      <summary>ظاهر برنامه 🎨</summary>
      <div class="setting-row"><label>رنگ اصلی برنامه<small>رنگ بخش‌های اصلی نُوا</small></label></div>
      <div class="color-options">
        <button class="color-choice" data-color="purple" style="background:#7651b5" aria-label="بنفش" onclick="Handlers.setAccent('purple')"></button>
        <button class="color-choice" data-color="blue" style="background:#2878cf" aria-label="آبی" onclick="Handlers.setAccent('blue')"></button>
        <button class="color-choice" data-color="green" style="background:#269b68" aria-label="سبز" onclick="Handlers.setAccent('green')"></button>
        <button class="color-choice" data-color="pink" style="background:#d64e91" aria-label="صورتی" onclick="Handlers.setAccent('pink')"></button>
        <button class="color-choice" data-color="orange" style="background:#dc812c" aria-label="نارنجی" onclick="Handlers.setAccent('orange')"></button>
      </div>
      <div class="setting-row"><label>حالت نمایش<small>روشن، تاریک یا خودکار</small></label></div>
      <div class="custom-select" id="themeSelectBox">
        <button type="button" class="custom-select-trigger" onclick="Handlers.toggleCustomSelect('themeSelectBox')">
          <span class="cs-label" id="themeSelectLabel">روشن</span><span class="cs-arrow">⌄</span>
        </button>
        <div class="custom-select-menu">
          <button type="button" class="custom-select-option" data-value="light" onclick="Handlers.setTheme('light')"><span class="cs-opt-label">روشن</span><span class="cs-tick">✓</span></button>
          <button type="button" class="custom-select-option" data-value="dark" onclick="Handlers.setTheme('dark')"><span class="cs-opt-label">تاریک</span><span class="cs-tick"></span></button>
          <button type="button" class="custom-select-option" data-value="auto" onclick="Handlers.setTheme('auto')"><span class="cs-opt-label">خودکار (مطابق سیستم)</span><span class="cs-tick"></span></button>
        </div>
      </div>
      <div class="setting-row"><label>اندازه نوشته‌ها<small>اندازه متن در بخش‌های مختلف</small></label></div>
      <div class="custom-select" id="fontSelectBox">
        <button type="button" class="custom-select-trigger" onclick="Handlers.toggleCustomSelect('fontSelectBox')">
          <span class="cs-label" id="fontSelectLabel">متوسط</span><span class="cs-arrow">⌄</span>
        </button>
        <div class="custom-select-menu">
          <button type="button" class="custom-select-option" data-value="small" onclick="Handlers.setFontSize('small')"><span class="cs-opt-label">کوچک</span><span class="cs-tick">✓</span></button>
          <button type="button" class="custom-select-option" data-value="medium" onclick="Handlers.setFontSize('medium')"><span class="cs-opt-label">متوسط</span><span class="cs-tick"></span></button>
          <button type="button" class="custom-select-option" data-value="large" onclick="Handlers.setFontSize('large')"><span class="cs-opt-label">بزرگ</span><span class="cs-tick"></span></button>
        </div>
      </div>
    </details>
  </div>
  <div class="card">
    <details class="setting-accordion">
      <summary>یادآور و نوتیفیکیشن 🔔</summary>
      <p class="backup-info">وقتی ساعت تسک برسد، نُوا بهت اطلاع می‌دهد. توجه: باید حداقل یک بار برنامه را باز نگه داری تا یادآور کار کند.</p>
      <div class="notif-status" id="notifStatus">
        <span class="dot"></span>
        <span id="notifStatusText">در حال بررسی...</span>
      </div>
      <button class="notif-btn" id="notifBtn" onclick="Handlers.requestNotificationPermission()">فعال‌سازی یادآور</button>
    </details>
  </div>
  <div class="card">
    <details class="setting-accordion">
      <summary>تنظیمات حذف خودکار</summary>
      <div class="setting-row"><label>حذف برنامه‌های انجام‌شده<small>۱۰ روز بعد از تاریخ برنامه حذف شوند</small></label><label class="switch"><input type="checkbox" id="deleteDone"><span></span></label></div>
      <div class="setting-row"><label>حذف برنامه‌های انجام‌نشده<small>۱۰ روز بعد از تاریخ برنامه حذف شوند</small></label><label class="switch"><input type="checkbox" id="deleteUndone"><span></span></label></div>
    </details>
  </div>
  <div class="card">
    <details class="setting-accordion">
      <summary>اضافه کردن به لیست کارها و مناسبت‌ها</summary>
      <h4>📌 عنوان‌های آماده کارها</h4>
      <div class="preset-input-row"><input id="newTaskPreset" type="text" placeholder="عنوان جدید برای کارها"><button onclick="Handlers.addPreset('task')">اضافه کن</button></div>
      <div id="taskPresetList" class="preset-list"></div>
      <h4>🎂 عنوان‌های آماده مناسبت‌ها</h4>
      <div class="preset-input-row"><input id="newOccasionPreset" type="text" placeholder="عنوان جدید برای مناسبت‌ها"><button onclick="Handlers.addPreset('occasion')">اضافه کن</button></div>
      <div id="occasionPresetList" class="preset-list"></div>
    </details>
  </div>
  <div class="card">
    <details class="setting-accordion">
      <summary>پشتیبان‌گیری از اطلاعات 💾</summary>
      <p class="backup-info">از تمام کارها، مناسبت‌ها، عادت‌ها، یادداشت‌ها و تنظیمات نُوا یک فایل پشتیبان تهیه کن.</p>
      <button class="backup-btn backup-export" onclick="Handlers.exportBackup()">⬇️ دریافت فایل پشتیبان</button>
      <button class="backup-btn backup-import" onclick="document.getElementById('backupFile').click()">⬆️ بازیابی از فایل پشتیبان</button>
      <input type="file" id="backupFile" accept=".json,application/json" style="display:none" onchange="Handlers.importBackup(event)">
    </details>
  </div>
  <div class="card">
    <details class="setting-accordion">
      <summary>بازنشانی کامل نُوا 🗑️</summary>
      <p class="backup-info">تمام داده‌ها پاک می‌شوند. قابل بازگشت نیست.</p>
      <button class="reset-btn" onclick="Handlers.confirmReset()">بازنشانی کامل برنامه</button>
    </details>
  </div>
  <div class="card">
    <h3>درباره نُوا 💜</h3>
    <p style="font-size:13px;line-height:2;color:#8b7b9f">نُوا همراه تو برای مدیریت برنامه‌ها، کارها و مناسبت‌های مهم زندگی است.</p>
  </div>
</section>

<nav class="bottom-nav">
  <button class="nav-btn active" onclick="Handlers.showPage('homePage',this)"><span class="nav-icon">⌂</span>خانه</button>
  <button class="nav-btn" onclick="Handlers.showPage('plannerPage',this)"><span class="nav-icon">▦</span>برنامه‌ریزی</button>
  <button class="nav-btn" onclick="Handlers.showPage('notesPage',this)"><span class="nav-icon">✎</span>دفترچه</button>
  <button class="nav-btn" onclick="Handlers.showPage('reportsPage',this)"><span class="nav-icon">▤</span>گزارش‌ها</button>
  <button class="nav-btn" onclick="Handlers.showPage('settingsPage',this)"><span class="nav-icon">⚙</span>تنظیمات</button>
</nav>

<div id="datePicker" onclick="if(event.target.id==='datePicker')Handlers.closePicker()">
  <div class="picker-box">
    <div class="picker-title"><strong>انتخاب تاریخ شمسی</strong><button onclick="Handlers.closePicker()">✕</button></div>
    <div class="calendar-top"><button onclick="Handlers.pickerChangeMonth(-1)">ماه قبل</button><strong id="pickerTitle"></strong><button onclick="Handlers.pickerChangeMonth(1)">ماه بعد</button></div>
    <div class="weekdays"><div>ش</div><div>ی</div><div>د</div><div>س</div><div>چ</div><div>پ</div><div>ج</div></div>
    <div class="calendar-grid" id="pickerGrid"></div>
    <div class="calendar-actions"><button onclick="Handlers.pickerToday()">انتخاب امروز</button></div>
  </div>
</div>

<div id="timePicker" onclick="if(event.target.id==='timePicker')Handlers.closeTimePicker()">
  <div class="picker-box">
    <div class="picker-title"><strong>انتخاب ساعت</strong><button onclick="Handlers.closeTimePicker()">✕</button></div>
    <div style="font-size:32px;font-weight:bold;text-align:center;color:var(--accent-dark);margin-bottom:15px" id="timePickerDisplay">۰۰:۰۰</div>
    <div style="display:flex;gap:8px">
      <div style="flex:1">
        <div style="font-size:11px;text-align:center;color:#806da4;margin-bottom:5px">ساعت</div>
        <div class="time-grid" id="hourGrid"></div>
      </div>
      <div style="flex:1">
        <div style="font-size:11px;text-align:center;color:#806da4;margin-bottom:5px">دقیقه</div>
        <div class="time-grid" id="minuteGrid"></div>
      </div>
    </div>
    <div class="calendar-actions" style="margin-top:15px"><button style="background:var(--accent);color:white;width:100%;padding:12px" onclick="Handlers.saveTime()">تأیید ساعت</button></div>
  </div>
</div>

<div id="occasionPicker" onclick="if(event.target.id==='occasionPicker')Handlers.closeOccasionPicker()">
  <div class="picker-box">
    <div class="picker-title"><strong>انتخاب روز و ماه</strong><button onclick="Handlers.closeOccasionPicker()">✕</button></div>
    <div class="occ-picker-row">
      <div class="custom-select" id="occMonthSelect">
        <button type="button" class="custom-select-trigger" onclick="Handlers.toggleCustomSelect('occMonthSelect')">
          <span class="cs-label" id="occMonthLabel">فروردین</span><span class="cs-arrow">⌄</span>
        </button>
        <div class="custom-select-menu" id="occMonthMenu"></div>
      </div>
    </div>
    <div class="time-grid" id="occDayGrid" style="grid-template-columns:repeat(5,1fr)"></div>
    <div class="calendar-actions" style="margin-top:15px"><button style="background:var(--accent);color:white;width:100%;padding:12px" onclick="Handlers.saveOccasionDate()">تأیید</button></div>
  </div>
</div>

<div class="note-editor" id="noteEditor">
  <div class="note-editor-header">
    <button class="close-editor" onclick="Handlers.closeNoteEditor()">← بازگشت</button>
    <span class="save-status" id="noteSaveStatus"></span>
    <button class="delete-editor" onclick="Handlers.deleteCurrentNote()">🗑️</button>
  </div>
  <input class="note-title-input" id="noteTitleInput" type="text" placeholder="عنوان (اختیاری)">
  <textarea class="note-body-input" id="noteBodyInput" placeholder="اینجا بنویس..."></textarea>
  <div class="editor-hint" id="noteEditorHint"></div>
</div>

<div class="nova-modal-overlay" id="novaModal">
  <div class="nova-modal">
    <div id="novaModalIcon" style="font-size:35px">💜</div>
    <h3 id="novaModalTitle">پیام نُوا</h3>
    <p id="novaModalMessage"></p>
    <div id="novaModalExtra"></div>
    <div id="novaModalError" class="inline-error"></div>
    <div class="nova-modal-actions">
      <button class="nova-modal-ok" id="novaModalOk">متوجه شدم</button>
      <button class="nova-modal-cancel" id="novaModalCancel" style="display:none">انصراف</button>
    </div>
  </div>
</div>

<script>
"use strict";

const MONTHS = ["فروردین","اردیبهشت","خرداد","تیر","مرداد","شهریور","مهر","آبان","آذر","دی","بهمن","اسفند"];
const WEEKDAYS = ["شنبه","یکشنبه","دوشنبه","سه‌شنبه","چهارشنبه","پنجشنبه","جمعه"];
const PRIORITIES = { normal:{label:"عادی",className:"normal"}, important:{label:"مهم",className:"important"}, urgent:{label:"ضروری",className:"urgent"} };
const REPEAT_LABELS = { once:"یک‌بار", daily:"روزانه", weekly:"هفتگی", monthly:"ماهانه", yearly:"سالانه" };
const THEME_LABELS = { light:"روشن", dark:"تاریک", auto:"خودکار (مطابق سیستم)" };
const FONT_LABELS = { small:"کوچک", medium:"متوسط", large:"بزرگ" };
const ACCENTS = {
  purple:{main:"#7651b5",dark:"#53358c",soft:"#f0eafa",light:"#eee8fa"},
  blue:{main:"#2878cf",dark:"#185397",soft:"#e8f1fc",light:"#e3edfa"},
  green:{main:"#269b68",dark:"#176c49",soft:"#e7f6ee",light:"#def2e6"},
  pink:{main:"#d64e91",dark:"#96315f",soft:"#fbeaf2",light:"#f7e1eb"},
  orange:{main:"#dc812c",dark:"#98531a",soft:"#fbf0e4",light:"#f8e8d6"}
};
const DEFAULT_APPEARANCE = { theme:"light", accent:"purple", fontSize:"medium" };
const DAY_MS = 86400000;
const CLEANUP_DAYS = 10;

const $ = id => document.getElementById(id);

function toPersianNumber(v){ return String(v).replace(/\d/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]); }
function escapeHTML(v){ return String(v).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[c])); }
function load(key, fallback){ try{ const v = localStorage.getItem(key); return v==null?JSON.parse(fallback):JSON.parse(v); }catch(e){ return JSON.parse(fallback); } }
function save(key, value){ localStorage.setItem(key, JSON.stringify(value)); }

const Dates = (() => {
  const localFmt = new Intl.DateTimeFormat("en-u-ca-persian-nu-latn",{year:"numeric",month:"numeric",day:"numeric"});
  const utcFmt = new Intl.DateTimeFormat("en-u-ca-persian-nu-latn",{year:"numeric",month:"numeric",day:"numeric",timeZone:"UTC"});
  const yearCache = {};
  function partsOf(date, fmt){ const p={}; fmt.formatToParts(date).forEach(x=>{if(["year","month","day"].includes(x.type))p[x.type]=+x.value}); return p; }
  function make(y,m,d){ return `${String(y).padStart(4,"0")}/${String(m).padStart(2,"0")}/${String(d).padStart(2,"0")}`; }
  function today(){ const p=partsOf(new Date(),localFmt); return make(p.year,p.month,p.day); }
  function format(s){ const [y,m,d]=s.split("/"); return `${toPersianNumber(d)} ${MONTHS[+m-1]} ${toPersianNumber(y)}`; }
  function formatShort(s){ const [y,m,d]=s.split("/"); return `${toPersianNumber(d)} ${MONTHS[+m-1]}`; }
  function yearData(y){
    if(yearCache[y])return yearCache[y];
    const months = Array.from({length:12},()=>[]);
    for(let t=Date.UTC(y+621,2,1); t<=Date.UTC(y+622,3,10); t+=DAY_MS){
      const p = partsOf(new Date(t), utcFmt);
      if(p.year===y && p.month>=1 && p.month<=12) months[p.month-1].push({ day:p.day, weekday:new Date(t).getUTCDay() });
    }
    return (yearCache[y]=months);
  }
  function monthData(y,m){ return yearData(y)[m-1] || []; }
  function addMonths(y,m,delta){ m+=delta; while(m>12){m=1;y++;} while(m<1){m=12;y--;} return {year:y,month:m}; }
  function toUTC(s){
    const [y,m,d]=s.split("/").map(Number);
    for(let t=Date.UTC(y+621,2,1); t<=Date.UTC(y+622,3,10); t+=DAY_MS){
      const p=partsOf(new Date(t),utcFmt);
      if(p.year===y && p.month===m && p.day===d) return t;
    }
    return null;
  }
  function shift(s,days){ const t=toUTC(s); if(t===null)return s; const p=partsOf(new Date(t+days*DAY_MS),utcFmt); return make(p.year,p.month,p.day); }
  function weekdayIndex(s){ const t=toUTC(s); return t===null?-1:(new Date(t).getUTCDay()+1)%7; }
  function sameMonthDay(a,b){ if(!a||!b)return false; const [,ma,da]=a.split("/").map(Number); const [,mb,db]=b.split("/").map(Number); return ma===mb && da===db; }
  function weekStart(s){ const idx=weekdayIndex(s); return idx<0?s:shift(s,-idx); }
  function weekDates(s){ const start=weekStart(s); return Array.from({length:7},(_,i)=>shift(start,i)); }
  return { today, format, formatShort, make, monthData, addMonths, shift, weekdayIndex, sameMonthDay, weekDates, toUTC };
})();

const NotesStore = (() => {
  let notes = [];
  function loadNotes(){ notes = load("novaNotes", "[]"); if(!Array.isArray(notes)) notes = []; }
  function persist(){ save("novaNotes", notes); }
  function init(){ loadNotes(); }
  function getAll(){ return notes; }
  function get(id){ return notes.find(n => String(n.id) === String(id)); }
  function create(){
    const now = Date.now();
    const note = { id: now + Math.random(), title: "", body: "", pinned: false, createdAt: now, updatedAt: now };
    notes.unshift(note); persist(); return note;
  }
  function update(id, patch){
    const n = get(id); if(!n) return;
    Object.assign(n, patch); n.updatedAt = Date.now(); persist();
  }
  function remove(id){
    const idx = notes.findIndex(n => String(n.id) === String(id));
    if(idx < 0) return null;
    const removed = notes.splice(idx, 1)[0]; persist();
    return { item: removed, index: idx };
  }
  function restore(payload){ notes.splice(payload.index, 0, payload.item); persist(); }
  function togglePin(id){
    const n = get(id); if(!n) return;
    n.pinned = !n.pinned; n.updatedAt = Date.now(); persist();
  }
  function replaceAll(arr){
    if(!Array.isArray(arr)) return;
    notes = arr.filter(n => n && typeof n === "object").map(n => ({
      id: n.id != null ? n.id : Date.now() + Math.random(),
      title: typeof n.title === "string" ? n.title : "",
      body: typeof n.body === "string" ? n.body : "",
      pinned: !!n.pinned,
      createdAt: typeof n.createdAt === "number" ? n.createdAt : Date.now(),
      updatedAt: typeof n.updatedAt === "number" ? n.updatedAt : Date.now()
    }));
    persist();
  }
  function reset(){ notes = []; localStorage.removeItem("novaNotes"); }
  return { init, getAll, get, create, update, remove, restore, togglePin, replaceAll, reset };
})();

const Store = (() => {
  const state = {
    tasks:[], occasions:[], habits:[],
    taskChecks:{}, subtaskChecks:{}, habitChecks:{},
    cleanupSettings:{}, taskTitles:[], occasionTitles:[],
    appearance:{...DEFAULT_APPEARANCE}
  };

  function init(){
    state.tasks = load("novaTasks","[]");
    state.occasions = load("novaImportantDates","[]");
    state.habits = load("novaHabits","[]");
    state.taskChecks = load("novaTaskChecks","{}");
    state.subtaskChecks = load("novaSubtaskChecks","{}");
    state.habitChecks = load("novaHabitChecks","{}");
    state.cleanupSettings = { deleteDone:false, deleteUndone:false, ...load("novaCleanupSettings","{}") };
    state.taskTitles = load("novaTaskTitles", JSON.stringify(["مطالعه","ورزش","تمرین برنامه‌نویسی","انجام تکالیف","خرید","مرور درس‌ها"]));
    state.occasionTitles = load("novaOccasionTitles", JSON.stringify(["تولد","سالگرد ازدواج","سالگرد آشنایی","مراسم","قرار ملاقات","جشن"]));
    state.appearance = { ...DEFAULT_APPEARANCE, ...load("novaAppearance","{}") };
    if(!ACCENTS[state.appearance.accent]) state.appearance.accent = "purple";
    if(!["light","dark","auto"].includes(state.appearance.theme)) state.appearance.theme = "light";
    if(!["small","medium","large"].includes(state.appearance.fontSize)) state.appearance.fontSize = "medium";
    state.tasks.forEach(t => {
      if(t.done === true){ const key = String(t.id) + "_" + t.date; if(!state.taskChecks[key]) state.taskChecks[key] = true; }
      delete t.done;
      if(!t.repeat) t.repeat = "once";
      if(!Array.isArray(t.subtasks)) t.subtasks = [];
      if(t.time === undefined) t.time = null;
    });
    save("novaTaskChecks", state.taskChecks);
    save("novaTasks", state.tasks);
  }

  const persist = {
    tasks: () => save("novaTasks", state.tasks),
    occasions: () => save("novaImportantDates", state.occasions),
    habits: () => save("novaHabits", state.habits),
    taskChecks: () => save("novaTaskChecks", state.taskChecks),
    subtaskChecks: () => save("novaSubtaskChecks", state.subtaskChecks),
    habitChecks: () => save("novaHabitChecks", state.habitChecks),
    cleanup: () => save("novaCleanupSettings", state.cleanupSettings),
    taskTitles: () => save("novaTaskTitles", state.taskTitles),
    occasionTitles: () => save("novaOccasionTitles", state.occasionTitles),
    appearance: () => save("novaAppearance", state.appearance)
  };

  function taskOccursOn(t, d){
    if(t.repeat === "once" || !t.repeat) {
       if(t.endDate && t.endDate >= t.date) return d >= t.date && d <= t.endDate;
       return t.date === d;
    }
    if(d < t.date) return false;
    const [, tm, td] = t.date.split("/").map(Number);
    const [, dm, dd] = d.split("/").map(Number);
    let matches = false;
    switch(t.repeat){
      case "daily": matches = true; break;
      case "weekly": matches = Dates.weekdayIndex(t.date) === Dates.weekdayIndex(d); break;
      case "monthly": matches = td === dd; break;
      case "yearly": matches = tm === dm && td === dd; break;
    }
    return matches;
  }
  function isSubtaskDone(taskId, subId, d){ return !!state.subtaskChecks[String(taskId)+"_"+String(subId)+"_"+d]; }
  function isTaskDoneOn(t, d){
    if(t.subtasks && t.subtasks.length > 0){ return t.subtasks.every(s => isSubtaskDone(t.id, s.id, d)); }
    return !!state.taskChecks[String(t.id) + "_" + d];
  }
  function toggleTaskOn(id, d, checked){
    const t = state.tasks.find(x => String(x.id) === String(id));
    if(!t) return;
    if(t.subtasks && t.subtasks.length > 0){
      t.subtasks.forEach(s => {
        const key = String(id) + "_" + String(s.id) + "_" + d;
        if(checked) state.subtaskChecks[key] = true; else delete state.subtaskChecks[key];
      });
      persist.subtaskChecks();
    } else {
      const key = String(id) + "_" + d;
      if(checked) state.taskChecks[key] = true; else delete state.taskChecks[key];
      persist.taskChecks();
    }
  }
  function toggleSubtask(taskId, subId, d, checked){
    const key = String(taskId) + "_" + String(subId) + "_" + d;
    if(checked) state.subtaskChecks[key] = true; else delete state.subtaskChecks[key];
    persist.subtaskChecks();
  }
  function tasksForDate(d){ return state.tasks.filter(t => taskOccursOn(t, d)); }

  function addTask(t){ state.tasks.push({id:Date.now()+Math.random(), priority:"normal", repeat:"once", time:null, subtasks:[], endDate:null, ...t}); persist.tasks(); }
  function updateTask(id, patch){ const t = state.tasks.find(x=>String(x.id)===String(id)); if(t) Object.assign(t, patch); persist.tasks(); }
  function deleteTask(id){
    const idx = state.tasks.findIndex(x => String(x.id) === String(id));
    if(idx < 0) return null;
    const removed = state.tasks.splice(idx, 1)[0];
    const savedChecks = {}; const savedSubChecks = {};
    const idStr = String(id);
    Object.keys(state.taskChecks).forEach(k => { if(k.startsWith(idStr + "_")){ savedChecks[k] = state.taskChecks[k]; delete state.taskChecks[k]; } });
    Object.keys(state.subtaskChecks).forEach(k => { if(k.startsWith(idStr + "_")){ savedSubChecks[k] = state.subtaskChecks[k]; delete state.subtaskChecks[k]; } });
    persist.tasks(); persist.taskChecks(); persist.subtaskChecks();
    return { item: removed, index: idx, taskChecks: savedChecks, subtaskChecks: savedSubChecks };
  }
  function restoreTask(payload){
    state.tasks.splice(payload.index, 0, payload.item);
    Object.assign(state.taskChecks, payload.taskChecks);
    Object.assign(state.subtaskChecks, payload.subtaskChecks);
    persist.tasks(); persist.taskChecks(); persist.subtaskChecks();
  }

  function addOccasion(o){ state.occasions.push({id:Date.now()+Math.random(), repeat:true, ...o}); persist.occasions(); }
  function updateOccasion(id, patch){ const o = state.occasions.find(x=>String(x.id)===String(id)); if(o) Object.assign(o, patch); persist.occasions(); }
  function deleteOccasion(id){
    const idx = state.occasions.findIndex(x => String(x.id) === String(id));
    if(idx < 0) return null;
    const removed = state.occasions.splice(idx, 1)[0];
    persist.occasions();
    return { item: removed, index: idx };
  }
  function restoreOccasion(payload){ state.occasions.splice(payload.index, 0, payload.item); persist.occasions(); }
  function occasionMatches(o, d){ return o.repeat!==false ? Dates.sameMonthDay(o.date, d) : o.date===d; }
  function getOccasionsByDate(d){ return state.occasions.filter(o => occasionMatches(o, d)); }
  function upcomingOccasions(days){
    const today = Dates.today();
    const todayUTC = Dates.toUTC(today);
    const result = [];
    state.occasions.forEach(o => {
      let nextDate = null;
      if(o.repeat === false){
        if(o.date >= today) nextDate = o.date;
      } else {
        const [, om, od] = o.date.split("/").map(Number);
        const [ty] = today.split("/").map(Number);
        for(let y = ty; y <= ty + 2; y++){
          const candidate = Dates.make(y, om, od);
          if(Dates.toUTC(candidate) !== null && candidate >= today){ nextDate = candidate; break; }
        }
      }
      if(!nextDate) return;
      const nextUTC = Dates.toUTC(nextDate);
      if(nextUTC === null) return;
      const diffDays = Math.round((nextUTC - todayUTC) / DAY_MS);
      if(diffDays >= 0 && diffDays <= days) result.push({ occasion: o, date: nextDate, days: diffDays });
    });
    return result.sort((a, b) => a.days - b.days);
  }

  function addHabit(h){ state.habits.push({id:Date.now()+Math.random(), ...h}); persist.habits(); }
  function updateHabit(id, patch){ const h = state.habits.find(x=>String(x.id)===String(id)); if(h) Object.assign(h, patch); persist.habits(); }
  function deleteHabit(id){
    const idx = state.habits.findIndex(x => String(x.id) === String(id));
    if(idx < 0) return null;
    const removed = state.habits.splice(idx, 1)[0];
    const savedChecks = {};
    Object.keys(state.habitChecks).forEach(k => { if(k.startsWith(String(id) + "_")){ savedChecks[k] = state.habitChecks[k]; delete state.habitChecks[k]; } });
    persist.habits(); persist.habitChecks();
    return { item: removed, index: idx, habitChecks: savedChecks };
  }
  function restoreHabit(payload){ state.habits.splice(payload.index, 0, payload.item); Object.assign(state.habitChecks, payload.habitChecks); persist.habits(); persist.habitChecks(); }
  function habitsForDate(d){ const w = Dates.weekdayIndex(d); return state.habits.filter(h=>Array.isArray(h.days) && h.days.includes(w)); }
  function habitKey(id,d){ return String(id)+"_"+d; }
  function isHabitDone(h,d){ return !!state.habitChecks[habitKey(h.id,d)]; }
  function setHabitCheck(id,d,checked){
    if(checked) state.habitChecks[habitKey(id,d)] = true; else delete state.habitChecks[habitKey(id,d)];
    persist.habitChecks();
  }

  function computeStreak(h){
    let streak = 0;
    let d = Dates.today();
    const todayIdx = Dates.weekdayIndex(d);
    if(h.days.includes(todayIdx) && !isHabitDone(h, d)){ d = Dates.shift(d, -1); }
    for(let i = 0; i < 365; i++){
      const idx = Dates.weekdayIndex(d);
      if(h.days.includes(idx)){
        if(isHabitDone(h, d)){ streak++; }
        else { break; }
      }
      const next = Dates.shift(d, -1);
      if(next === d) break;
      d = next;
    }
    return streak;
  }
  function getBestStreak(h){
    const key = "novaBestStreak_" + String(h.id);
    const stored = parseInt(localStorage.getItem(key) || "0", 10) || 0;
    const current = computeStreak(h);
    if(current > stored){ localStorage.setItem(key, String(current)); return current; }
    return stored;
  }

  function addPreset(type, title){
    const list = type==="task" ? state.taskTitles : state.occasionTitles;
    if(list.includes(title)) return false;
    list.push(title); (type==="task" ? persist.taskTitles : persist.occasionTitles)(); return true;
  }
  function removePreset(type, index){
    const list = type==="task" ? state.taskTitles : state.occasionTitles;
    list.splice(index, 1); (type==="task" ? persist.taskTitles : persist.occasionTitles)();
  }

  function isTaskFullyDone(t){
    const endDate = t.endDate || t.date;
    if(t.date > endDate) return false;
    let d = t.date;
    while(d <= endDate){
      if(!isTaskDoneOn(t, d)) return false;
      const next = Dates.shift(d, 1);
      if(next === d) return false;
      d = next;
    }
    return true;
  }

  function cleanOldTasks(){
    const now = Dates.today();
    let changed = false;
    state.tasks = state.tasks.filter(t => {
      if(t.repeat && t.repeat !== "once") return true;
      const taskEndDate = t.endDate || t.date;
      if(Dates.toUTC(taskEndDate) === null) return true;
      const past = Dates.shift(taskEndDate, CLEANUP_DAYS);
      if(past >= now) return true;
      const done = isTaskFullyDone(t);
      if(done && state.cleanupSettings.deleteDone){ changed = true; return false; }
      if(!done && state.cleanupSettings.deleteUndone){ changed = true; return false; }
      return true;
    });
    const validIds = new Set(state.tasks.map(t => String(t.id)));
    const validSubIds = new Set();
    state.tasks.forEach(t => (t.subtasks || []).forEach(s => validSubIds.add(String(s.id))));
    Object.keys(state.taskChecks).forEach(k => {
      const taskId = k.split("_")[0];
      if(!validIds.has(taskId)){ delete state.taskChecks[k]; changed = true; }
    });
    Object.keys(state.subtaskChecks).forEach(k => {
      const parts = k.split("_");
      if(parts.length < 3){ delete state.subtaskChecks[k]; changed = true; return; }
      if(!validIds.has(parts[0]) || !validSubIds.has(parts[1])){ delete state.subtaskChecks[k]; changed = true; }
    });
    if(changed){ persist.tasks(); persist.taskChecks(); persist.subtaskChecks(); }
  }

  function setAppearance(patch){ Object.assign(state.appearance, patch); persist.appearance(); }
  function setCleanup(key, value){ state.cleanupSettings[key] = value; persist.cleanup(); }

  function exportData(){
    return {
      app:"Nova Planner", version:7, createdAt:new Date().toISOString(),
      data:{
        tasks:state.tasks, occasions:state.occasions, habits:state.habits,
        taskChecks:state.taskChecks, subtaskChecks:state.subtaskChecks, habitChecks:state.habitChecks,
        cleanupSettings:state.cleanupSettings, taskTitles:state.taskTitles,
        occasionTitles:state.occasionTitles, appearance:state.appearance,
        notes: NotesStore.getAll()
      }
    };
  }
  function importData(data){
    if(!Array.isArray(data.tasks) || !Array.isArray(data.occasions) || !Array.isArray(data.habits)) return false;
    state.tasks = data.tasks; state.occasions = data.occasions; state.habits = data.habits;
    state.habitChecks = (data.habitChecks && typeof data.habitChecks === "object") ? data.habitChecks : {};
    state.taskChecks = (data.taskChecks && typeof data.taskChecks === "object") ? data.taskChecks : {};
    state.subtaskChecks = (data.subtaskChecks && typeof data.subtaskChecks === "object") ? data.subtaskChecks : {};
    state.tasks.forEach(t => {
      if(t.done === true){ state.taskChecks[String(t.id) + "_" + t.date] = true; }
      delete t.done;
      if(!t.repeat) t.repeat = "once";
      if(!Array.isArray(t.subtasks)) t.subtasks = [];
      if(t.time === undefined) t.time = null;
      if(t.endDate === undefined) t.endDate = null;
    });
    state.cleanupSettings = { deleteDone:false, deleteUndone:false, ...(data.cleanupSettings||{}) };
    if(Array.isArray(data.taskTitles)) state.taskTitles = data.taskTitles;
    if(Array.isArray(data.occasionTitles)) state.occasionTitles = data.occasionTitles;
    state.appearance = { ...DEFAULT_APPEARANCE, ...(data.appearance||{}) };
    if(!ACCENTS[state.appearance.accent]) state.appearance.accent = "purple";
    if(!["light","dark","auto"].includes(state.appearance.theme)) state.appearance.theme = "light";
    if(!["small","medium","large"].includes(state.appearance.fontSize)) state.appearance.fontSize = "medium";
    Object.values(persist).forEach(fn=>fn());
    if(Array.isArray(data.notes)) NotesStore.replaceAll(data.notes);
    return true;
  }
  function reset(){
    ["novaTasks","novaImportantDates","novaHabits","novaTaskChecks","novaSubtaskChecks","novaHabitChecks","novaCleanupSettings","novaTaskTitles","novaOccasionTitles","novaAppearance","novaNotes"].forEach(k=>localStorage.removeItem(k));
    Object.keys(localStorage).filter(k=>k.startsWith("novaBestStreak_")).forEach(k=>localStorage.removeItem(k));
    init(); NotesStore.init();
  }

  return {
    state, init, reset, exportData, importData,
    taskOccursOn, isTaskDoneOn, isSubtaskDone, toggleTaskOn, toggleSubtask, tasksForDate,
    addTask, updateTask, deleteTask, restoreTask,
    addOccasion, updateOccasion, deleteOccasion, restoreOccasion, getOccasionsByDate, occasionMatches, upcomingOccasions,
    addHabit, updateHabit, deleteHabit, restoreHabit, habitsForDate, isHabitDone, setHabitCheck,
    computeStreak, getBestStreak,
    addPreset, removePreset, cleanOldTasks, setAppearance, setCleanup
  };
})();

const UI = (() => {
  let toastTimer = null;
  function toast(msg, type="success"){
    const el = document.createElement("div"); el.className = "nova-toast " + type; el.textContent = msg;
    document.body.appendChild(el); requestAnimationFrame(() => el.classList.add("show"));
    clearTimeout(toastTimer); toastTimer = setTimeout(() => { el.classList.remove("show"); setTimeout(()=>el.remove(), 320); }, 2400);
  }
  function toastWithUndo(msg, onUndo){
    const el = document.createElement("div"); el.className = "nova-toast undo-toast show";
    el.innerHTML = `<span>${escapeHTML(msg)}</span><button class="undo-btn">بازگردانی</button>`;
    document.body.appendChild(el);
    const timer = setTimeout(() => { el.classList.remove("show"); setTimeout(()=>el.remove(), 320); }, 5000);
    el.querySelector(".undo-btn").onclick = () => { clearTimeout(timer); el.classList.remove("show"); setTimeout(() => el.remove(), 320); onUndo(); };
  }
  function closeModal(){ $("novaModal").classList.remove("show"); $("novaModalError").classList.remove("show"); }
  function message(msg, { title="پیام نُوا", icon="💜" }={}){
    $("novaModalTitle").textContent = title; $("novaModalMessage").textContent = msg;
    $("novaModalIcon").textContent = icon; $("novaModalExtra").innerHTML = "";
    $("novaModalError").classList.remove("show"); $("novaModalCancel").style.display = "none";
    const ok = $("novaModalOk"); ok.textContent = "متوجه شدم"; ok.onclick = closeModal; $("novaModal").classList.add("show");
  }
  function confirm(msg, onYes, { title="تأیید", icon="⚠️", yes="بله، ادامه بده" }={}){
    $("novaModalTitle").textContent = title; $("novaModalMessage").textContent = msg;
    $("novaModalIcon").textContent = icon; $("novaModalExtra").innerHTML = "";
    $("novaModalError").classList.remove("show");
    const ok = $("novaModalOk"), cancel = $("novaModalCancel");
    ok.textContent = yes; cancel.textContent = "انصراف"; cancel.style.display = "block";
    ok.onclick = () => { closeModal(); onYes(); }; cancel.onclick = closeModal; $("novaModal").classList.add("show");
  }
  function openEditModal({ title, bodyHTML, onSave, icon="✏️" }){
    $("novaModalTitle").textContent = title; $("novaModalMessage").textContent = "";
    $("novaModalIcon").textContent = icon; $("novaModalExtra").innerHTML = bodyHTML;
    $("novaModalError").classList.remove("show");
    const ok = $("novaModalOk"), cancel = $("novaModalCancel");
    ok.textContent = "ذخیره تغییرات"; cancel.textContent = "انصراف"; cancel.style.display = "block";
    ok.onclick = onSave; cancel.onclick = closeModal; $("novaModal").classList.add("show");
  }
  function inlineError(msg){
    const el = $("novaModalError"); el.textContent = msg; el.classList.remove("show"); void el.offsetWidth; el.classList.add("show");
  }
  return { toast, toastWithUndo, message, confirm, openEditModal, inlineError, closeModal };
})();

const Renders = (() => {
  function priorityBadge(priority){
    const p = PRIORITIES[priority] || PRIORITIES.normal;
    return `<span class="priority-badge ${p.className}"><i class="priority-dot"></i>${p.label}</span>`;
  }
  function repeatBadge(repeat){
    if(!repeat || repeat === "once") return "";
    return `<span class="task-repeat-badge">🔁 ${REPEAT_LABELS[repeat]}</span>`;
  }
  function subtasksHTML(t, date, interactive){
    if(!t.subtasks || !t.subtasks.length) return "";
    return `<div class="task-subtasks">${t.subtasks.map(s => {
      const done = Store.isSubtaskDone(t.id, s.id, date);
      return `<label class="subtask">
        ${interactive ? `<input type="checkbox" ${done?"checked":""} onchange="Handlers.toggleSubtask('${t.id}','${s.id}','${date}',this.checked)">` : ""}
        <span class="${done?"done":""}">${escapeHTML(s.text)}</span>
      </label>`;
    }).join("")}</div>`;
  }
  function taskHTML(t, { checkable=false, deletable=false, editable=false, date=null }={}){
    const effDate = date || t.date;
    const done = Store.isTaskDoneOn(t, effDate);
    const checkbox = checkable ? `<input type="checkbox" ${done?"checked":""} onchange="Handlers.toggleTaskOn('${t.id}','${effDate}', this.checked)">` : "";
    const editBtn = editable ? `<button class="edit-btn" onclick="Handlers.openEdit('task','${t.id}')">ویرایش</button>` : "";
    const delBtn = deletable ? `<button class="delete-btn" onclick="Handlers.deleteTask('${t.id}')">حذف</button>`
                             : (!editable ? `<span style="font-size:11px;color:#9585aa">${done?"✓ انجام‌شده":"○ انجام‌نشده"}</span>` : "");
    const timeChip = t.time ? `<span class="task-time">🕐 ${toPersianNumber(t.time)}</span>` : "";
    const dateChip = (t.endDate && t.endDate !== t.date) ? `<span class="task-time" style="background:#f0faf8;color:#258779">📅 چند روزه</span>` : "";
    return `<div class="task-item ${done?"done":""}" data-task-id="${t.id}">
      ${checkbox}<span class="text">${escapeHTML(t.text)}</span>
      ${timeChip}${dateChip}${repeatBadge(t.repeat)}${priorityBadge(t.priority)}${editBtn}${delBtn}
      ${subtasksHTML(t, effDate, checkable)}
    </div>`;
  }
  function occasionHTML(o){
    const repeatBadgeHTML = o.repeat === false
      ? `<span style="font-size:10px;color:#9a8eac">یک‌بار</span>`
      : `<span style="font-size:10px;color:#9a7a31">سالانه</span>`;
    return `<div class="occasion-item">
      <span style="flex:1">🎂 ${escapeHTML(o.title)}</span>
      <span style="font-size:11px;color:#9585aa">${Dates.formatShort(o.date)}</span>
      ${repeatBadgeHTML}
      <button class="edit-btn" onclick="Handlers.openEdit('occasion','${o.id}')">ویرایش</button>
      <button class="delete-btn" onclick="Handlers.deleteOccasion('${o.id}')">حذف</button>
    </div>`;
  }
  function summarizeHabitDays(days){
    const sorted = [...days].sort((a,b)=>a-b);
    if(sorted.length===7) return "همه روزهای هفته";
    if(!sorted.length) return "";
    const groups=[]; let start=sorted[0], end=sorted[0];
    for(let i=1;i<sorted.length;i++){
      if(sorted[i]===end+1) end = sorted[i];
      else { groups.push([start,end]); start=end=sorted[i]; }
    }
    groups.push([start,end]);
    return groups.map(([a,b]) => a===b ? WEEKDAYS[a] : WEEKDAYS[a]+" تا "+WEEKDAYS[b]).join("، ");
  }
  function habitStreakBadge(h){
    const current = Store.computeStreak(h);
    const best = Store.getBestStreak(h);
    if(current === 0 && best === 0) return "";
    const cls = current > 0 ? (current >= best && best > 0 ? "best" : "") : "zero";
    const label = current > 0 ? `🔥 ${toPersianNumber(current)} روز` : `بهترین: ${toPersianNumber(best)}`;
    const title = current > 0 ? `استریک فعلی: ${current} روز • بهترین: ${best} روز` : `بهترین استریک: ${best} روز`;
    return `<span class="habit-streak ${cls}" title="${title}">${label}</span>`;
  }
  function heatmapHTML(h){
    const days = 28;
    let cells = "";
    const today = Dates.today();
    for(let i=days-1; i>=0; i--){
      const d = Dates.shift(today, -i);
      const idx = Dates.weekdayIndex(d);
      const isScheduled = h.days.includes(idx);
      const isDone = Store.isHabitDone(h, d);
      let cls = "heat-cell";
      if(isDone) cls += " active";
      else if(isScheduled) cls += " scheduled";
      cells += `<div class="${cls}" title="${Dates.format(d)}"></div>`;
    }
    return `<div class="heatmap">${cells}</div>`;
  }
  function habitHTML(h, date=null, checkable=false){
    const done = date ? Store.isHabitDone(h, date) : false;
    const checkbox = checkable ? `<input class="habit-check" type="checkbox" ${done?"checked":""} onchange="Handlers.toggleHabit('${h.id}','${date}', this.checked)">` : "";
    const badge = date
      ? `<span class="habit-badge">${done?"انجام‌شده":"انجام‌نشده"}</span>`
      : `<span class="habit-badge habit-days-summary">${escapeHTML(summarizeHabitDays(h.days))}</span>`;
    const actions = date ? "" : `<button class="edit-btn" onclick="Handlers.openEdit('habit','${h.id}')">ویرایش</button><button class="delete-btn" onclick="Handlers.deleteHabit('${h.id}')">حذف</button>`;
    return `<div class="habit-item ${done?"done":""}" data-habit-id="${h.id}">
      ${checkbox}<span>🌱</span><span class="habit-name">${escapeHTML(h.title)}</span>
      ${date ? "" : habitStreakBadge(h)}
      ${badge}${actions}
      ${!date ? heatmapHTML(h) : ""}
    </div>`;
  }
  function emptyState(icon, title, hint){
    return `<div class="empty"><strong>${icon}</strong>${escapeHTML(title)}${hint?`<div style="font-size:11px;margin-top:6px">${escapeHTML(hint)}</div>`:""}</div>`;
  }
  function dayContent(date){
    const tasks = Store.tasksForDate(date);
    const occasions = Store.getOccasionsByDate(date);
    const habits = Store.habitsForDate(date);
    let html = "";
    if(tasks.length) html += tasks.map(t => taskHTML(t, {checkable:true, date})).join("");
    if(occasions.length) html += '<div style="font-size:11px;color:#9a7a31;margin:12px 4px 5px">مناسبت‌ها</div>'
      + occasions.map(o => `<div class="occasion-item">🎉 ${escapeHTML(o.title)}</div>`).join("");
    if(habits.length) html += '<div style="font-size:11px;color:#29998b;margin:12px 4px 5px">عادت‌ها</div>'
      + habits.map(h => habitHTML(h, date, true)).join("");
    return html || emptyState("🌱","موردی برای این روز ثبت نشده است", null);
  }
  function timelineContent(date){
    const tasks = Store.tasksForDate(date);
    if(!tasks.length) return emptyState("📅","برنامه‌ای برای امروز نداری","از تب برنامه‌ریزی اضافه کن.");
    const sorted = [...tasks].sort((a,b) => {
      if(!a.time && !b.time) return 0; if(!a.time) return 1; if(!b.time) return -1; return a.time.localeCompare(b.time);
    });
    return sorted.map(t => {
      const done = Store.isTaskDoneOn(t, date);
      return `<div class="timeline-item ${done?"done":""}" data-task-id="${t.id}">
        <span class="timeline-time">${t.time ? toPersianNumber(t.time) : "—"}</span>
        <input type="checkbox" ${done?"checked":""} onchange="Handlers.toggleTaskOn('${t.id}','${date}', this.checked)">
        <span class="timeline-text">${escapeHTML(t.text)}</span>
        ${repeatBadge(t.repeat)}
        ${subtasksHTML(t, date, true)}
      </div>`;
    }).join("");
  }
  function upcomingOccasionsHTML(){
    const list = Store.upcomingOccasions(30);
    if(!list.length) return emptyState("🎂","مناسبت نزدیکی در ۳۰ روز آینده نیست", null);
    return list.map(x => {
      let cls = "countdown-days"; let txt = "امروز";
      if(x.days === 0) cls += " today"; else if(x.days <= 3) cls += " urgent";
      if(x.days > 0) txt = `${toPersianNumber(x.days)} روز`;
      return `<div class="countdown-item">
        <div class="${cls}">${txt}</div>
        <div class="countdown-info">
          <strong>🎂 ${escapeHTML(x.occasion.title)}</strong>
          <small>${Dates.formatShort(x.date)}</small>
        </div>
      </div>`;
    }).join("");
  }
  function home(){
    const now = Dates.today();
    $("homeDate").textContent = Dates.format(now);
    $("welcomeDate").textContent = "امروز " + Dates.format(now) + " است.";
    const todayTasks = Store.tasksForDate(now);
    const doneCount = todayTasks.filter(t => Store.isTaskDoneOn(t, now)).length;
    $("homeAllCount").textContent = toPersianNumber(todayTasks.length);
    $("homeDoneCount").textContent = toPersianNumber(doneCount);
    $("homePendingCount").textContent = toPersianNumber(todayTasks.length - doneCount);
    $("yesterdayContent").innerHTML = dayContent(Dates.shift(now,-1));
    $("todayTimeline").innerHTML = timelineContent(now);
    $("tomorrowContent").innerHTML = dayContent(Dates.shift(now,1));
    $("upcomingOccasions").innerHTML = upcomingOccasionsHTML();
    if(Handlers.getSearchState().query || Handlers.getSearchState().filter !== "all"){ renderSearchResults(); }
  }
  function renderSearchResults(){
    const { query, filter } = Handlers.getSearchState();
    const q = query.trim().toLowerCase();
    const today = Dates.today();
    let matches = [];
    if(filter !== "habits"){
      Store.state.tasks.forEach(t => {
        const matchQ = !q || t.text.toLowerCase().includes(q);
        if(!matchQ) return;
        const effDate = t.repeat === "once" ? t.date : today;
        const done = Store.isTaskDoneOn(t, effDate);
        const matchF = filter === "all" ? true : filter === "pending" ? !done : filter === "urgent" ? t.priority === "urgent" : filter === "important" ? t.priority === "important" : true;
        if(matchF) matches.push({ kind:"task", item:t, date:effDate });
      });
    }
    if(filter === "all"){
      Store.state.occasions.forEach(o => { if(!q || o.title.toLowerCase().includes(q)) matches.push({ kind:"occasion", item:o, date:o.date }); });
    }
    if(filter === "all" || filter === "habits"){
      Store.state.habits.forEach(h => { if(!q || h.title.toLowerCase().includes(q)) matches.push({ kind:"habit", item:h }); });
    }
    const container = $("searchResults"); const dayCards = $("dayCards");
    const active = query.trim() || filter !== "all";
    if(!active){ container.innerHTML = ""; container.style.display = "none"; dayCards.style.display = "block"; return; }
    dayCards.style.display = "none"; container.style.display = "block";
    if(!matches.length){ container.innerHTML = emptyState("🔍","نتیجه‌ای پیدا نشد","فیلتر را عوض کن یا عبارت دیگری جستجو کن."); return; }
    matches.sort((a,b) => (a.date||"").localeCompare(b.date||""));
    let html = `<div class="search-count">${toPersianNumber(matches.length)} نتیجه</div>`;
    html += matches.map(m => {
      if(m.kind === "task"){
        const done = Store.isTaskDoneOn(m.item, m.date);
        return `<div class="task-item ${done?"done":""}">
          <input type="checkbox" ${done?"checked":""} onchange="Handlers.toggleTaskOn('${m.item.id}','${m.date}', this.checked)">
          <span class="text">${escapeHTML(m.item.text)}</span>
          ${m.item.time ? `<span class="task-time">🕐 ${toPersianNumber(m.item.time)}</span>` : ""}
          ${repeatBadge(m.item.repeat)}${priorityBadge(m.item.priority)}
          <span style="font-size:10px;color:#8b7b9f">${Dates.formatShort(m.item.date)}</span>
        </div>`;
      }
      if(m.kind === "occasion") return `<div class="occasion-item"><span style="flex:1">🎂 ${escapeHTML(m.item.title)}</span><span style="font-size:11px;color:#9585aa">${Dates.formatShort(m.item.date)}</span></div>`;
      if(m.kind === "habit") return `<div class="habit-item"><span>🌱</span><span class="habit-name">${escapeHTML(m.item.title)}</span><span class="habit-badge habit-days-summary">${escapeHTML(summarizeHabitDays(m.item.days))}</span></div>`;
      return "";
    }).join("");
    container.innerHTML = html;
  }
  function planner(){
    $("plannerDate").textContent = Dates.format(Dates.today());
    renderMainCalendar(); renderSelectedDate(); renderAllOccasions(); renderAllHabits();
  }
  function renderMainCalendar(){
    const { year, month } = Handlers.getCalendarState();
    $("calendarTitle").textContent = MONTHS[month-1] + " " + toPersianNumber(year);
    const grid = $("calendarGrid"); grid.innerHTML = "";
    const data = Dates.monthData(year, month); if(!data.length) return;
    for(let i=0;i<(data[0].weekday+1)%7;i++) grid.appendChild(document.createElement("div"));
    const today = Dates.today(); const selected = Handlers.getSelectedDate();
    data.forEach(item => {
      const date = Dates.make(year, month, item.day);
      const b = document.createElement("button"); b.className = "day";
      if(date===today) b.classList.add("today"); if(date===selected) b.classList.add("selected");
      const hasTasks = Store.tasksForDate(date).length > 0;
      const hasOcc = Store.getOccasionsByDate(date).length > 0;
      const hasHab = Store.habitsForDate(date).length > 0;
      b.innerHTML = `${toPersianNumber(item.day)}<span class="day-markers">${hasTasks?'<i style="background:#e05262"></i>':""}${hasOcc?'<i style="background:#e6b94d"></i>':""}${hasHab?'<i style="background:#29998b"></i>':""}</span>`;
      b.onclick = () => Handlers.selectDate(date); grid.appendChild(b);
    });
  }
  function renderSelectedDate(){
    const selectedDate = Handlers.getSelectedDate();
    $("selectedDateTitle").textContent = "برنامه‌های " + Dates.format(selectedDate);
    const tasks = Store.tasksForDate(selectedDate);
    const occasions = Store.getOccasionsByDate(selectedDate);
    const habits = Store.habitsForDate(selectedDate);
    $("selectedTasks").innerHTML = tasks.length ? tasks.map(t => taskHTML(t, {checkable:true, deletable:true, editable:true, date:selectedDate})).join("") : emptyState("🗒️","برای این روز کاری ثبت نشده است", null);
    $("selectedOccasions").innerHTML = occasions.length ? '<h3 style="margin-top:18px">مناسبت‌های این روز</h3>' + occasions.map(occasionHTML).join("") : "";
    $("selectedHabits").innerHTML = habits.length ? '<h3 style="margin-top:18px;color:#29998b">عادت‌های این روز 🌱</h3>' + habits.map(h => habitHTML(h, selectedDate, true)).join("") : "";
  }
  function renderAllOccasions(){
    const sorted = Store.state.occasions.slice().sort((a,b)=>a.date.localeCompare(b.date));
    $("allOccasions").innerHTML = sorted.length ? sorted.map(occasionHTML).join("") : emptyState("🎉","هنوز مناسبتی ثبت نکرده‌ای","از فرم بالا مناسبت اضافه کن.");
  }
  function renderAllHabits(){
    $("allHabits").innerHTML = Store.state.habits.length ? Store.state.habits.map(h => habitHTML(h)).join("") : emptyState("🌱","هنوز عادتی ثبت نکرده‌ای","عادت‌ها را از فرم بالا بساز.");
  }
  function formatNoteDate(ts){
    const now = Date.now();
    const diff = now - ts;
    const min = 60*1000, hour = 60*min, day = 24*hour;
    if(diff < min) return "همین حالا";
    if(diff < hour) return `${toPersianNumber(Math.floor(diff/min))} دقیقه پیش`;
    if(diff < day) return `${toPersianNumber(Math.floor(diff/hour))} ساعت پیش`;
    if(diff < 7*day) return `${toPersianNumber(Math.floor(diff/day))} روز پیش`;
    const dt = new Date(ts);
    return toPersianNumber(dt.getFullYear() + "/" + (dt.getMonth()+1) + "/" + dt.getDate());
  }
  function notePreview(body){
    const t = (body || "").trim().replace(/\s+/g, " ");
    if(!t) return "بدون متن";
    return t.length > 90 ? t.slice(0,90) + "…" : t;
  }
  function notes(){
    const all = NotesStore.getAll();
    const q = (Handlers.getNotesSearch() || "").trim().toLowerCase();
    const sort = Handlers.getNotesSort();
    let filtered = all.filter(n => {
      if(!q) return true;
      return (n.title || "").toLowerCase().includes(q) || (n.body || "").toLowerCase().includes(q);
    });
    filtered.sort((a, b) => {
      if(a.pinned !== b.pinned) return a.pinned ? -1 : 1;
      if(sort === "oldest") return a.updatedAt - b.updatedAt;
      if(sort === "alpha"){
        const ta = (a.title || a.body || "").toLowerCase();
        const tb = (b.title || b.body || "").toLowerCase();
        return ta.localeCompare(tb, "fa");
      }
      return b.updatedAt - a.updatedAt;
    });
    $("notesCount").textContent = toPersianNumber(all.length) + " یادداشت";
    const sortBtn = $("notesSortBtn");
    if(sort === "newest"){ sortBtn.textContent = "📅 جدیدترین"; sortBtn.classList.add("active"); }
    else if(sort === "oldest"){ sortBtn.textContent = "📅 قدیمی‌ترین"; sortBtn.classList.remove("active"); }
    else { sortBtn.textContent = "🔤 الفبا"; sortBtn.classList.remove("active"); }
    const list = $("notesList");
    if(!filtered.length){
      list.innerHTML = `<div class="note-empty">${emptyState(q ? "🔍" : "📝", q ? "یادداشتی با این عبارت پیدا نشد" : "هنوز یادداشتی نداری", q ? "عبارت دیگری را جستجو کن" : "با دکمه‌ی بالا اولین یادداشتت رو بساز")}</div>`;
      return;
    }
    list.innerHTML = filtered.map(n => {
      const title = (n.title || "").trim() || (n.body || "").split("\n")[0].slice(0, 40) || "بدون عنوان";
      return `<div class="note-card ${n.pinned ? "pinned" : ""}" onclick="Handlers.openNoteEditor('${n.id}')">
        <div class="note-title">${escapeHTML(title)}</div>
        <div class="note-preview">${escapeHTML(notePreview(n.body))}</div>
        <div class="note-meta">
          <span>${formatNoteDate(n.updatedAt)}</span>
          <div class="note-actions" onclick="event.stopPropagation()">
            <button class="pin-btn ${n.pinned ? "pinned" : ""}" onclick="Handlers.toggleNotePin('${n.id}')" title="سنجاق">📌</button>
            <button onclick="Handlers.deleteNote('${n.id}')" title="حذف">🗑️</button>
          </div>
        </div>
      </div>`;
    }).join("");
  }
  function reports(){
    $("reportDateInput").value = Handlers.getReportDate();
    if($("dailyReport").style.display !== "none") renderDailyReport();
    if($("weeklyReport").style.display === "block") renderWeeklyReport();
    if($("monthlyReport").style.display === "block") renderMonthlyReport();
  }
  function activityForDate(date){
    const list = Store.tasksForDate(date).map(t => ({ id:t.id, text:t.text, done:Store.isTaskDoneOn(t,date), kind:"task", task:t }));
    Store.habitsForDate(date).forEach(h => list.push({ id:h.id, text:h.title, done:Store.isHabitDone(h,date), kind:"habit", habit:h }));
    return list;
  }
  function reportRowHTML(x, date){
    const checkbox = x.kind==="task"
      ? `<input type="checkbox" ${x.done?"checked":""} onchange="Handlers.toggleTaskOn('${x.id}','${date}', this.checked)">`
      : `<input type="checkbox" ${x.done?"checked":""} style="accent-color:#29998b" onchange="Handlers.toggleHabit('${x.habit.id}','${date}', this.checked)">`;
    const badge = x.kind==="task" ? priorityBadge(x.task.priority) : "";
    return `<div class="report-task-row">
      ${checkbox}<span class="task-name" style="${x.done?"text-decoration:line-through;color:#aaa":""}">${x.kind==="habit"?"🌱 ":""}${escapeHTML(x.text)}</span>
      ${badge}<span class="report-status ${x.done?"done":"pending"}">${x.done?"✓ انجام‌شده":"○ باقی‌مانده"}</span>
    </div>`;
  }
  function renderDailyReport(){
    const reportDate = Handlers.getReportDate(); const items = activityForDate(reportDate);
    const done = items.filter(x=>x.done).length; const pending = items.length - done;
    const pct = items.length ? Math.round(done/items.length*100) : 0;
    $("dailyReportDate").textContent = Dates.format(reportDate);
    $("dailyTotal").textContent = toPersianNumber(items.length); $("dailyDone").textContent = toPersianNumber(done); $("dailyPending").textContent = toPersianNumber(pending);
    $("dailyPercentText").textContent = toPersianNumber(pct) + "٪ پیشرفت"; $("dailyProgressFill").style.width = pct + "%";
    $("dailyTaskList").innerHTML = items.length ? items.map(x => reportRowHTML(x, reportDate)).join("") : emptyState("🌱","برای این روز فعالیتی ثبت نشده است", null);
  }
  function renderWeeklyReport(){
    const reportDate = Handlers.getReportDate();
    const dates = Dates.weekDates(reportDate);
    const activities = dates.map(d => activityForDate(d));
    const items = activities.flat();
    const done = items.filter(x=>x.done).length; const pending = items.length - done;
    const pct = items.length ? Math.round(done/items.length*100) : 0; const today = Dates.today();
    $("weeklyReportRange").textContent = Dates.format(dates[0]) + " تا " + Dates.format(dates[6]);
    $("weeklyTotal").textContent = toPersianNumber(items.length); $("weeklyDone").textContent = toPersianNumber(done); $("weeklyPending").textContent = toPersianNumber(pending);
    $("weeklyPercentText").textContent = toPersianNumber(pct) + "٪ پیشرفت هفته"; $("weeklyProgressFill").style.width = pct + "%";
    let chart = "", best = null;
    dates.forEach((d,i) => {
      const a = activities[i]; const dn = a.filter(x=>x.done).length; const pd = a.length - dn;
      if(a.length){ const p = Math.round(dn/a.length*100); if(!best || p > best.pc) best = { name:WEEKDAYS[i], dn, total:a.length, pc:p }; }
      chart += `<div class="report-bar-row ${d===today?"today":""}"><span class="report-bar-label">${WEEKDAYS[i]}${d===today?" ★":""}</span><div class="report-bar-track"><div class="report-bar-done" style="width:${a.length?dn/a.length*100:0}%"></div><div class="report-bar-undone" style="width:${a.length?pd/a.length*100:0}%"></div></div><span>${toPersianNumber(dn)}/${toPersianNumber(a.length)}</span></div>`;
    });
    $("weeklyChart").innerHTML = chart;
    $("bestDayBox").innerHTML = best ? `<div class="best-day">🏆 بهترین روز: <strong>${best.name}</strong><br>${toPersianNumber(best.dn)} از ${toPersianNumber(best.total)} فعالیت انجام شده (${toPersianNumber(best.pc)}٪)</div>` : '<div class="best-day">هنوز فعالیتی برای مقایسه ثبت نشده است.</div>';
    $("weeklyTaskList").innerHTML = dates.map((d,i) => { const a = activities[i]; return a.length ? `<div style="padding-top:12px"><div style="font-size:11px;color:#9a8eac">${WEEKDAYS[i]} - ${Dates.format(d)}</div>${a.map(x => reportRowHTML(x,d)).join("")}</div>` : ""; }).join("") || emptyState("📭","برای این هفته فعالیتی ثبت نشده است", null);
  }
  function renderMonthlyReport(){
    const reportDate = Handlers.getReportDate(); const [year, month] = reportDate.split("/").map(Number);
    const monthDays = Dates.monthData(year, month); const today = Dates.today();
    let chart = "", best = null; let taskCount = 0, habitCount = 0, habitDone = 0; const all = [];
    monthDays.forEach(item => {
      const date = Dates.make(year, month, item.day); const activities = activityForDate(date);
      const dn = activities.filter(x=>x.done).length; const pd = activities.length - dn;
      all.push(...activities); taskCount += activities.filter(x=>x.kind==="task").length; habitCount += activities.filter(x=>x.kind==="habit").length; habitDone += activities.filter(x=>x.kind==="habit" && x.done).length;
      if(activities.length){ const p = Math.round(dn/activities.length*100); if(!best || p > best.pc) best = { day:item.day, total:activities.length, done:dn, pc:p }; }
      chart += `<div class="month-chart-row ${date===today?"today":""}"><span class="month-chart-label">${toPersianNumber(item.day)}</span><div class="month-chart-track"><div class="month-chart-done" style="width:${activities.length?dn/activities.length*100:0}%"></div><div class="month-chart-pending" style="width:${activities.length?pd/activities.length*100:0}%"></div></div><span>${toPersianNumber(dn)}/${toPersianNumber(activities.length)}</span></div>`;
    });
    const total = all.length; const done = all.filter(x=>x.done).length; const pending = total - done; const pct = total ? Math.round(done/total*100) : 0;
    $("monthlyReportTitle").textContent = MONTHS[month-1] + " " + toPersianNumber(year);
    $("monthlyTotal").textContent = toPersianNumber(total); $("monthlyDone").textContent = toPersianNumber(done); $("monthlyPending").textContent = toPersianNumber(pending);
    $("monthlyPercentText").textContent = toPersianNumber(pct) + "٪ پیشرفت ماه"; $("monthlyProgressFill").style.width = pct + "%";
    $("monthlyTaskCount").textContent = toPersianNumber(taskCount); $("monthlyHabitCount").textContent = toPersianNumber(habitCount); $("monthlyHabitDone").textContent = toPersianNumber(habitDone);
    $("monthlyChart").innerHTML = chart || emptyState("📊","هنوز فعالیتی در این ماه ثبت نشده است", null);
    $("monthlyBestDay").innerHTML = best ? `🏆 روز ${toPersianNumber(best.day)} ${MONTHS[month-1]} بهترین عملکرد را داشته است.<br>${toPersianNumber(best.done)} از ${toPersianNumber(best.total)} فعالیت انجام شده (${toPersianNumber(best.pc)}٪)` : "هنوز فعالیتی برای مقایسه در این ماه وجود ندارد.";
  }
  function titleLists(){
    $("taskPresetList").innerHTML = Store.state.taskTitles.length ? Store.state.taskTitles.map((t,i) => `<div class="preset-item">${escapeHTML(t)}<button onclick="Handlers.deletePreset('task',${i})">×</button></div>`).join("") : emptyState("📌","عنوانی وجود ندارد", null);
    $("occasionPresetList").innerHTML = Store.state.occasionTitles.length ? Store.state.occasionTitles.map((t,i) => `<div class="preset-item">${escapeHTML(t)}<button onclick="Handlers.deletePreset('occasion',${i})">×</button></div>`).join("") : emptyState("🎂","عنوانی وجود ندارد", null);
    $("taskPresetMenu").innerHTML = Store.state.taskTitles.map((t,i) => `<button class="preset-option" data-preset-type="task" data-preset-index="${i}">${escapeHTML(t)}</button>`).join("") || '<div style="padding:12px;font-size:12px;color:#8a7f9e">هنوز عنوانی اضافه نکرده‌ای</div>';
    $("occasionPresetMenu").innerHTML = Store.state.occasionTitles.map((t,i) => `<button class="preset-option" data-preset-type="occasion" data-preset-index="${i}">${escapeHTML(t)}</button>`).join("") || '<div style="padding:12px;font-size:12px;color:#8a7f9e">هنوز عنوانی اضافه نکرده‌ای</div>';
  }
  function activePage(){ const p = document.querySelector(".page.active"); return p ? p.id : "homePage"; }
  function renderAll(){
    Store.cleanOldTasks(); const page = activePage();
    if(page==="homePage") home();
    else if(page==="plannerPage"){ planner(); titleLists(); }
    else if(page==="notesPage") notes();
    else if(page==="reportsPage") reports();
    else if(page==="settingsPage") titleLists();
    updateNotifStatusUI();
  }
  function resolveTheme(){
    const t = Store.state.appearance.theme;
    if(t === "auto") return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    return t;
  }
  function applyAppearance(){
    const a = ACCENTS[Store.state.appearance.accent] || ACCENTS.purple;
    document.documentElement.style.setProperty("--accent", a.main); document.documentElement.style.setProperty("--accent-dark", a.dark);
    document.documentElement.style.setProperty("--accent-soft", a.soft); document.documentElement.style.setProperty("--accent-light", a.light);
    document.body.dataset.theme = resolveTheme();
    document.body.dataset.font = ["small","medium","large"].includes(Store.state.appearance.fontSize) ? Store.state.appearance.fontSize : "medium";
    document.querySelectorAll(".color-choice").forEach(b => b.classList.toggle("active", b.dataset.color===Store.state.appearance.accent));
    const themeLabel = $("themeSelectLabel");
    if(themeLabel){
      themeLabel.textContent = THEME_LABELS[Store.state.appearance.theme] || "روشن";
      $("themeSelectBox").querySelectorAll(".custom-select-option").forEach(opt => {
        const isMatch = opt.dataset.value === Store.state.appearance.theme;
        opt.classList.toggle("selected", isMatch);
        const tick = opt.querySelector(".cs-tick"); if(tick) tick.textContent = isMatch ? "✓" : "";
      });
    }
    const fontLabel = $("fontSelectLabel");
    if(fontLabel){
      fontLabel.textContent = FONT_LABELS[Store.state.appearance.fontSize] || "متوسط";
      $("fontSelectBox").querySelectorAll(".custom-select-option").forEach(opt => {
        const isMatch = opt.dataset.value === Store.state.appearance.fontSize;
        opt.classList.toggle("selected", isMatch);
        const tick = opt.querySelector(".cs-tick"); if(tick) tick.textContent = isMatch ? "✓" : "";
      });
    }
  }
  function updateNotifStatusUI(){
    const statusEl = $("notifStatus"); const textEl = $("notifStatusText"); const btn = $("notifBtn");
    if(!statusEl) return;
    statusEl.className = "notif-status";
    if(!("Notification" in window)){
      statusEl.classList.add("denied"); textEl.textContent = "مرورگر شما از نوتیفیکیشن پشتیبانی نمی‌کند"; btn.disabled = true; btn.textContent = "پشتیبانی نمی‌شود"; return;
    }
    const perm = Notification.permission;
    if(perm === "granted"){
      statusEl.classList.add("granted"); textEl.textContent = "یادآور فعال است ✅ — در حال اجرا"; btn.disabled = true; btn.textContent = "فعال است";
    } else if(perm === "denied"){
      statusEl.classList.add("denied"); textEl.textContent = "اجازه داده نشده. از تنظیمات مرورگر اجازه بده."; btn.disabled = true; btn.textContent = "مسدود شده";
    } else {
      statusEl.classList.add("prompt"); textEl.textContent = "برای فعال‌سازی دکمه‌ی زیر را بزن"; btn.disabled = false; btn.textContent = "فعال‌سازی یادآور";
    }
  }
  return { home, planner, reports, notes, renderAll, titleLists, applyAppearance, activityForDate, renderMainCalendar, renderSelectedDate, renderSearchResults, renderDailyReport, renderWeeklyReport, renderMonthlyReport, updateNotifStatusUI };
})();

const Notifier = (() => {
  let intervalId = null;
  const FIRED_KEY = "novaFiredNotifs";
  function loadFired(){ try{ return JSON.parse(localStorage.getItem(FIRED_KEY) || "{}"); }catch(e){ return {}; } }
  function saveFired(obj){ localStorage.setItem(FIRED_KEY, JSON.stringify(obj)); }
  function pruneFired(fired){
    const today = Dates.today();
    const keep = {};
    Object.keys(fired).forEach(k => { const parts = k.split("_"); if(parts.length >= 2 && parts[1] >= today) keep[k] = true; });
    return keep;
  }
  function checkNow(){
    if(!("Notification" in window) || Notification.permission !== "granted") return;
    const today = Dates.today();
    const now = new Date();
    const nowHM = String(now.getHours()).padStart(2,"0") + ":" + String(now.getMinutes()).padStart(2,"0");
    const fired = pruneFired(loadFired());
    Store.tasksForDate(today).forEach(t => {
      if(!t.time) return;
      if(t.time > nowHM) return;
      if(Store.isTaskDoneOn(t, today)) return;
      const key = String(t.id) + "_" + today;
      if(fired[key]) return;
      const [th, tm] = t.time.split(":").map(Number);
      const taskMin = th*60 + tm;
      const nowMin = now.getHours()*60 + now.getMinutes();
      if(nowMin - taskMin > 15 || nowMin - taskMin < 0) return;
      fire(t, today);
      fired[key] = true;
    });
    saveFired(fired);
  }
  function fire(task, date){
    const title = "🔔 یادآور نُوا";
    const body = task.text + (task.time ? " — " + toPersianNumber(task.time) : "");
    const opts = { body, icon: "/static/icon-192.png", badge: "/static/icon-192.png", tag: "nova-" + String(task.id) + "-" + date, dir: "rtl", lang: "fa" };
    if(navigator.serviceWorker && navigator.serviceWorker.ready){
      navigator.serviceWorker.ready.then(reg => { try{ reg.showNotification(title, opts); }catch(e){ new Notification(title, opts); } }).catch(() => { try{ new Notification(title, opts); }catch(e){} });
    } else { try{ new Notification(title, opts); }catch(e){} }
  }
  function start(){ if(intervalId) return; checkNow(); intervalId = setInterval(checkNow, 60000); }
  function stop(){ if(intervalId){ clearInterval(intervalId); intervalId = null; } }
  return { start, stop, checkNow };
})();

const Handlers = (() => {
  let selectedDate = Dates.today(); let calendarYear = +selectedDate.split("/")[0]; let calendarMonth = +selectedDate.split("/")[1];
  let pickerYear = calendarYear, pickerMonth = calendarMonth; let activePicker = null;
  let reportDate = Dates.today(); let editing = null; let searchState = { query: "", filter: "all" };
  let subtaskContexts = { create: [], edit: [] };
  let recentlyChecked = new Set();
  let notesSearch = ""; let notesSort = "newest"; let currentNoteId = null; let noteSaveTimer = null;

  let timeContext = { target: null, hour: "00", minute: "00" };
  let occContext = { target: null, month: 1, day: 1 };

  const getSelectedDate = () => selectedDate; const getCalendarState = () => ({ year: calendarYear, month: calendarMonth });
  const getReportDate = () => reportDate; const getSearchState = () => searchState;
  const getNotesSearch = () => notesSearch; const getNotesSort = () => notesSort;

  function toggleCustomSelect(id){
    document.querySelectorAll(".custom-select").forEach(el => { if(el.id !== id) el.classList.remove("open"); });
    const el = $(id); if(el) el.classList.toggle("open");
  }
  function setCustomSelect(inputId, value){
    const input = $(inputId); if(!input) return;
    input.value = value;
    const selectId = inputId + "Select";
    const labelId = inputId + "Label";
    const box = $(selectId), label = $(labelId);
    if(label){ label.textContent = REPEAT_LABELS[value] || value; }
    if(box){
      box.querySelectorAll(".custom-select-option").forEach(opt => {
        const isMatch = opt.dataset.value === value;
        opt.classList.toggle("selected", isMatch);
        const tick = opt.querySelector(".cs-tick"); if(tick) tick.textContent = isMatch ? "✓" : "";
      });
      box.classList.remove("open");
    }
  }

  function showPage(id, btn){
    document.querySelectorAll(".page").forEach(p => p.classList.remove("active")); $(id).classList.add("active");
    document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active")); btn.classList.add("active");
    if(id === "homePage") Renders.home();
    else if(id === "plannerPage") Renders.planner();
    else if(id === "notesPage") Renders.notes();
    else if(id === "reportsPage") Renders.reports();
    else if(id === "settingsPage"){ Renders.titleLists(); Renders.applyAppearance(); Renders.updateNotifStatusUI(); }
  }
  function selectDate(date){ selectedDate = date; calendarYear = +date.split("/")[0]; calendarMonth = +date.split("/")[1]; Renders.renderMainCalendar(); Renders.renderSelectedDate(); }
  function changeMonth(delta){ const n = Dates.addMonths(calendarYear, calendarMonth, delta); calendarYear = n.year; calendarMonth = n.month; Renders.renderMainCalendar(); }
  function goToday(){ selectDate(Dates.today()); }
  function showForm(type){
    ["taskForm","occasionForm","habitForm"].forEach(id => $(id).classList.remove("show")); $(type+"Form").classList.add("show");
    if(type==="task"){ $("taskDate").querySelector("span").textContent = Dates.format(selectedDate); $("taskDate").value = selectedDate; subtaskContexts.create = []; renderSubtasks("create"); }
    if(type==="occasion"){ $("occasionDate").querySelector("span").textContent = "انتخاب روز و ماه"; $("occasionDate").value = ""; }
  }

  function handleNotesSearch(v){ notesSearch = v || ""; Renders.notes(); }
  function cycleNotesSort(){
    if(notesSort === "newest") notesSort = "oldest";
    else if(notesSort === "oldest") notesSort = "alpha";
    else notesSort = "newest";
    Renders.notes();
  }
  function createNote(){ const note = NotesStore.create(); openNoteEditor(note.id); }
  function openNoteEditor(id){
    const note = NotesStore.get(id); if(!note) return;
    currentNoteId = id;
    $("noteTitleInput").value = note.title || "";
    $("noteBodyInput").value = note.body || "";
    const st = $("noteSaveStatus"); st.textContent = ""; st.className = "save-status";
    $("noteEditorHint").textContent = "آخرین ویرایش: " + new Date(note.updatedAt).toLocaleString("fa-IR");
    $("noteEditor").classList.add("show");
    document.body.style.overflow = "hidden";
    setTimeout(() => { $("noteTitleInput").focus(); }, 200);
  }
  function closeNoteEditor(){
    if(noteSaveTimer){ clearTimeout(noteSaveTimer); noteSaveTimer = null; saveCurrentNote(true); }
    $("noteEditor").classList.remove("show");
    document.body.style.overflow = "";
    currentNoteId = null;
    Renders.notes();
  }
  function saveCurrentNote(silent){
    if(!currentNoteId) return;
    const note = NotesStore.get(currentNoteId); if(!note) return;
    const title = $("noteTitleInput").value;
    const body = $("noteBodyInput").value;
    if(title === note.title && body === note.body) return;
    NotesStore.update(currentNoteId, { title, body });
    if(!silent){
      const st = $("noteSaveStatus");
      st.className = "save-status saved"; st.textContent = "ذخیره شد ✓";
      setTimeout(() => { if(st.textContent === "ذخیره شد ✓"){ st.textContent = ""; st.className = "save-status"; } }, 1800);
    }
    $("noteEditorHint").textContent = "آخرین ویرایش: " + new Date(note.updatedAt).toLocaleString("fa-IR");
  }
  function onNoteInput(){
    const st = $("noteSaveStatus");
    st.className = "save-status saving"; st.textContent = "در حال ذخیره...";
    if(noteSaveTimer) clearTimeout(noteSaveTimer);
    noteSaveTimer = setTimeout(() => saveCurrentNote(false), 500);
  }
  function deleteCurrentNote(){
    if(!currentNoteId) return;
    const id = currentNoteId;
    UI.confirm("این یادداشت حذف شود؟", () => {
      const payload = NotesStore.remove(id);
      $("noteEditor").classList.remove("show");
      document.body.style.overflow = "";
      currentNoteId = null;
      Renders.notes();
      if(payload) UI.toastWithUndo("یادداشت حذف شد", () => { NotesStore.restore(payload); Renders.notes(); UI.toast("یادداشت بازیابی شد ✅"); });
    });
  }
  function deleteNote(id){
    const payload = NotesStore.remove(id); if(!payload) return;
    Renders.notes();
    UI.toastWithUndo("یادداشت حذف شد", () => { NotesStore.restore(payload); Renders.notes(); UI.toast("یادداشت بازیابی شد ✅"); });
  }
  function toggleNotePin(id){ NotesStore.togglePin(id); Renders.notes(); }

  function openTimePicker(targetId) {
    timeContext.target = targetId;
    const val = $(targetId).value || "00:00";
    const [h, m] = val.split(":");
    timeContext.hour = h; timeContext.minute = m;
    renderTimeGrid();
    $("timePicker").classList.add("show");
  }
  function closeTimePicker(){ $("timePicker").classList.remove("show"); }
  function renderTimeGrid(){
    let hHtml = "";
    for(let i=0; i<24; i++){
      const h = String(i).padStart(2, "0");
      hHtml += `<div class="time-cell ${timeContext.hour === h ? "selected" : ""}" onclick="Handlers.selectTime('hour','${h}')">${toPersianNumber(h)}</div>`;
    }
    $("hourGrid").innerHTML = hHtml;
    let mHtml = "";
    for(let i=0; i<60; i+=5){
      const m = String(i).padStart(2, "0");
      mHtml += `<div class="time-cell ${timeContext.minute === m ? "selected" : ""}" onclick="Handlers.selectTime('minute','${m}')">${toPersianNumber(m)}</div>`;
    }
    $("minuteGrid").innerHTML = mHtml;
    $("timePickerDisplay").textContent = toPersianNumber(timeContext.hour) + ":" + toPersianNumber(timeContext.minute);
  }
  function selectTime(type, val){ if(type === 'hour') timeContext.hour = val; else timeContext.minute = val; renderTimeGrid(); }
  function saveTime(){
    if(!timeContext.target) return;
    const timeStr = `${timeContext.hour}:${timeContext.minute}`;
    $(timeContext.target).value = timeStr;
    $(timeContext.target).querySelector("span").textContent = toPersianNumber(timeContext.hour) + ":" + toPersianNumber(timeContext.minute);
    closeTimePicker();
  }

  function openOccasionPicker(targetId) {
    occContext.target = targetId;
    const val = $(targetId).value;
    if(val) { const [y, m, d] = val.split("/").map(Number); occContext.month = m; occContext.day = d; }
    else { occContext.month = 1; occContext.day = 1; }
    const menu = $("occMonthMenu");
    menu.innerHTML = MONTHS.map((m, i) => {
      const isSel = occContext.month === i+1;
      return `<button type="button" class="custom-select-option ${isSel ? "selected" : ""}" data-value="${i+1}" onclick="Handlers.selectOccasionMonth(${i+1})"><span class="cs-opt-label">${m}</span><span class="cs-tick">${isSel ? "✓" : ""}</span></button>`;
    }).join("");
    $("occMonthLabel").textContent = MONTHS[occContext.month-1];
    renderOccasionDays();
    $("occasionPicker").classList.add("show");
  }
  function closeOccasionPicker(){ $("occasionPicker").classList.remove("show"); }
  function selectOccasionMonth(month){
    occContext.month = month;
    $("occMonthLabel").textContent = MONTHS[month-1];
    $("occMonthMenu").querySelectorAll(".custom-select-option").forEach(opt => {
      const isMatch = +opt.dataset.value === month;
      opt.classList.toggle("selected", isMatch);
      const tick = opt.querySelector(".cs-tick"); if(tick) tick.textContent = isMatch ? "✓" : "";
    });
    $("occMonthSelect").classList.remove("open");
    renderOccasionDays();
  }
  function renderOccasionDays(){
    let daysInMonth;
    if(occContext.month <= 6) daysInMonth = 31;
    else if(occContext.month <= 11) daysInMonth = 30;
    else { const [cy] = Dates.today().split("/").map(Number); daysInMonth = Dates.monthData(cy, 12).length; }
    let dHtml = "";
    for(let i=1; i<=daysInMonth; i++){
      dHtml += `<div class="time-cell ${occContext.day === i ? "selected" : ""}" onclick="Handlers.selectOccasionDay(${i})">${toPersianNumber(i)}</div>`;
    }
    $("occDayGrid").innerHTML = dHtml;
  }
  function selectOccasionDay(d){ occContext.day = d; renderOccasionDays(); }
  function saveOccasionDate(){
    if(!occContext.target) return;
    const [cy] = Dates.today().split("/").map(Number);
    const maxDay = Dates.monthData(cy, occContext.month).length;
    const day = Math.min(occContext.day, maxDay);
    const dateStr = Dates.make(cy, occContext.month, day);
    $(occContext.target).value = dateStr;
    $(occContext.target).querySelector("span").textContent = Dates.formatShort(dateStr);
    closeOccasionPicker();
  }

  function renderSubtasks(context){
    const containerId = context === "create" ? "taskSubtasksList" : "editSubtasksList"; const container = $(containerId); if(!container) return;
    const list = subtaskContexts[context]; if(!list.length){ container.innerHTML = ""; return; }
    container.innerHTML = list.map(s => `<div class="subtask-edit-row"><input type="text" value="${escapeHTML(s.text)}" placeholder="عنوان زیرکار" data-subtask-id="${s.id}"><button type="button" class="remove-subtask" onclick="Handlers.removeSubtask('${context}','${s.id}')">×</button></div>`).join("");
  }
  function addSubtask(context){ subtaskContexts[context].push({ id: Date.now() + Math.random(), text: "", done: false }); renderSubtasks(context); }
  function removeSubtask(context, id){
    const currentList = subtaskContexts[context];
    const containerId = context === "create" ? "taskSubtasksList" : "editSubtasksList";
    const rows = [...document.querySelectorAll(`#${containerId} input[data-subtask-id]`)];
    rows.forEach(row => { const s = currentList.find(x => String(x.id) === String(row.dataset.subtaskId)); if(s) s.text = row.value; });
    subtaskContexts[context] = currentList.filter(s => String(s.id) !== String(id));
    renderSubtasks(context);
  }
  function collectSubtasks(context){
    const containerId = context === "create" ? "taskSubtasksList" : "editSubtasksList";
    const rows = [...document.querySelectorAll(`#${containerId} input[data-subtask-id]`)];
    return rows.map(row => { const id = row.dataset.subtaskId; const existing = subtaskContexts[context].find(s => String(s.id) === String(id)); return { id: existing ? existing.id : (Date.now() + Math.random()), text: row.value.trim() }; }).filter(s => s.text);
  }

  function triggerCheckAnimation(type, id){
    recentlyChecked.add(type + ":" + String(id));
    setTimeout(() => recentlyChecked.delete(type + ":" + String(id)), 700);
  }

  function addTask(){
    const title = $("taskTitle").value.trim(); const date = $("taskDate").value; const endDate = $("taskEndDate").value || null;
    if(!title) return UI.toast("عنوان کار را وارد کن.","error");
    if(!date) return UI.toast("تاریخ انجام را انتخاب کن.","error");
    if(endDate && endDate < date) return UI.toast("تاریخ پایان نمی‌تواند قبل از شروع باشد.","error");
    const subtasks = collectSubtasks("create");
    Store.addTask({ text:title, date, endDate, priority:$("taskPriority").value, repeat:$("taskRepeat").value, time:$("taskTime").value || null, subtasks });
    $("taskTitle").value = ""; $("taskDate").value = ""; $("taskDate").querySelector("span").textContent = "انتخاب تاریخ شمسی";
    $("taskEndDate").value = ""; $("taskEndDate").querySelector("span").textContent = "اختیاری (یک‌روزه)";
    $("taskTime").value = ""; $("taskTime").querySelector("span").textContent = "انتخاب ساعت";
    setCustomSelect("taskRepeat", "once");
    setPriority("taskPriority","normal"); $("taskPresetLabel").textContent = "انتخاب عنوان آماده (اختیاری) ⌄"; subtaskContexts.create = []; renderSubtasks("create");
    selectedDate = date; Renders.renderAll(); UI.toast("کار جدید ثبت شد ✅");
  }
  function addOccasion(){
    const title = $("occasionTitle").value.trim(); const date = $("occasionDate").value;
    if(!title) return UI.toast("نام مناسبت را وارد کن.","error");
    if(!date) return UI.toast("تاریخ مناسبت را انتخاب کن.","error");
    Store.addOccasion({ title, date, repeat:true });
    $("occasionTitle").value = ""; $("occasionDate").value = ""; $("occasionDate").querySelector("span").textContent = "انتخاب روز و ماه";
    $("occasionPresetLabel").textContent = "انتخاب عنوان آماده (اختیاری) ⌄";
    Renders.renderAll(); UI.toast("مناسبت ثبت شد 🎉");
  }
  function addHabit(){
    const title = $("habitTitle").value.trim(); const days = [...document.querySelectorAll("#habitDays input:checked")].map(x => +x.value);
    if(!title) return UI.toast("عنوان عادت را وارد کن.","error");
    if(!days.length) return UI.toast("حداقل یک روز را انتخاب کن.","error");
    Store.addHabit({ title, days }); $("habitTitle").value = ""; document.querySelectorAll("#habitDays input").forEach(x => x.checked = false);
    $("habitForm").classList.remove("show"); Renders.renderAll(); UI.toast("عادت جدید ثبت شد 🌱");
  }
  function toggleTaskOn(id, date, checked){
    triggerCheckAnimation("task", id);
    Store.toggleTaskOn(id, date, checked);
    setTimeout(() => Renders.renderAll(), 50);
  }
  function toggleSubtask(taskId, subId, date, checked){ Store.toggleSubtask(taskId, subId, date, checked); setTimeout(() => Renders.renderAll(), 50); }
  function toggleHabit(id, date, checked){
    triggerCheckAnimation("habit", id);
    Store.setHabitCheck(id, date, checked);
    setTimeout(() => Renders.renderAll(), 50);
  }
  function togglePriorityMenu(id){ document.querySelectorAll(".priority-select").forEach(el => { if(el.id !== id) el.classList.remove("open"); }); const el = $(id); if(el) el.classList.toggle("open"); }
  function setPriority(inputId, value){
    const input = $(inputId); if(!input) return; input.value = value;
    const isNew = inputId === "taskPriority"; const selectId = isNew ? "taskPrioritySelect" : "editPrioritySelect"; const labelId = isNew ? "taskPriorityLabel" : "editPriorityLabel";
    const select = $(selectId), label = $(labelId); if(label) label.textContent = PRIORITIES[value].label;
    if(select){
      select.querySelectorAll(".priority-option").forEach(opt => { opt.classList.remove("selected"); const tick = opt.querySelector("span:last-child"); if(tick) tick.textContent = ""; });
      const opts = [...select.querySelectorAll(".priority-option")]; const idx = { normal:0, important:1, urgent:2 }[value];
      if(opts[idx]){ opts[idx].classList.add("selected"); const tick = opts[idx].querySelector("span:last-child"); if(tick) tick.textContent = "✓"; }
      select.classList.remove("open");
    }
  }
  function deleteTask(id){
    const payload = Store.deleteTask(id); if(!payload) return; Renders.renderAll();
    UI.toastWithUndo("کار حذف شد", () => { Store.restoreTask(payload); Renders.renderAll(); UI.toast("کار بازیابی شد ✅"); });
  }
  function deleteOccasion(id){
    const payload = Store.deleteOccasion(id); if(!payload) return; Renders.renderAll();
    UI.toastWithUndo("مناسبت حذف شد", () => { Store.restoreOccasion(payload); Renders.renderAll(); UI.toast("مناسبت بازیابی شد ✅"); });
  }
  function deleteHabit(id){
    const payload = Store.deleteHabit(id); if(!payload) return; Renders.renderAll();
    UI.toastWithUndo("عادت حذف شد", () => { Store.restoreHabit(payload); Renders.renderAll(); UI.toast("عادت بازیابی شد ✅"); });
  }
  function openEdit(type, id){
    let item;
    if(type === "task") item = Store.state.tasks.find(x => String(x.id) === String(id));
    else if(type === "occasion") item = Store.state.occasions.find(x => String(x.id) === String(id));
    else if(type === "habit") item = Store.state.habits.find(x => String(x.id) === String(id));
    if(!item) return;
    editing = { type, id };
    let title = "", body = "", onSave = saveEdit;
    if(type === "task"){
      const t = item;
      const priority = t.priority || "normal"; subtaskContexts.edit = (t.subtasks || []).map(s => ({ id: s.id, text: s.text }));
      title = "ویرایش کار";
      const repeatOptionsHTML = Object.entries(REPEAT_LABELS).map(([v,l]) => {
        const isSel = t.repeat === v;
        return `<button type="button" class="custom-select-option ${isSel ? "selected" : ""}" data-value="${v}" onclick="Handlers.setCustomSelect('editRepeat','${v}')"><span class="cs-opt-label">${l}</span><span class="cs-tick">${isSel ? "✓" : ""}</span></button>`;
      }).join("");
      body = `<div class="edit-fields">
        <label>عنوان کار</label><input class="edit-input" id="editTitle" value="${escapeHTML(t.text)}">
        <label>تاریخ شروع</label><div class="date-input" id="editDate" readonly value="${t.date}" onclick="Handlers.openPicker('editDate')"><span>${Dates.format(t.date)}</span><i>📅</i></div>
        <label>تاریخ پایان (اختیاری)</label><div class="date-input" id="editEndDate" readonly value="${t.endDate || ""}" onclick="Handlers.openPicker('editEndDate')"><span>${t.endDate ? Dates.format(t.endDate) : "یک‌روزه"}</span><i>🏁</i></div>
        <label>ساعت (اختیاری)</label><div class="date-input" id="editTime" readonly value="${t.time || ""}" onclick="Handlers.openTimePicker('editTime')"><span>${t.time ? toPersianNumber(t.time) : "انتخاب ساعت"}</span><i>🕐</i></div>
        <label>تکرار</label>
        <div class="custom-select" id="editRepeatSelect">
          <button type="button" class="custom-select-trigger" onclick="Handlers.toggleCustomSelect('editRepeatSelect')"><span class="cs-label" id="editRepeatLabel">${REPEAT_LABELS[t.repeat] || "یک‌بار"}</span><span class="cs-arrow">⌄</span></button>
          <div class="custom-select-menu">${repeatOptionsHTML}</div>
          <input type="hidden" id="editRepeat" value="${t.repeat || 'once'}">
        </div>
        <label>اولویت</label><input type="hidden" id="editPriority" value="${priority}">
        <div class="priority-select" id="editPrioritySelect">
          <button type="button" class="priority-trigger" onclick="Handlers.togglePriorityMenu('editPrioritySelect')"><span id="editPriorityLabel">${PRIORITIES[priority].label}</span><span class="priority-arrow">⌄</span></button>
          <div class="priority-menu">${["normal","important","urgent"].map(p => `<button type="button" class="priority-option ${p===priority?"selected":""}" onclick="Handlers.setPriority('editPriority','${p}')"><span><i class="priority-dot priority-${p}"></i>${PRIORITIES[p].label}</span><span>${p===priority?"✓":""}</span></button>`).join("")}</div>
        </div>
        <label>زیرکارها</label><div id="editSubtasksList"></div>
        <button type="button" class="add-subtask-btn" onclick="Handlers.addSubtask('edit')">+ افزودن زیرکار</button>
      </div>`;
    } else if(type === "occasion"){
      const o = item;
      title = "ویرایش مناسبت"; body = `<div class="edit-fields">
        <label>عنوان مناسبت</label><input class="edit-input" id="editTitle" value="${escapeHTML(o.title)}">
        <label>تاریخ مناسبت (روز و ماه)</label><div class="date-input" id="editDate" readonly value="${o.date}" onclick="Handlers.openOccasionPicker('editDate')"><span>${Dates.formatShort(o.date)}</span><i>🎂</i></div>
        <label class="repeat-toggle"><input type="checkbox" id="editRepeatYearly" ${o.repeat!==false?"checked":""}><span>هر سال تکرار شود</span></label>
      </div>`;
    } else if(type === "habit"){
      const h = item;
      title = "ویرایش عادت"; body = `<div class="edit-fields">
        <label>عنوان عادت</label><input class="edit-input" id="editTitle" value="${escapeHTML(h.title)}">
        <label>روزهای انجام عادت</label><div class="habit-days" id="editHabitDays">${WEEKDAYS.map((day,i) => `<label class="habit-day-option"><input type="checkbox" value="${i}" ${h.days.includes(i)?"checked":""}>${day}</label>`).join("")}</div>
      </div>`;
    }
    UI.openEditModal({ title, bodyHTML: body, onSave });
    if(type === "task"){
      $("editDate").value = item.date;
      $("editEndDate").value = item.endDate || "";
      $("editTime").value = item.time || "";
      renderSubtasks("edit");
    } else if(type === "occasion"){
      $("editDate").value = item.date;
    }
  }
  function saveEdit(){
    if(!editing) return; const titleEl = $("editTitle"); const title = titleEl ? titleEl.value.trim() : ""; if(!title) return UI.inlineError("عنوان را وارد کن.");
    if(editing.type === "task"){
      const date = $("editDate").value; const endDate = $("editEndDate").value || null; if(!date) return UI.inlineError("تاریخ شروع را انتخاب کن.");
      if(endDate && endDate < date) return UI.inlineError("تاریخ پایان نمی‌تواند قبل از شروع باشد.");
      const subtasks = collectSubtasks("edit"); Store.updateTask(editing.id, { text:title, date, endDate, time:$("editTime").value || null, repeat:$("editRepeat").value, priority:$("editPriority").value, subtasks });
    } else if(editing.type === "occasion"){
      const date = $("editDate").value; if(!date) return UI.inlineError("تاریخ مناسبت را انتخاب کن.");
      Store.updateOccasion(editing.id, { title, date, repeat:$("editRepeatYearly").checked });
    } else if(editing.type === "habit"){
      const days = [...document.querySelectorAll("#editHabitDays input:checked")].map(x => +x.value); if(!days.length) return UI.inlineError("حداقل یک روز را انتخاب کن.");
      Store.updateHabit(editing.id, { title, days });
    }
    editing = null; UI.closeModal(); Renders.renderAll(); UI.toast("تغییرات ذخیره شد ✅");
  }
  function togglePreset(type){ const dd = $(type+"Dropdown"); Object.values({ task:$("taskDropdown"), occasion:$("occasionDropdown") }).forEach(el => { if(el && el.id !== dd.id) el.classList.remove("open"); }); dd.classList.toggle("open"); }
  function choosePreset(type, index){
    const list = type === "task" ? Store.state.taskTitles : Store.state.occasionTitles; const val = list[index]; if(val == null) return;
    if(type === "task"){ $("taskTitle").value = val; $("taskPresetLabel").textContent = val; } else { $("occasionTitle").value = val; $("occasionPresetLabel").textContent = val; }
    $(type+"Dropdown").classList.remove("open");
  }
  function addPreset(type){
    const input = $(type === "task" ? "newTaskPreset" : "newOccasionPreset"); const value = input.value.trim();
    if(!value) return UI.toast("عنوان را وارد کن.","error"); if(!Store.addPreset(type, value)) return UI.toast("این عنوان از قبل وجود دارد.","error");
    input.value = ""; Renders.titleLists(); UI.toast("عنوان اضافه شد.");
  }
  function deletePreset(type, index){ UI.confirm("این عنوان از فهرست آماده حذف شود؟", () => { Store.removePreset(type, index); Renders.titleLists(); }); }

  function openPicker(id){
    activePicker = id; let fallback = selectedDate; if(id === "reportDateInput") fallback = reportDate;
    const v = $(id).value || fallback; const [y,m] = v.split("/").map(Number); pickerYear = y; pickerMonth = m;
    renderPicker(); $("datePicker").classList.add("show");
  }
  function closePicker(){ $("datePicker").classList.remove("show"); activePicker = null; }
  function renderPicker(){
    $("pickerTitle").textContent = MONTHS[pickerMonth-1] + " " + toPersianNumber(pickerYear);
    const grid = $("pickerGrid"); grid.innerHTML = ""; const data = Dates.monthData(pickerYear, pickerMonth); if(!data.length) return;
    for(let i=0;i<(data[0].weekday+1)%7;i++) grid.appendChild(document.createElement("div"));
    const today = Dates.today(); const currentValue = activePicker ? $(activePicker).value : "";
    data.forEach(x => {
      const d = Dates.make(pickerYear, pickerMonth, x.day); const b = document.createElement("button"); b.className = "day";
      if(d === today) b.classList.add("today"); if(d === currentValue) b.classList.add("selected");
      b.textContent = toPersianNumber(x.day); b.onclick = () => pickDate(d); grid.appendChild(b);
    });
  }
  function pickDate(d){
    if(!activePicker) return closePicker(); $(activePicker).value = d;
    if(activePicker === "reportDateInput"){ reportDate = d; Renders.reports(); }
    else if(activePicker === "taskDate" || activePicker === "taskEndDate" || activePicker === "editDate" || activePicker === "editEndDate"){
      const span = $(activePicker).querySelector("span"); if(span) span.textContent = Dates.format(d);
    }
    closePicker();
  }
  function pickerChangeMonth(delta){ const n = Dates.addMonths(pickerYear, pickerMonth, delta); pickerYear = n.year; pickerMonth = n.month; renderPicker(); }
  function pickerToday(){ pickDate(Dates.today()); }
  function switchReport(mode){
    $("dailyReport").style.display = mode === "daily" ? "block" : "none"; $("weeklyReport").style.display = mode === "weekly" ? "block" : "none"; $("monthlyReport").style.display = mode === "monthly" ? "block" : "none";
    $("dailyTab").classList.toggle("active", mode === "daily"); $("weeklyTab").classList.toggle("active", mode === "weekly"); $("monthlyTab").classList.toggle("active", mode === "monthly");
    try{ Renders.reports(); }catch(e){}
  }
  function changeReportDate(delta){ reportDate = Dates.shift(reportDate, delta); $("reportDateInput").value = reportDate; Renders.reports(); }
  function changeReportWeek(delta){ reportDate = Dates.shift(reportDate, delta*7); $("reportDateInput").value = reportDate; Renders.reports(); }
  function changeReportMonth(delta){ const [y,m,d] = reportDate.split("/").map(Number); const n = Dates.addMonths(y, m, delta); const days = Dates.monthData(n.year, n.month).length || 1; reportDate = Dates.make(n.year, n.month, Math.min(d, days)); $("reportDateInput").value = reportDate; Renders.reports(); }
  function setAccent(v){ if(!ACCENTS[v]) return; Store.setAppearance({ accent:v }); Renders.applyAppearance(); }
  function setTheme(v){
    Store.setAppearance({ theme:["light","dark","auto"].includes(v) ? v : "light" });
    Renders.applyAppearance();
    const label = $("themeSelectLabel");
    if(label){ label.textContent = THEME_LABELS[Store.state.appearance.theme]; }
    const box = $("themeSelectBox");
    if(box){
      box.querySelectorAll(".custom-select-option").forEach(opt => {
        const isMatch = opt.dataset.value === Store.state.appearance.theme;
        opt.classList.toggle("selected", isMatch);
        const tick = opt.querySelector(".cs-tick"); if(tick) tick.textContent = isMatch ? "✓" : "";
      });
      box.classList.remove("open");
    }
  }
  function setFontSize(v){
    Store.setAppearance({ fontSize:["small","medium","large"].includes(v)?v:"medium" });
    Renders.applyAppearance();
    const label = $("fontSelectLabel");
    if(label){ label.textContent = FONT_LABELS[Store.state.appearance.fontSize]; }
    const box = $("fontSelectBox");
    if(box){
      box.querySelectorAll(".custom-select-option").forEach(opt => {
        const isMatch = opt.dataset.value === Store.state.appearance.fontSize;
        opt.classList.toggle("selected", isMatch);
        const tick = opt.querySelector(".cs-tick"); if(tick) tick.textContent = isMatch ? "✓" : "";
      });
      box.classList.remove("open");
    }
  }
  function setCleanupOption(key, value){ Store.setCleanup(key, value); Renders.renderAll(); }
  function handleSearch(value){ searchState.query = value || ""; Renders.renderSearchResults(); }
  function setFilter(filter){ searchState.filter = filter; document.querySelectorAll(".filter-chip").forEach(c => c.classList.toggle("active", c.dataset.filter === filter)); Renders.renderSearchResults(); }
  function exportBackup(){
    const blob = new Blob([JSON.stringify(Store.exportData(), null, 2)], { type:"application/json" }); const url = URL.createObjectURL(blob); const a = document.createElement("a");
    a.href = url; a.download = "nova-backup-" + Dates.today().replaceAll("/","-") + ".json"; document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url); UI.toast("فایل پشتیبان ساخته شد 💾");
  }
  function importBackup(event){
    const file = event.target.files && event.target.files[0]; if(!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(reader.result); const data = parsed.data || parsed; if(!Store.importData(data)) throw new Error("invalid");
        $("deleteDone").checked = !!Store.state.cleanupSettings.deleteDone; $("deleteUndone").checked = !!Store.state.cleanupSettings.deleteUndone;
        Renders.applyAppearance(); Renders.renderAll(); Renders.titleLists(); UI.toast("اطلاعات با موفقیت بازیابی شد ✅");
      } catch(e){ UI.message("فایل انتخاب‌شده معتبر نیست یا ساختار آن با پشتیبان نُوا سازگار نیست.", { title:"خطا در بازیابی", icon:"⚠️" }); }
      event.target.value = "";
    };
    reader.onerror = () => { UI.message("خواندن فایل با مشکل مواجه شد.", { title:"خطا", icon:"⚠️" }); event.target.value = ""; };
    reader.readAsText(file);
  }
  function confirmReset(){ UI.confirm("تمام اطلاعات نُوا پاک می‌شوند (شامل یادداشت‌ها). آیا مطمئنی؟", doReset, { title:"بازنشانی کامل نُوا", yes:"بله، همه را پاک کن" }); }
  function doReset(){
    Store.reset(); selectedDate = reportDate = Dates.today(); calendarYear = +selectedDate.split("/")[0]; calendarMonth = +selectedDate.split("/")[1];
    pickerYear = calendarYear; pickerMonth = calendarMonth; searchState = { query: "", filter: "all" }; subtaskContexts = { create: [], edit: [] };
    notesSearch = ""; notesSort = "newest"; currentNoteId = null;
    $("searchInput").value = ""; document.querySelectorAll(".filter-chip").forEach(c => c.classList.toggle("active", c.dataset.filter === "all"));
    $("deleteDone").checked = false; $("deleteUndone").checked = false; $("taskTitle").value = ""; $("occasionTitle").value = ""; $("habitTitle").value = "";
    $("taskDate").value = ""; $("taskDate").querySelector("span").textContent = "انتخاب تاریخ شمسی"; $("taskEndDate").value = ""; $("taskEndDate").querySelector("span").textContent = "اختیاری (یک‌روزه)";
    $("taskTime").value = ""; $("taskTime").querySelector("span").textContent = "انتخاب ساعت";
    setCustomSelect("taskRepeat", "once");
    document.querySelectorAll("#habitDays input").forEach(x => x.checked = false); document.querySelectorAll(".form-box").forEach(x => x.classList.remove("show"));
    closePicker(); editing = null; Renders.applyAppearance(); Renders.renderAll(); Renders.titleLists(); UI.closeModal(); UI.toast("نُوا به حالت اولیه برگشت.");
  }
  function requestNotificationPermission(){
    if(!("Notification" in window)) return UI.toast("مرورگر پشتیبانی نمی‌کند", "error");
    Notification.requestPermission().then(perm => {
      Renders.updateNotifStatusUI();
      if(perm === "granted"){
        Notifier.start(); UI.toast("یادآور فعال شد ✅");
        setTimeout(() => {
          try {
            if(navigator.serviceWorker && navigator.serviceWorker.ready){
              navigator.serviceWorker.ready.then(reg => reg.showNotification("🔔 یادآور نُوا", { body: "یادآور با موفقیت فعال شد.", dir:"rtl", lang:"fa", icon:"/static/icon-192.png" })).catch(()=>{ new Notification("🔔 یادآور نُوا", { body: "یادآور فعال شد ✅", dir:"rtl" }); });
            } else { new Notification("🔔 یادآور نُوا", { body: "یادآور فعال شد ✅", dir:"rtl" }); }
          } catch(e){}
        }, 500);
      } else if(perm === "denied"){
        UI.message("اجازه‌ی نمایش نوتیفیکیشن داده نشد. از تنظیمات مرورگر گوشی، نوتیفیکیشن این سایت را فعال کن.", { title:"اجازه داده نشد", icon:"⚠️" });
      }
    }).catch(() => {});
  }
  function applyCheckAnimations(){
    if(!recentlyChecked.size) return;
    recentlyChecked.forEach(key => {
      const [type, id] = key.split(":");
      const sel = type === "task" ? `[data-task-id="${id}"]` : `[data-habit-id="${id}"]`;
      document.querySelectorAll(sel).forEach(el => el.classList.add("just-checked"));
    });
    setTimeout(() => { document.querySelectorAll(".just-checked").forEach(el => el.classList.remove("just-checked")); }, 700);
  }

  document.addEventListener("click", e => {
    if(!e.target.closest(".priority-select")) document.querySelectorAll(".priority-select").forEach(el => el.classList.remove("open"));
    if(!e.target.closest(".preset-dropdown")) document.querySelectorAll(".preset-dropdown").forEach(el => el.classList.remove("open"));
    if(!e.target.closest(".custom-select")) document.querySelectorAll(".custom-select").forEach(el => el.classList.remove("open"));
    const opt = e.target.closest(".preset-option"); if(opt && opt.dataset.presetType) choosePreset(opt.dataset.presetType, +opt.dataset.presetIndex);
  });
  document.addEventListener("keydown", e => {
    if(e.key !== "Escape") return;
    if($("noteEditor").classList.contains("show")) return closeNoteEditor();
    document.querySelectorAll(".custom-select").forEach(el => el.classList.remove("open"));
    if($("datePicker").classList.contains("show")) return closePicker();
    if($("timePicker").classList.contains("show")) return closeTimePicker();
    if($("occasionPicker").classList.contains("show")) return closeOccasionPicker();
    if($("novaModal").classList.contains("show")){ UI.closeModal(); editing = null; }
  });

  return {
    getSelectedDate, getCalendarState, getReportDate, getSearchState, getNotesSearch, getNotesSort,
    showPage, selectDate, changeMonth, goToday, showForm,
    toggleCustomSelect, setCustomSelect,
    handleNotesSearch, cycleNotesSort, createNote, openNoteEditor, closeNoteEditor, onNoteInput, deleteCurrentNote, deleteNote, toggleNotePin, saveCurrentNote,
    openTimePicker, closeTimePicker, selectTime, saveTime,
    openOccasionPicker, closeOccasionPicker, selectOccasionMonth, renderOccasionDays, selectOccasionDay, saveOccasionDate,
    addSubtask, removeSubtask, addTask, addOccasion, addHabit, toggleTaskOn, toggleSubtask, toggleHabit, togglePriorityMenu, setPriority,
    deleteTask, deleteOccasion, deleteHabit, openEdit, saveEdit, togglePreset, addPreset, deletePreset, openPicker, closePicker, pickerChangeMonth, pickerToday,
    switchReport, changeReportDate, changeReportWeek, changeReportMonth, setAccent, setTheme, setFontSize, setCleanupOption, handleSearch, setFilter, exportBackup, importBackup, confirmReset,
    requestNotificationPermission, applyCheckAnimations
  };
})();

(function boot(){
  Store.init(); NotesStore.init(); Renders.applyAppearance();
  $("deleteDone").checked = !!Store.state.cleanupSettings.deleteDone; $("deleteUndone").checked = !!Store.state.cleanupSettings.deleteUndone;
  $("deleteDone").addEventListener("change", e => Handlers.setCleanupOption("deleteDone", e.target.checked));
  $("deleteUndone").addEventListener("change", e => Handlers.setCleanupOption("deleteUndone", e.target.checked));
  $("noteTitleInput").addEventListener("input", Handlers.onNoteInput);
  $("noteBodyInput").addEventListener("input", Handlers.onNoteInput);
  Renders.home(); Renders.titleLists(); Renders.updateNotifStatusUI();
  const mq = window.matchMedia("(prefers-color-scheme: dark)");
  const onSchemeChange = () => { if(Store.state.appearance.theme === "auto") Renders.applyAppearance(); };
  if(mq.addEventListener) mq.addEventListener("change", onSchemeChange); else if(mq.addListener) mq.addListener(onSchemeChange);
  if("serviceWorker" in navigator){ window.addEventListener("load", () => { navigator.serviceWorker.register("/sw.js").catch(() => {}); }); }
  if("Notification" in window && Notification.permission === "granted") Notifier.start();
  const origRenderAll = Renders.renderAll;
  Renders.renderAll = function(){ origRenderAll.apply(Renders, arguments); setTimeout(() => Handlers.applyCheckAnimations(), 30); };
})();
</script>
</body>
</html>"""

@app.route("/")
def home():
    return TEMPLATE

@app.route("/manifest.json")
def manifest():
    return Response(json.dumps(MANIFEST, ensure_ascii=False), mimetype="application/manifest+json")

@app.route("/sw.js")
def service_worker():
    return Response(SW_JS, mimetype="application/javascript")

@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory(os.path.join(BASE_DIR, "static"), filename)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
