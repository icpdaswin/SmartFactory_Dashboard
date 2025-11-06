// Core SPA + i18n + dark mode + charts + sockets + history export + AI demo
const socket = io();
let lang = "en";
const pages = ["dashboard","devices","detail","ai_diagnosis","history","alerts","settings"];

// Dark mode
function applyTheme(theme){ document.documentElement.classList.toggle('dark', theme==='dark'); }
document.getElementById('themeToggle').addEventListener('click', ()=>{
  const cur = localStorage.getItem('theme') || 'light';
  const n = cur==='light'?'dark':'light';
  localStorage.setItem('theme', n); applyTheme(n);
});
applyTheme(localStorage.getItem('theme') || 'light');

// detect language
function detectLanguage(){
  const saved = localStorage.getItem('lang'); if (saved) return saved;
  const nav = navigator.language || 'en';
  if (nav.startsWith('zh-TW') || nav.startsWith('zh-HK') || nav.startsWith('zh-MO')) return 'zh_TW';
  if (nav.startsWith('zh-CN') || nav.startsWith('zh-SG')) return 'zh_CN';
  if (nav.startsWith('ja')) return 'ja';
  if (nav.startsWith('es')) return 'es';
  return 'en';
}
async function loadLanguage(l){
  try{
    const res = await fetch(`/api/lang/${l}`);
    const dict = await res.json();
    document.querySelectorAll('[data-i18n]').forEach(el=>{
      const k = el.dataset.i18n;
      if (dict[k]) el.textContent = dict[k];
    });
  }catch(e){ console.error('i18n load failed', e); }
}
document.getElementById('langSelect').addEventListener('change', e=>{
  lang = e.target.value; localStorage.setItem('lang', lang); loadLanguage(lang);
});
lang = detectLanguage();
document.getElementById('langSelect').value = lang;
loadLanguage(lang);

// SPA nav
function showPage(id){
  pages.forEach(p=>document.getElementById(p).classList.add('hidden'));
  document.getElementById(id).classList.remove('hidden');
  if (id==='devices') loadDevices();
  if (id==='alerts') loadAlerts();
  if (id==='history') loadHistory();
  if (id==='ai_diagnosis') loadAI();
}
showPage('dashboard');

// Dashboard charts
const ctx = document.getElementById('chart_dashboard').getContext('2d');
const labels=[], up=[], down=[];
const chart = new Chart(ctx,{ type:'line', data:{ labels, datasets:[
  {label:'Upload (GB)', data:up, borderColor:'rgb(54,162,235)', tension:0.3},
  {label:'Download (GB)', data:down, borderColor:'rgb(255,99,132)', tension:0.3}
]}, options:{scales:{y:{beginAtZero:true}}}});

socket.on('dashboard_update', d=>{
  document.getElementById('dash_online').textContent=d.online;
  document.getElementById('dash_signal').textContent=d.avg_signal+'%';
  document.getElementById('dash_quality').textContent=d.avg_quality+'%';
  document.getElementById('dash_traffic').textContent=`${d.up}/${d.down} GB`;
  if (labels.length>10){labels.shift();up.shift();down.shift();}
  labels.push(d.time); up.push(d.up); down.push(d.down); chart.update();
});

