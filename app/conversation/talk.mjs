import {cue,names} from './phrases.mjs';
import {portrait,hands} from './avatar.mjs';

const $=id=>document.getElementById(id);
const canvas=$('portrait');
let view='character';
let draw=view==='hands'?hands(canvas):portrait(canvas);
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const motion=fetch('/talk/motion.json').then(r=>r.ok?r.json():{}).catch(()=>({}));
const sheet=$('sheet'), log=[];
let question='Do you need help?', cancelVideo, recognition, epoch=0, raf, active=false;
let render=()=>{}, current=[], slow=false, reply='', pauseAt=0, cameraMode='fast';
const status=msg=>{$('status').textContent=msg};
const button=(id,fn)=>$(id).addEventListener('click',fn);
function halt(){cancelAnimationFrame(raf);active=false;}
function playLabel(text){
  $('play').querySelector('span').textContent=text;
  const idle=text==='Play again'?'M3 10a9 9 0 1 1 1 7M3 4v6h6':'M7 4v16l13-8Z';
  $('play').querySelector('path').setAttribute('d',active?'M8 5v14m8-14v14':idle);
}
const seek=$('seek');
let zoom=false,poster=false;
function run(offset=0){
  if(!current.length)return;
  halt();active=true;playLabel('Pause');
  if(poster||offset===current.length)offset=0;
  poster=false;
  const length=slow?3850:2400, start=performance.now()-offset*length;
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
  if(active)run(pauseAt);
  else if(pauseAt===current.length && !reduced.matches)run();
});
function setZoom(value){
  zoom=value;
  $('zoom').setAttribute('aria-pressed',zoom);
  $('zoom').querySelector('span').textContent=zoom?'Full view':'Hands';
  $('zoom').title=zoom?'Show the full guide':'Enlarge hands';
  $('zoom').setAttribute('aria-label',$('zoom').title);
  $('stage').querySelector('.art').classList.toggle('closeup',zoom);
}
button('zoom',()=>{
  setZoom(!zoom);
  if(pauseAt===current.length && !reduced.matches)run();
  else render(pauseAt);
});
function setView(mode){
  view=mode==='hands'?'hands':'character';
  $('characterView').setAttribute('aria-pressed',view==='character');
  $('handsView').setAttribute('aria-pressed',view==='hands');
  draw=view==='hands'?hands(canvas):portrait(canvas);
  if(current.length)render(pauseAt);
}
button('characterView',()=>setView('character'));
button('handsView',()=>setView('hands'));
seek.oninput=()=>{
  halt();poster=false;pauseAt=seek.valueAsNumber/1000;
  render(pauseAt);playLabel(pauseAt===current.length?'Play again':'Resume');
};
async function present(text,answer=false,forced){
  const turn=++epoch;halt();pauseAt=0;status('');speechSynthesisSafe()?.cancel();
  setZoom(false);$('zoom').hidden=$('timeline').hidden=true;
  $('stage').classList.toggle('answered',answer);
  $('role').lastElementChild.textContent=answer?'Student reply':forced?'Word guide':'Front desk';
  $('context').hidden=!answer;$('context').textContent=answer?question:'';
  $('message').textContent=text;$('message').className=text.length>48?'long':text.length>21?'medium':'';
  $('play').hidden=$('slow').hidden=$('caption').hidden=$('word').hidden=true;
  $('speak').hidden=!answer||!speechSynthesisSafe();draw();
  const keys=forced?[forced]:cue(text), data=await motion;
  if(turn!==epoch)return;
  current=keys.filter(k=>k.startsWith('@')||data[k]);
  if(!current.length){
    if(!question && !answer)return;
    $('caption').hidden=false;
    $('caption').textContent=keys.length?'Animation unavailable · Showing the full text.':'Text only · No matching animated word.';
    return;
  }
  $('play').hidden=$('slow').hidden=$('word').hidden=false;
  $('timeline').hidden=false;seek.max=String(current.length*1000);
  $('zoom').hidden=!current.some(key=>data[key]);
  render=at=>{
    const index=Math.min(current.length-1,Math.floor(at));
    const key=current[index],picture=key.startsWith('@'),t=at-index;
    const label=(picture?'Picture':'ISL word')+' · '+names[key];
    if($('word').textContent!==label)$('word').textContent=label;
    const part=current.length>1 ? `${index+1} / ${current.length}` : '';
    if($('part').textContent!==part)$('part').textContent=part;
    seek.valueAsNumber=Math.round(at*1000);
    seek.setAttribute('aria-valuetext',`${names[key]}, ${Math.round(t*100)}%`);
    draw(data[key],t,picture?key:null,t>.845&&t<.89,{
      previous:data[current[index-1]],next:data[current[index+1]],zoom,
    });
  };
  poster=reduced.matches;
  if(poster){pauseAt=.5;render(pauseAt);playLabel('Play')}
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
  cancelVideo?.();cancelVideo=null;
  if(recognition){recognition.onend=recognition.onresult=recognition.onerror=null;recognition.abort();recognition=null}
}
function openPanel(id,title){
  stopMedia();
  for(const s of sheet.querySelectorAll('section'))s.hidden=s.id!==id;
  $('sheetTitle').textContent=title;
  sheet.querySelectorAll('.quote').forEach(p=>p.textContent=question);
  if(!sheet.open)sheet.showModal();
  sheet.scrollTop=0;$('close').focus({preventScroll:true});
}
button('close',()=>sheet.close());sheet.addEventListener('close',stopMedia);
window.addEventListener('pagehide',stopMedia);
document.addEventListener('visibilitychange',()=>{if(document.hidden && (cancelVideo||recognition)){stopMedia();sheet.close()}});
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
button('speak',()=>{
  const synth=speechSynthesisSafe(), voice=synth?.getVoices().find(v=>v.localService&&v.lang.startsWith('en'));
  if(!voice)return status('No local English voice is installed. The reply is shown above.');
  synth.cancel();const utter=new SpeechSynthesisUtterance(reply);utter.voice=voice;
  utter.onerror=()=>status('Could not read this aloud.');synth.speak(utter);
});
const Speech=window.SpeechRecognition||window.webkitSpeechRecognition;
if(!Speech){
  $('mic').disabled=true;
  $('mic').title='Speech recognition is not available in this browser. Please type.';
}
const note=$('voiceNote').textContent;
button('mic',()=>{openPanel('voice','Speak your question');$('voiceNote').textContent=note;$('listen').disabled=false});
button('listen',()=>{
  const done=() => {recognition=null;$('listen').disabled=false};
  const failed=()=>{done();$('voiceNote').textContent='Could not hear a question. Check microphone access, or type instead.'};
  try{
    const asr=recognition=new Speech();asr.lang='en-IN';asr.continuous=false;asr.interimResults=false;
    asr.onresult=e=>{const transcript=e.results[0][0].transcript.slice(0,180);$('question').value=transcript;done();sheet.close();ask(transcript)};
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