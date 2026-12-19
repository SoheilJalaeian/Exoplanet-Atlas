'use strict';
const $ = id => document.getElementById(id);
const esc = v => String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const link = (url, label) => url?.startsWith('https://') ?
  `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)} ↗</a>` : esc(label);
const fmt = n => n == null ? '—' : n.toLocaleString('en-US', {maximumFractionDigits:2});
const pct = n => n == null ? '—' : fmt(n)+'%';
const temp = n => n == null ? 'Unknown' : fmt(n)+' °C';
const pair = (k,v) => `<dt>${k}</dt><dd>${v}</dd>`;
const fieldIds = ['search','radius','star','source','cohort','quality','case','compare'];
let info, view, page=0, ticket=0;
let selected={planet:'TRAPPIST-1 c',group:'Hyperthermophiles',scenario:'A'};
function label(s) {
  const k=info.scenarios[s];
  return k===0?'Equilibrium':(k>0?'+':'')+k+' K offset';
}
function showTab(name) {
  document.querySelectorAll('nav button').forEach(b=>{
    $(b.dataset.tab).hidden=b.dataset.tab!==name;
    b.setAttribute('aria-pressed', b.dataset.tab===name);
  });
}
function color(v) {
  if (v==null) return '';
  const stops=[[236,242,246],[164,221,212],[70,182,181],[20,121,134],[9,68,93]];
  const i=Math.min(3,Math.floor(v/25));
  const rgb=stops[i].map((c,j)=>Math.round(c+(stops[i+1][j]-c)*(v/25-i)));
  return `background:rgb(${rgb});color:${v>=72?'white':'#10273d'}`;
}
function matrix(s,compare) {
  const groups=info.groups.filter(g=>view.scores.some(r=>r.group===g));
  const names=groups.map(g=>`<th scope="col">${g}${view.scores.find(r=>r.group===g).quality==='exploratory'?' ◇':''}</th>`).join('');
  const rows=view.planets.map(p=>{
    const row=view.scores.filter(r=>r.planet===p.planet&&r.scenario===s);
    const cells=groups.map(g=>{
      const r=row.find(d=>d.group===g);
      const changed=compare&&view.scores.some(d=>d.planet===p.planet&&d.group===g&&d.sample_overlap_pct!==r.sample_overlap_pct);
      const text=`${p.planet} · ${g} · ${label(s)} · ${pct(r.sample_overlap_pct)} (${r.matches}/${r.pairs})`;
      return `<td><button data-cell="${view.scores.indexOf(r)}" aria-pressed="${selected===r}" title="${esc(text)}" aria-label="${esc(text)}" class="cell ${changed?'changed':''} ${r.pairs?'':'unknown'}" style="${color(r.sample_overlap_pct)}">${pct(r.sample_overlap_pct)}</button></td>`;
    }).join('');
    return `<tr><td class="name">${esc(p.planet)}<small>${temp(row[0].temperature_c)}</small></td>${cells}</tr>`;
  }).join('');
  return `<div class="map">${compare?'<h3>'+label(s)+'</h3>':''}<table aria-label="${label(s)}"><thead><tr><th>Planet · °C</th>${names}</tr></thead><tbody>${rows}</tbody></table></div>`;
}
function detail() {
  const r=selected,p=view.planets.find(x=>x.planet===r.planet);
  const records=info.records.filter(d=>d.group===r.group);
  const strain=d=>{
    const included=d.decision==='include';
    const match=r.matching_strains.split(' | ').includes(d.strain_id);
    const outcome=!included?d.decision.replaceAll('_',' '):r.temperature_c==null?'Unknown':match?'<strong>Inside</strong>':r.temperature_c<+d.min_c?'Below':'Above';
    return `<div class="strain">${link(d.source,d.strain_id)}<div class="between"><span>${included?d.min_c+' to '+d.max_c+' °C':'Excluded'}</span><span>${outcome}</span></div><small class="muted">${esc(d.assembly)} · ${esc(d.locator)}</small></div>`;
  };
  const span=r.low_pct==null?'Unquantified':r.low_pct===r.high_pct?pct(r.low_pct)+' throughout':pct(r.low_pct)+' – '+pct(r.high_pct);
  const cross=p['crosses_'+$('radius').value];
  const other=view.scores.find(x=>x.planet===r.planet&&x.group===r.group&&x.scenario!==r.scenario);
  $('detail').innerHTML=`<div class="kicker">CELL DETAILS</div>
    <div class="between"><h2>${esc(p.planet)}</h2><span class="tag">${esc(r.status)}</span></div>
    <div class="group">${r.group} · ${label(r.scenario)}</div>
    <div class="score"><div class="between"><b>${pct(r.sample_overlap_pct)}</b><span>${r.matches} of ${r.pairs} inside</span></div>
    <div class="note">${r.reason||r.eligible+' eligible of '+r.reviewed+' reviewed · '+r.species+' species'}</div></div>
    ${other?'<p class="note">'+label(other.scenario)+' gives '+pct(other.sample_overlap_pct)+' with '+other.eligible+' eligible.</p>':''}
    <dl>${pair('Catalog estimate',fmt(p.equilibrium_k)+' K')}${pair('Assumed shift',fmt(r.offset_k)+' K')}
    ${pair('Test temperature',temp(r.temperature_c))}${pair('Outside range',pct(r.temperature_outside_pct))}
    ${pair('Error span overlap',span)}</dl>
    <h3>Strain evidence</h3>${records.filter(d=>d.decision==='include').map(strain).join('')}
    ${records.filter(d=>d.decision!=='include').map(strain).join('')}
    <details><summary>Planet and uncertainty</summary><dl>
    ${pair('Temperature',link(p.temperature_url,p.temperature_source))}
    ${pair('Errors (K)',fmt(p.err_minus_k)+' / '+fmt(p.err_plus_k))}
    ${pair('Radius (Earth)',link(p.radius_url,p.radius_earth))}
    ${pair('Crosses cutoff',cross==null?'Unknown':cross?'Yes':'No')}
    ${pair('Spectral type',esc(p.spectral_type))}${pair('Stellar K',fmt(p.stellar_k))}
    ${pair('Gravity (m/s²)',fmt(p.gravity_m_s2))}${pair('Flux (Earth)',fmt(p.insolation_earth))}
    </dl><p class="note">Error span uses both reported limits and all values between them. No probability is assigned. ${p.reference_system?'Ducrot et al. assumed zero Bond albedo.':'Catalog assumptions may vary by source.'}</p></details>`;
}
function render() {
  page=view.page;
  const compare=$('compare').value&&$('compare').value!==$('case').value;
  $('workspace').classList.toggle('double',!!compare||!view.total);
  $('count').textContent=fmt(view.total)+' planets · '+fmt(view.rows)+' comparisons'+(compare?' · Orange marks a change':'');
  $('page').textContent=view.total?`${page*view.size+1}–${Math.min((page+1)*view.size,view.total)} of ${fmt(view.total)}`:'No results';
  $('prev').disabled=page===0;
  $('next').disabled=(page+1)*view.size>=view.total;
  $('detail').hidden=!view.total;
  if (!view.total) {
    $('maps').innerHTML='<p>No planets match these filters. All current groups have fewer than ten eligible strains. Try Reset.</p>';
    return;
  }
  const same=view.scores.filter(r=>r.planet===selected.planet&&r.group===selected.group);
  selected=same.find(r=>r.scenario===selected.scenario)||same.find(r=>r.scenario===$('case').value)||view.scores.find(r=>r.planet===view.planets[0].planet&&r.scenario===$('case').value);
  $('maps').innerHTML=matrix($('case').value,compare)+(compare?matrix($('compare').value,true):'');
  detail();
}
async function get(url) {
  const r=await fetch(url);
  if (!r.ok) throw Error(r.status);
  return r.json();
}
async function refresh(reset=true) {
  const id=++ticket;
  if(reset) page=0;
  if($('case').value===$('compare').value) $('compare').value='';
  const q=new URLSearchParams(fieldIds.map(k=>[k,$(k).value]));
  if ($('hits').checked) q.set('hits','1');
  q.set('page',page);
  try {
    const result=await get('/view?'+q);
    if(id!==ticket) return;
    view=result;
    $('error').textContent='';
    render();
    for (const ext of ['csv','parquet']) $(ext).href='/scores.'+ext+'?'+q;
  } catch(e) { $('error').textContent='Cannot load the selection. Check that the local mapper is running. '+e.message; }
}
function evidence() {
  let html='<h2>Evidence by stressor</h2><p>Counts refer to reviewed strains with paired bounds. Only temperature has a defined planetary comparison. A missing measurement leaves a gap in the evidence.</p>';
  html+='<table><tr><th>Stressor</th>'+info.groups.map(g=>'<th>'+g+'</th>').join('')+'</tr>';
  const axes=[...new Set(info.coverage.map(r=>r.axis))];
  for(const axis of axes) {
    html+='<tr><td>'+axis+'</td>'+info.coverage.filter(r=>r.axis===axis).map(r=>'<td>'+r.paired+' / '+r.reviewed+'</td>').join('')+'</tr>';
  }
  html+='</table>';
  for(const axis of axes.slice(1)) {
    html+='<h3>'+axis+'</h3><p>'+esc(info.coverage.find(r=>r.axis===axis).reason)+'</p>';
    for (const o of info.observations.filter(r=>r.axis===axis)) {
      html+=`<p>${link(o.source,o.strain_id)} · ${esc(o.point||o.low+'–'+o.high)} ${esc(o.unit)} · ${esc(o.endpoint)}. ${esc(o.context)}</p>`;
    }
  }
  $('evidence').innerHTML=html;
}
async function init() {
  info=await get('/info');
  $('run').textContent=info.run_id+(info.scope==='reference'?' · Offline reference only':' · NASA PSCompPars');
  for (const star of info.stars) $('star').add(new Option(star,star));
  for (const s of Object.keys(info.scenarios)) {
    for(const k of ['case','compare']) $(k).add(new Option(label(s),s));
  }
  for(const opt of $('radius').options) {opt.value=opt.textContent; opt.textContent=opt.value+' R⊕'};
  for(const el of document.querySelectorAll('nav button')) el.onclick=()=>showTab(el.dataset.tab);
  for(const id of [...fieldIds,'hits']) $(id).oninput=()=>refresh();
  $('more').onclick=()=>{
    $('advanced').hidden=!$('advanced').hidden;
    $('more').setAttribute('aria-expanded',!$('advanced').hidden);
    $('more').textContent=$('advanced').hidden?'Filters +':'Filters −';
  };
  $('reset').onclick=()=>{
    for (const id of fieldIds) $(id).value=({case:'A',radius:'1.6',cohort:'candidate'})[id]||'';
    $('hits').checked=false;
    selected={planet:'TRAPPIST-1 c',group:'Hyperthermophiles',scenario:'A'};
    refresh();
  };
  $('maps').onclick=e=>{
    const button=e.target.closest('[data-cell]');
    if(!button) return;
    selected=view.scores[+button.dataset.cell];
    $('maps').querySelector('[aria-pressed=true]')?.setAttribute('aria-pressed',false);
    button.setAttribute('aria-pressed',true);
    detail();
    if (innerWidth<1021 || $('workspace').classList.contains('double')) $('detail').scrollIntoView({block:'nearest'});
  };
  for(const [id,step] of [['prev',-1],['next',1]]) $(id).onclick=()=>{page+=step;refresh(false)};
  evidence();
  await refresh();
}
init().catch(e=>{$('error').textContent='Could not open the map. '+e.message});

