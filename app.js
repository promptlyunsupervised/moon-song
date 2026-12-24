if(!window.SONGS||!window.readSong){document.querySelector("#about").textContent="Part of this page did not arrive. Please reload it.";throw new Error("a page file is missing")}
const D=window.SONGS;const $=s=>document.querySelector(s),a=$('#a'),cv=$('#sky'),g=cv.getContext('2d');
const C=['#ffd98a','#8fd6ff','#ffa9b8','#c6f2c4'],still=matchMedia('(prefers-reduced-motion: reduce)').matches;let cur=0,ctx,node;
const stars=[...Array(110)].map((_,i)=>[(i*.61803)%1,(i*.7548+.13)%1*.72,.5+(i*37%10)/10]);
function chip(i){const b=document.createElement('button');b.textContent=D[i].label;b.onclick=()=>pick(i,true);$('#nights').append(b)}
D.forEach((d,i)=>chip(i));
function pick(i,go){cur=i;a.pause();a.src=D[i].audio;a.currentTime=0;[...$('#nights').children].forEach((b,j)=>b.setAttribute('aria-pressed',j==i));$('#about').textContent=D[i].about;$('#midname').textContent=D[i].file?'Your file':'The main program';$('.voices').classList.toggle('alone',D[i].phase==null);if(go)start();draw()}
function start(){if(!ctx){ctx=new(window.AudioContext||webkitAudioContext)();node=ctx.createGain();ctx.createMediaElementSource(a).connect(node).connect(ctx.destination);mix()}ctx.resume();a.play()}
function mix(){if(node){node.channelCountMode='explicit';node.channelCount=$('#mono').checked?1:2}}
$('#mono').onchange=mix;$('#play').onclick=()=>a.paused?start():a.pause();
a.onplay=()=>{$('#play').textContent='Pause';loop()};a.onpause=a.onended=()=>{$('#play').textContent='Play';draw()};
$('#seek').oninput=e=>{a.currentTime=e.target.value/1000*D[cur].secs;draw()};
function loop(){draw();if(!a.paused)requestAnimationFrame(loop)}
function moon(x,y,r,p){g.save();g.beginPath();g.arc(x,y,r,0,7);g.fillStyle='#2c3560';g.fill();
 const k=Math.cos(p*2*Math.PI);g.beginPath();const wax=p<.5;
 g.arc(x,y,r,-Math.PI/2,Math.PI/2,!wax);g.ellipse(x,y,Math.abs(k)*r,r,0,Math.PI/2,-Math.PI/2,wax?k>0:k<0);g.fillStyle='#fff3d1';g.shadowColor='#ffe9b0';g.shadowBlur=r*.7;g.fill();g.restore()}
const FL=3.2,SKY=96;let city={};
function plan(d,w){ // lay the lines out as streets, breaking between functions where possible
 const n=d.lines.length,streets=Math.max(1,Math.ceil(n*9/w)),cw=Math.min(14,w/Math.ceil(n/streets+7)),per=Math.floor(w/cw),rows=[[]];
 let block=[];const put=()=>{let r=rows[rows.length-1];if(r.length&&r.length+block.length>per){r=[];rows.push(r)}for(const k of block){if(r.length>=per){r=[];rows.push(r)}r.push(k)}block=[]};
 d.lines.forEach((l,k)=>{block.push(k);if(!l.trim())put()});put();
 const at=[];let y=SKY;for(const r of rows){const tall=Math.max(...r.map(k=>Math.ceil(d.lines[k].length/2)));y+=tall*FL+16;const x0=(w-r.length*cw)/2;r.forEach((k,m)=>at[k]=[x0+m*cw,y])}
 return{d,w,cw,at,h:Math.ceil(y+4)}}
function windows(c,k){const[x,y]=city.at[k],l=city.d.lines[k],ww=(city.cw-3)/2;
 for(let m=0;m<l.length;m++)if(l[m]!=' ')c.fillRect(x+1+(m%2)*(ww+.7),y-(Math.floor(m/2)+1)*FL+.4,ww,FL-1.1)}
