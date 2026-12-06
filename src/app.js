'use strict';
const $=s=>document.querySelector(s);
const d=JSON.parse($('#demo-data').textContent);
const key='billionideas:v1:'+d.slug;
const fmt=new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0});
const done=/^(done|closed|cleared|returned|verified|complete|completed|approved|resolved|settled|paid|reconciled|released|accepted|archived|refunded|recovered|shipped)$/i;
function newId(){return globalThis.crypto?.randomUUID?.()??String(Date.now())+Math.random().toString(16).slice(2)}
const defaults=()=>d.samples.map((row,i)=>derive({...row,_id:'sample-'+i}));
const w=d.workflow;
let rows,editing=null,persist=true;
try{let x=JSON.parse(localStorage.getItem(key));rows=Array.isArray(x)?x:defaults()}catch{rows=defaults();persist=false}
function say(msg){$('#notice').textContent=msg}
function save(){try{localStorage.setItem(key,JSON.stringify(rows));persist=true}catch{persist=false}render()}
const fld=d.fields.find(f=>f[0]===w.key)?.[1]||w.key;
function localDate(){
  const now=new Date(); now.setMinutes(now.getMinutes()-now.getTimezoneOffset());
  return now.toISOString().slice(0,10)
}
function derive(row){
  let config=w.calculate??(w.derive?{field:w.key,kind:'difference',keys:w.derive.subtract}:null);
  if(!config)return row;
  const vals=config.keys.map(k=>String(row[k]??'').trim());
  const nums=vals.map(Number);
  let result='';
  if(vals.every(Boolean)&&nums.every(Number.isFinite)){
    const [a,b,c,e,f,g]=nums;
    if(config.kind==='machining'&&a>0) result=b+c/a+e*f/60+g;
    if(config.kind==='board') result=a*b+c;
    if(config.kind==='difference') result=w.derive.absolute?Math.abs(a-b):Math.max(0,a-b);
  }
  row[config.field]=result===''?'':String(Math.round(result*1e6)/1e6);
  return row;
}
function review(r){
  const v=r[w.key];
  if(v===undefined||v===null||String(v).trim()===''||(!w.includeClosed&&(done.test(r.status)||w.terminal?.includes(r.status)))) return false;
  if(w.type==='due') return String(v).slice(0,10)<=localDate();
  const num=Number(v), cut=Number(w.threshold)||0;
  if(!Number.isFinite(num)) return false;
  return w.type==='capacity'?num<=cut:num>cut;
}
const cut=Number(w.threshold)||0;
const cutoff=w.type==='due'?fld+' is today or earlier':fld+(w.type==='capacity'?' is at or below ':' is above ')+cut;
$('#metric-rule').textContent=(w.summary==='sum'?'Sum of '+fld+' for records where ': '')+cutoff+'.'+(w.includeClosed?'':' Closed records are excluded.');
function visible(){
  const q=$('#search').value.toLowerCase().trim(), f=$('#filter').value, flagged=$('#flag').checked;
  return rows.filter(r=>(!q||d.fields.some(([k])=>String(r[k]??'').toLowerCase().includes(q)))&&(!f||r.status===f)&&(!flagged||review(r)));
}
function render(){
  const filter=visible();
  $('#record-count').textContent=rows.length;
  $('#visible-count').textContent=filter.length;
  const flagged=rows.filter(review);
  $('#metric').textContent=(w.summary==='sum'?flagged.reduce((a,r)=>a+Number(r[w.key]),0):flagged.length).toLocaleString('en-IN');
  $('#empty').hidden=!!filter.length;
  $('#rows').replaceChildren();
  for(const row of filter){
    let tr=document.createElement('tr');
    for(const [col] of d.fields){
      let td=document.createElement('td');
      if(col==='status'){
        let badge=document.createElement('span'); badge.className='badge'; badge.textContent=row[col]||'—'; td.append(badge);
        if(review(row)){let flag=document.createElement('span');flag.className='review';flag.textContent='Review';td.append(flag)}
      }else td.textContent=row[col]??'—';
      tr.append(td);
    }
    const td=document.createElement('td'), btn=document.createElement('button');
    btn.type='button';btn.textContent='Edit';btn.setAttribute('aria-label','Edit '+String(row[d.fields[0][0]]??'record'));btn.onclick=()=>open(row);td.append(btn);tr.append(td);$('#rows').append(tr);
  }
}
function open(row){
  editing=row?._id??null;
  $('#form').reset();
  $('#form-title').textContent=row?'Edit record':'Add record';
  $('#remove').hidden=!row;
  if(row) for(const [k] of d.fields) document.getElementById('field-'+k).value=row[k]??'';
  syncForm();
  $('#form').hidden=false;
  document.getElementById('field-'+d.fields[0][0]).focus();
}
function close(){
  editing=null;$('#form').hidden=true;$('#new').focus();
}
$('#new').onclick=()=>open(null);$('#cancel').onclick=close;
const derivedField=w.calculate?.field??(w.derive?w.key:null);
function syncForm(){
  if(!derivedField)return;
  const field=document.getElementById('field-'+derivedField);
  if(!field)return;
  field.readOnly=true;
  field.value=derive(Object.fromEntries(new FormData($('#form'))))[derivedField];
}
$('#form').addEventListener('input',syncForm);
$('#form').onsubmit=e=>{
  e.preventDefault();
  const row=Object.fromEntries(new FormData(e.currentTarget));
  for(const k in row) row[k]=String(row[k]).trim();
  if(!row[d.fields[0][0]]){say('Enter a value for the first field.');return}
  derive(row);
  row._id=editing||newId();
  if(editing) rows=rows.map(r=>r._id===editing?row:r); else rows.unshift(row);
  close();save();say(persist?'Record saved in this browser.':'Record saved for this session only.');
};
$('#remove').onclick=()=>{
  if(!editing||!confirm('Delete this demo record?'))return;
  rows=rows.filter(r=>r._id!==editing);close();save();say('Record deleted.');
};
$('#reset').onclick=()=>{
  if(!confirm('Replace your demo records with the original samples?'))return;
  rows=defaults();$('#search').value='';$('#filter').value='';$('#flag').checked=false;
  close();save();say('Demo reset to sample records.');
};
for(const id of ['search','filter','flag']) $('#'+id).addEventListener(id==='search'?'input':'change',render);
function csv(v){let s=String(v??''); if(/^[\s]*[=+\-@]|^[\r\n\t]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"'}
$('#export').onclick=()=>{
  const lines=[d.fields.map(f=>f[1]),...visible().map(r=>d.fields.map(([k])=>r[k]))];
  const blob=new Blob(['\uFEFF'+lines.map(row=>row.map(csv).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
  const u=URL.createObjectURL(blob), a=document.createElement('a');a.href=u;a.download=d.slug+'-demo.csv';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);
  say('Export prepared for '+(lines.length-1)+' visible records.');
};
const value=s=>Math.min(1000000,Math.max(0,Math.floor(Number($(s).value)||0)));
function calc(){$('#calc').textContent=fmt.format(value('#price')*value('#accounts'))+'/mo'}
for(const id of ['price','accounts']) $('#'+id).addEventListener('input',calc);
render();calc();
