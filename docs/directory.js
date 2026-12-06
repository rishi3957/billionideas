'use strict';
const $=s=>document.querySelector(s);
const all=[...document.querySelectorAll('.card')];
function apply(){
  let order=[...all];
  if($('#sort').value==='revenue') order.sort((a,b)=>Number(b.dataset.revenue)-Number(a.dataset.revenue));
  const q=$('#find').value.trim().toLowerCase();
  const cat=$('#category').value;
  let total=0;
  for(const card of order){
    card.hidden=(!card.textContent.toLowerCase().includes(q)||(cat&&card.dataset.category!==cat));
    if(!card.hidden) total++;
    $('#cards').append(card);
  }
  $('#count').textContent=total+' of '+all.length+' demos';
  $('#none').hidden=!!total;
}
for(const id of ['find','category','sort']) $('#'+id).addEventListener(id==='find'?'input':'change',apply);