function draw(){const d=D[cur],t=a.currentTime,w=cv.clientWidth,q=devicePixelRatio||1;
 if(city.d!=d||city.w!=w||city.q!=q){city=plan(d,w);city.q=q;cv.style.height=city.h+'px';cv.width=Math.round(w*q);cv.height=Math.round(city.h*q);
  const b=city.base=document.createElement('canvas');b.width=cv.width;b.height=cv.height;const c=b.getContext('2d');c.setTransform(q,0,0,q,0,0);
  for(const[x,y,s]of stars){c.fillStyle=`rgba(236,234,244,${.25+s*.25})`;c.fillRect(x*w,y*city.h,s*1.6,s*1.6)}
  d.lines.forEach((l,k)=>{if(!l.length)return;const[x,y]=city.at[k],H=Math.ceil(l.length/2)*FL+2;c.fillStyle='#070a18';c.fillRect(x,y-H,city.cw-.9,H);c.fillStyle='#232b50';windows(c,k)})}
 const h=city.h;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);g.drawImage(city.base,0,0);g.setTransform(q,0,0,q,0,0);
 if(d.phase!=null)moon(w*(.1+.8*t/d.secs),58-Math.sin(Math.PI*t/d.secs)*14,27,d.phase);
 const glow=new Map(),say=[null,null,null,null];
 for(const[s,e,l,seat,held]of d.notes){if(s>t)break;const v=t<e?1:Math.max(0,1-(t-e)/.9);if(v>0&&(!glow.has(l)||glow.get(l)[0]<v))glow.set(l,[v,seat]);if(!held&&t<e+.05)say[seat]=l}
 for(const[l,[v,seat]]of glow){const k=l-1,[x,y]=city.at[k],H=Math.ceil(d.lines[k].length/2)*FL+2;g.save();g.globalAlpha=v*.22;g.fillStyle=C[seat];g.shadowColor=C[seat];g.shadowBlur=22*q;g.fillRect(x-1,y-H-1,city.cw+1,H+1);g.restore();
  g.globalAlpha=v;g.fillStyle=C[seat];windows(g,k);g.globalAlpha=1}
 document.querySelectorAll('.v').forEach((el,i)=>{const seat=[1,0,2,3][i],l=say[seat],txt=l?d.lines[l-1].trim():'';const c=d.file?-1:txt.indexOf('  # ');
  const S=el.querySelector('.say'),K=el.querySelector('code');const s1=d.file?txt:c>=0?txt.slice(c+4):'',s2=d.file?'':c>=0?txt.slice(0,c):txt;if(S.textContent!=s1)S.textContent=s1;if(K.textContent!=s2)K.textContent=s2});
 const m=Math.floor(t);$('#time').textContent=`${m/60|0}:${String(m%60).padStart(2,'0')}`;if(document.activeElement!=$('#seek')||!a.paused)$('#seek').value=t/d.secs*1000}
addEventListener('resize',draw);pick(0,false);
// ---- listening to a visitor's own file: see reader.js. Text only ever reaches the page through textContent.
const status=m=>{$('#status').textContent=m};let mine=-1,busy=false;
$('#choose').onclick=()=>$('#file').click();
$('#file').onchange=async e=>{const f=e.target.files[0];if(!f||busy)return;busy=true;$('#choose').disabled=true;status('Reading and composing\u2026');
 try{const song=await window.readSong(f);if(mine<0){mine=D.length;D.push(song);chip(mine)}else{URL.revokeObjectURL(D[mine].audio);D[mine]=song;$('#nights').children[mine].textContent=song.label}
  city={};pick(mine,false);status('Ready. Press Play.');$('#nights').scrollIntoView({behavior:still?'auto':'smooth'});$('#play').focus({preventScroll:true})}
 catch(err){status(err&&err.friendly?err.message:'Sorry, that file could not be turned into sound.')}
 busy=false;$('#choose').disabled=false;e.target.value=''};
