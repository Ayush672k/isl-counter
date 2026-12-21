import {cue,names} from './phrases.mjs';
import {stage,clips} from './stage.mjs';

const $=id=>document.getElementById(id);
const canvas=$('portrait');
let view='character';
const draw=stage(canvas);
const reduced=matchMedia('(prefers-reduced-motion: reduce)');

const sheet=$('sheet'), log=[];
let question='Can you come back tomorrow?', cancelVideo, recognition, epoch=0, raf, active=false;
let render=()=>{}, current=[], slow=false, reply='', pauseAt=0, cameraMode='fast';
const status=msg=>{$('status').textContent=msg};
const button=(id,fn)=>$(id).addEventListener('click',fn);
function halt(){cancelAnimationFrame(raf);active=false;}
function playLabel(text){
  const label=text==='Play again'?'Sign again':text==='Play'?'Sign now':text;
  $('play').title=label;$('play').querySelector('span').textContent=label;
  $('play').querySelector('path').setAttribute('d',active?'M8 5v14m8-14v14':'M3 10a9 9 0 1 1 1 7M3 4v6h6');
}
let zoom=false,poster=false;
function run(offset=0){
  if(!current.length)return;
  halt();active=true;playLabel('Pause');
  if(poster||offset===current.length)offset=0;
  poster=false;
  const length=slow?2667:1600, start=performance.now()-offset*length;
  function tick(now){
    pauseAt=Math.min(current.length,Math.max(0,(now-start)/length));
    render(pauseAt);
    if(pauseAt>=current.length){halt();playLabel('Play again');return}
    raf=requestAnimationFrame(tick);
  }
  raf=requestAnimationFrame(tick);
}
button('play',()=>{if(active){halt();playLabel('Resume')}else run(pauseAt)});
button('slow',()=>{
  slow=!slow;$('slow').setAttribute('aria-pressed',slow);
  $('slow').title=slow?'Return to normal speed':'Slower playback';
  if(active)run(pauseAt);
  else if(pauseAt===current.length && !reduced.matches)run();
});
function setZoom(value){
  zoom=value;
  $('zoom').setAttribute('aria-pressed',zoom);
  $('zoom').title=zoom?'Exit expanded view':'Expand guide';
  $('zoom').setAttribute('aria-label',$('zoom').title);
  document.body.classList.toggle('focus',zoom);
  $('zoom').querySelector('path').setAttribute('d',zoom?'M4 10h6V4m4 0v6h6m0 4h-6v6m-4 0v-6H4':'M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6');
  document.querySelector('header').inert=$('stage').querySelector('.desk').inert=zoom;
}
button('zoom',()=>{setZoom(!zoom);if(pauseAt===current.length&&!reduced.matches)run()});
window.addEventListener('keydown',e=>{if(e.key==='Escape'&&zoom)setZoom(false)});
function setView(mode,reset=false){
  view=mode==='hands'?'hands':'character';
  $('handsView').querySelector('span').textContent=view==='character'?'Hands':'Full view';
  $('handsView').setAttribute('aria-pressed',view==='hands');
  if(current.length && !reset){
    if(pauseAt===current.length&&!reduced.matches)run();else render(pauseAt);
  }
}
button('handsView',()=>setView(view==='character'?'hands':'character'));
canvas.addEventListener('signaction',()=>{if(current.length)$('play').click()});
canvas.addEventListener('keydown',e=>{
  if(!current.length)return;
  if(['Enter',' '].includes(e.key)){e.preventDefault();$('play').click();return}
  if(!['ArrowRight','ArrowLeft'].includes(e.key))return;
  e.preventDefault();halt();poster=false;
  pauseAt=Math.max(0,Math.min(current.length,pauseAt+(e.key==='ArrowRight'?1:-1)/48));
  render(pauseAt);playLabel(pauseAt===current.length?'Play again':'Resume');
});
async function present(text,answer=false,forced){
  const turn=++epoch;stopVoice();halt();pauseAt=0;status('');speechSynthesisSafe()?.cancel();
  setZoom(false);setView('character',true);$('zoom').hidden=$('signActions').hidden=true;
  $('stage').classList.toggle('answered',answer);
  $('role').lastElementChild.textContent=answer?'Student reply':forced?'Word guide':'Front desk';
  $('context').hidden=!answer;$('context').textContent=answer?question:'';
  $('message').textContent=text;$('message').className=text.length>48?'long':text.length>21?'medium':'';
  $('play').hidden=$('slow').hidden=$('caption').hidden=$('word').hidden=true;
  $('speak').hidden=!answer;if(turn===1||(!forced&&!cue(text).length))draw();
  $('player').classList.add('still');
  current=[];$('word').textContent='';
  const keys=forced?[forced]:cue(text);
  if(!answer&&!question&&!forced)return;
  if(keys.some(k=>!k.startsWith('@')))status('Preparing the guide…');
  const parts=await Promise.all(keys.map(clips));
  if(turn!==epoch)return;
  status(canvas.dataset.engine==='illustration'?'Illustrated guide · Enable WebGL 2 for the 3D view.':'');const files=new Map(keys.map((k,i)=>[k,parts[i]]));
  current=keys.filter(k=>k.startsWith('@')||files.get(k));
  if(!current.length){
    $('caption').hidden=false;
    draw();$('caption').textContent=keys.length?'Animation unavailable. The full text is shown.':'Text only · No matching sign in this guide.';
    return;
  }
  if(current.length<keys.length)status('Some signs are unavailable. The full text is shown.');
  $('play').hidden=$('slow').hidden=$('word').hidden=$('signActions').hidden=$('zoom').hidden=false;
  $('player').classList.remove('still');
  let last=-1;
  render=at=>{
    const index=Math.min(current.length-1,Math.floor(at)),key=current[index],t=at-index;
    if(last!==index){
      last=index;
      $('word').textContent=(key.startsWith('@')?'Picture':'ISL word')+' · '+names[key];
      canvas.setAttribute('aria-label',(key.startsWith('@')?'Picture of ':'Signing guide: ')+names[key]);
    }
    draw(key,files.get(key),t,view==='hands');
  };
  poster=reduced.matches||turn===1;
  if(poster){pauseAt=.46;render(pauseAt);playLabel('Play')}
  else {render(0);run()}
}
function remember(who,text){
  log.push({who,text});$('count').hidden=false;$('count').textContent=log.length;
}
function ask(text){
  if(!text.trim())return;
  question=text.trim();reply='';remember('Front desk',question);$('question').value='';
  present(question);window.scrollTo(0,0);
}
$('form').onsubmit=e=>{e.preventDefault();ask($('question').value)};
$('presets').onclick=e=>{const b=e.target.closest('button');if(b)ask(b.dataset.text)};
function stopMedia(){
  stopVoice();speechSynthesisSafe()?.cancel();
  cancelVideo?.();cancelVideo=null;
  if(recognition){recognition.onend=recognition.onresult=recognition.onerror=null;recognition.abort();recognition=null}
}
function openPanel(id,title){
  if(active){halt();playLabel('Resume')}
  stopMedia();
  for(const s of sheet.querySelectorAll('section'))s.hidden=s.id!==id;
  $('sheetTitle').textContent=title;
  sheet.querySelectorAll('.quote').forEach(p=>p.textContent=question);
  if(!sheet.open)sheet.showModal();
  sheet.scrollTop=0;$('close').focus({preventScroll:true});
}
button('close',()=>sheet.close());sheet.addEventListener('close',stopMedia);
window.addEventListener('pagehide',stopMedia);
document.addEventListener('visibilitychange',()=>{if(document.hidden && (cancelVideo||recognition||sounding)){stopMedia();sheet.close()}});
button('how',()=>openPanel('info','How Ishara works'));
button('new',()=>openPanel('fresh','New conversation?'));
button('clear',()=>{
  log.length=0;$('entries').replaceChildren();$('count').hidden=true;reply='';question='';
  $('question').value=$('replyText').value='';sheet.close();present('What would you like to ask?');
  $('question').focus();
});
button('history',()=>{
  $('entries').replaceChildren();
  for(const {who,text} of log){
    const item=document.createElement('li'),label=document.createElement('b');
    if(who==='Student')item.className='student';label.textContent=who;item.append(label,text);$('entries').append(item);
  }
  if(!log.length)$('entries').textContent='Your next exchange will appear here.';
  openPanel('log','Conversation');sheet.scrollTop=sheet.scrollHeight;
});
button('vocab',()=>openPanel('guide','Word guide'));
for(const [key,label] of Object.entries(names)){
  if(key.startsWith('@'))continue;
  const b=document.createElement('button');b.textContent=label;
  b.onclick=()=>{sheet.close();present(label,false,key);window.scrollTo(0,0)};$('words').append(b);
}
function review(suggestion=''){
  openPanel('reply',suggestion?'Is this right?':'Type a reply');
  $('review').textContent=suggestion?'Camera suggestion · edit if needed':'Your reply';
  $('replyText').value=suggestion;$('retry').hidden=!suggestion;$('answers').hidden=!!suggestion;
  if(!suggestion)$('replyText').focus();
}
button('type',()=>review());button('fallback',()=>review());
$('answers').onclick=e=>{if(e.target.matches('button'))$('replyText').value=e.target.textContent};
$('replyForm').onsubmit=e=>{
  e.preventDefault();const text=$('replyText').value.trim();if(!text)return;
  if(!log.length && question)remember('Front desk',question);
  reply=text;remember('Student',reply);sheet.close();present(reply,true);window.scrollTo(0,0);
};
function speechSynthesisSafe(){try{return window.speechSynthesis}catch{return null}}
// One static packet for all six short replies. Never send the text to a speech API.
const replies=fetch('/talk/replies.pcm').then(r=>r.arrayBuffer()).then(raw=>{
  const clips=new Map(),d=new DataView(raw);let p=0;
  for(const name of ['yes','no','wait','where','thank you','i have a question']){
    const size=d.getUint32(p,true);p+=4;
    clips.set(name,URL.createObjectURL(new Blob([raw.slice(p,p+size)],{type:'audio/wav'})));p+=size;
  }
  return clips;
}).catch(()=>new Map());
let sounding,voiceRun=0;
function stopVoice(){
  voiceRun++;if(sounding)sounding.pause();sounding=null;
  $('speak').removeAttribute('aria-busy');
}
button('speak',async()=>{
  stopVoice();status('');const run=voiceRun;
  const key=reply.toLowerCase().replace(/[.!?]+$/,'').trim();
  const link=(await replies).get(key);if(run!==voiceRun)return;
  if(link){
    const item=sounding=new Audio(link);$('speak').setAttribute('aria-busy','true');
    item.onended=()=>{if(sounding===item)stopVoice()};
    try{await item.play();return}catch{if(run!==voiceRun)return;stopVoice()}
  }
  const synth=speechSynthesisSafe(), voice=synth?.getVoices().find(v=>v.localService&&v.lang.startsWith('en'));
  if(!voice)return status('No local English voice is installed. The reply is shown above.');
  synth.cancel();const utter=new SpeechSynthesisUtterance(reply);utter.voice=voice;
  utter.onerror=()=>status('Could not read this aloud.');synth.speak(utter);
});
const Speech=window.SpeechRecognition||window.webkitSpeechRecognition;
if(!Speech){
  $('listen').disabled=true;
  $('mic').title='Speech recognition is not available in this browser. Please type.';
}
const note=$('voiceNote').textContent;
button('mic',()=>{openPanel('voice','Speak your question');$('voiceNote').textContent=Speech?note:'Dictation needs a browser with speech recognition. You can type your question instead.';$('listen').disabled=!Speech});
button('listen',()=>{
  const done=() => {recognition=null;$('listen').disabled=false};
  const failed=()=>{done();$('voiceNote').textContent='Could not hear a question. Check microphone access, or type instead.'};
  try{
    const asr=recognition=new Speech();asr.lang='en-IN';asr.continuous=false;asr.interimResults=false;
    asr.onresult=e=>{const transcript=e.results[0][0].transcript.slice(0,180);$('question').value=transcript;done();sheet.close();$('question').focus()};
    asr.onerror=failed;asr.onend=()=>{if(recognition===asr)failed()};
    $('voiceNote').textContent='Listening…';$('listen').disabled=true;asr.start();
  }catch{failed()}
});
async function camera(){
  openPanel('capture','Reply with camera');
  const token={};cancelVideo=()=>{token.closed=true};
  try{
    const {setup}=await import('./camera.mjs');
    if(token.closed||!sheet.open)return;
    cancelVideo=setup($,cameraMode,(text,mode)=>{cameraMode=mode;review(text)});
  }catch{sheet.close();status('Camera tools are unavailable. Please type a reply.')}
}
button('camera',camera);button('retry',camera);
present(question);