// Deterministic rocky globe. A decorative illustration, independent of the data.
function sky() {
  const canvas=$('space'), ctx=canvas.getContext('2d');
  const w=canvas.width=1520,h=canvas.height=430;
  let seed=27443;
  const random=()=>((seed=seed*16807%2147483647)/2147483647);
  const glow=ctx.createRadialGradient(970,220,10,970,220,570);
  glow.addColorStop(0,'#264966');glow.addColorStop(1,'#0b182e');
  ctx.fillStyle=glow;ctx.fillRect(0,0,w,h);
  for(let i=0;i<580;i++){
    ctx.globalAlpha=random()*.8+.15;
    ctx.fillStyle='white';
    const size=random()**5*3+.8;
    ctx.fillRect(random()*w,random()*h,size,size);
  }
  ctx.globalAlpha=1;
  const orbit=(a,start,end)=>{
    ctx.beginPath();ctx.ellipse(1010,290,a,a*.21,-.36,start,end);
    ctx.strokeStyle='rgba(158,220,237,.42)';ctx.lineWidth=1.6;ctx.stroke();
  };
  orbit(690,0,7);orbit(540,0,7);
  const grid=Float32Array.from({length:65536},random);
  function noise(x,y) {
    let i=Math.floor(x),j=Math.floor(y);
    const sample=(a,b)=>grid[(a&255)+256*(b&255)];
    const smooth=t=>t*t*(3-2*t);
    let u=smooth(x-i),v=smooth(y-j);
    return ((1-u)*sample(i,j)+u*sample(i+1,j))*(1-v)+((1-u)*sample(i,j+1)+u*sample(i+1,j+1))*v;
  }
  const img=ctx.getImageData(0,0,w,h),buf=img.data;
  for(let j=0;j<h;j++) for(let i=675;i<1350;i++){
    const x=(i-1010)/310,y=(j-354)/310,d=x*x+y*y;
    if(d>1) continue;
    const z=Math.sqrt(1-d);
    const light=Math.max(0,-.72*x-.63*y+.25*z);
    const edge=Math.pow(1-z,4);
    const u=Math.atan2(x,z)+4,v=Math.asin(y)+4;
    let f=0;
    for(let a=3;a<800;a*=2) f+=(noise(u*a,v*a)-.5)/Math.pow(a,.57);
    const ridge=noise(u*95+f*11,v*110+f*12);
    const rock=(.48+f+.2*ridge+random()*.09)*light;
    const c=[14+rock*182+edge*145*light,24+rock*161+edge*198*light,46+rock*143+edge*218*light];
    for(let k=0;k<3;k++) buf[(j*w+i)*4+k]=c[k];
  }
  ctx.putImageData(img,0,0);
  orbit(540,0,Math.PI);
  ctx.fillStyle='#a2f6ea';ctx.beginPath();ctx.arc(505,480,8,0,7);ctx.fill();
}
sky();
