'use strict';
const q = document.querySelector('#query'), cat = document.querySelector('#category'),
      status = document.querySelector('#status'), results = document.querySelector('#results'),
      title = document.querySelector('#results-title'), reset = document.querySelector('#reset'),
      submit = document.querySelector('#submit'), form = document.querySelector('#search-form');
let tools = [], requestId = 0;
function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function render(items, matching) {
  results.replaceChildren();
  if (!items.length) {
    results.append(el('div','No strong matches in this catalog. Try describing a more specific task or selecting all categories.','empty'));
    return;
  }
  for (const tool of items) {
    const card = el('article',undefined,'tool'), top = el('div',undefined,'tool-top');
    const icon = el('div',tool.name.split(' ').slice(0,2).map(s=>s[0]).join(''),'tool-icon');
    icon.setAttribute('aria-hidden','true');
    const labels = el('div');
    labels.append(el('h3',tool.name),el('small',tool.category)); top.append(icon,labels);
    card.append(top,el('p',tool.description));
    if (matching) card.append(el('div','Related use case: '+tool.matched_task,'match'));
    const link = el('a','Explore official website ↗');
    link.href = tool.url; link.target='_blank'; link.rel='noopener noreferrer'; card.append(link);
    results.append(card);
  }
}
function showCatalog() {
  requestId++;
  submit.disabled=false; title.textContent='Explore the catalog';
  const filtered = tools.filter(t=>!cat.value || t.category===cat.value);
  status.textContent=filtered.length+' curated tools'; reset.hidden=true; render(filtered,false);
}
async function search() {
  if(q.value.trim().length<2){showCatalog();return;}
  const id=++requestId; submit.disabled=true; reset.hidden=false;
  title.textContent='Your recommendations'; status.textContent='Matching your task…';
  try {
    const params=new URLSearchParams({q:q.value.trim(),category:cat.value});
    const res=await fetch('/api/recommend?'+params);
    if(!res.ok) throw Error('Search failed');
    const data=await res.json(); if(id!==requestId)return;
    status.textContent=data.results.length ? data.results.length+' relevant tools, ranked by text similarity' : 'No strong matches';
    render(data.results,true);
  } catch(e) {
    if(id!==requestId)return;
    status.textContent='Search is unavailable. Please try again.';
  } finally {if(id===requestId)submit.disabled=false;}
}
form.addEventListener('submit',event=>{event.preventDefault();search();});
cat.addEventListener('change',()=>q.value.trim()?search():showCatalog());
reset.addEventListener('click',()=>{q.value='';cat.value='';showCatalog();});
document.querySelectorAll('[data-query]').forEach(b=>b.addEventListener('click',()=>{q.value=b.dataset.query;search();}));
(async()=>{
  try {
    const res=await fetch('/api/tools'); if(!res.ok)throw Error();
    const data=await res.json();tools=data.tools;
    for(const c of data.categories){const option=el('option',c);option.value=c;cat.append(option);}
    showCatalog();
  }catch(e){status.textContent='Could not load the catalog. Refresh to try again.';}
})();