// Devices
async function loadDevices(){
  const res = await fetch('/api/devices'); const devs = await res.json();
  const tb = document.getElementById('device_table'); tb.innerHTML='';
  devs.forEach(d=>{
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${d.no}</td><td>${d.name}</td><td>${d.ip}</td>
                    <td>${d.wifi}</td><td>${d.signal}%</td><td>${d.up}</td><td>${d.down}</td>`;
    tr.classList.add('hover:bg-blue-50','dark:hover:bg-gray-700','cursor-pointer');
    tr.onclick = ()=>loadDetail(d.no);
    tb.appendChild(tr);
  });
}

// Detail
let upChart, srcChart;
async function loadDetail(no){
  showPage('detail');
  const res = await fetch(`/api/device/${no}`); const d = await res.json();
  document.getElementById('detail_title').textContent = `Device ${no}`;
  document.getElementById('detail_ip').textContent = `IP: ${d.ip}`;

  if (upChart) upChart.destroy();
  upChart = new Chart(document.getElementById('chart_updown').getContext('2d'),{
    type:'line', data:{labels:Array.from({length:12},(_,i)=>i*2+':00'),
    datasets:[
      {label:'Upload (Mbps)',data:d.traffic_up,borderColor:'rgb(54,162,235)',tension:0.3},
      {label:'Download (Mbps)',data:d.traffic_down,borderColor:'rgb(75,192,192)',tension:0.3}
    ]}, options:{scales:{y:{beginAtZero:true}}}
  });

  if (srcChart) srcChart.destroy();
  srcChart = new Chart(document.getElementById('chart_sources').getContext('2d'),{
    type:'doughnut', data:{labels:d.sources.map(s=>s.label),
    datasets:[{data:d.sources.map(s=>s.value), backgroundColor:['#1E88E5','#42A5F5','#66BB6A','#FFA726','#BDBDBD']}]} }
  );
}

// AI
async function loadAI(){
  const res = await fetch('/api/pdm'); const data = await res.json();
  const ctx = document.getElementById('fftChart').getContext('2d');
  if (window.fftChart) window.fftChart.destroy();
  window.fftChart = new Chart(ctx,{type:'line', data:{labels:data.freq, datasets:[{label:'FFT', data:data.amp, borderColor:'rgb(255,159,64)'}]},
    options:{scales:{y:{beginAtZero:true}}}});
  const r = document.getElementById('ai_result');
  if (data.status==='Fault') r.innerHTML = `🔴 Fault (${data.confidence}%)`;
  else if (data.status==='Warning') r.innerHTML = `🟡 Warning (${data.confidence}%)`;
  else r.innerHTML = `🟢 Normal (${data.confidence}%)`;
}

// History
async function loadHistory(){
  const dev = document.getElementById('deviceSelect').value || 'Motor-A';
  const sd = document.getElementById('startDate').value || new Date(Date.now()-86400000).toISOString().slice(0,10);
  const ed = document.getElementById('endDate').value || new Date().toISOString().slice(0,10);
  const res = await fetch(`/api/history?device=${encodeURIComponent(dev)}&start=${sd} 00:00:00&end=${ed} 23:59:59`);
  const rows = await res.json();
  const el = document.getElementById('history_table');
  el.innerHTML = '<thead><tr><th>Timestamp</th><th>Device</th><th>Metric</th><th>Value</th></tr></thead>' +
    '<tbody>' + rows.map(r=>`<tr><td>${r.ts}</td><td>${r.device}</td><td>${r.metric}</td><td>${r.value}</td></tr>`).join('') + '</tbody>';
}
function exportData(fmt){
  const dev = document.getElementById('deviceSelect').value || 'Motor-A';
  const sd = document.getElementById('startDate').value || new Date(Date.now()-86400000).toISOString().slice(0,10);
  const ed = document.getElementById('endDate').value || new Date().toISOString().slice(0,10);
  window.open(`/api/export?device=${encodeURIComponent(dev)}&start=${sd} 00:00:00&end=${ed} 23:59:59&format=${fmt}`,'_blank');
}

// Alerts
async function loadAlerts(){
  const res = await fetch('/api/alerts'); const arr = await res.json();
  const tb = document.getElementById('alert_table'); tb.innerHTML='';
  arr.forEach(a=>{
    const tr=document.createElement('tr');
    tr.innerHTML=`<td>${a.time}</td><td>${a.level}</td><td>${a.msg}</td>`;
    if(a.level==='High') tr.classList.add('bg-red-100','dark:bg-red-900');
    tb.appendChild(tr);
  });
}
