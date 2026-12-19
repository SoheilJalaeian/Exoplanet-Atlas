// Isolated DOM test of the local front end against a running mapper server.
const {JSDOM} = require('jsdom');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const url = process.argv[2] || 'http://127.0.0.1:8765/';
const dom = new JSDOM(fs.readFileSync('app/index.html','utf8'),{url,runScripts:'outside-only'});
const w = dom.window;
const get = id => w.document.getElementById(id);
const all = selector => [...w.document.querySelectorAll(selector)];
w.fetch = path => fetch(new URL(path,url));
w.HTMLElement.prototype.scrollIntoView = () => {};
// Art is decorative. Exercise the drawing loop without a GPU.
get('space').getContext=()=>({
  createRadialGradient:()=>({addColorStop(){}}),fillRect(){},stroke(){},beginPath(){},ellipse(){},
  getImageData:(x,y,width,height)=>({data:new Uint8ClampedArray(width*height*4)}),
  putImageData(){},fill(){},arc(){}
});
async function until(predicate) {
  for(let i=0;i<120;i++){
    assert.equal(get('error').textContent,'');
    if(predicate()) return;
    await new Promise(resolve=>setTimeout(resolve,25));
  }
  throw Error(get('count').textContent+' / '+get('maps').textContent);
}
async function change(id,value) {
  get(id).value=value;
  await get(id).oninput();
  assert.equal(get('error').textContent,'');
}
async function test(){
  w.eval(fs.readFileSync('app/atlas.js','utf8'));
  await until(()=>all('.cell').length>0);
  assert.match(get('detail').textContent,/66.67%/);
  assert.match(get('detail').textContent,/KOD1/);
  assert.equal(get('radius').value,'1.6');
  await change('search','TRAPPIST-1 d');
  assert.equal(all('.cell').length,4);
  await change('compare','B_plus20');
  assert.equal(all('.cell').length,8);
  assert.equal(all('.changed').length,4);
  all('.cell')[5].click();
  assert.match(get('detail').textContent,/3 of 3 inside/);
  assert.match(get('detail').textContent,/33.05 °C/);
  const csv=await (await fetch(get('csv').href)).text();
  assert.equal(csv.trim().split('\n').length,9);
  get('more').click();
  assert.equal(get('advanced').hidden,false);
  await change('quality','supported');
  assert.equal(all('.cell').length,0);
  get('reset').click();
  await until(()=>all('.cell').length>=28);
  all('nav button')[1].click();
  assert.match(get('evidence').textContent,/Gamma exposure/);
  assert.equal(get('map').hidden,true);
  console.log('Map, filters, comparison, details, exports and evidence passed.');
  w.close();
}
test().catch(e=>{console.error(e);process.exitCode=1});
