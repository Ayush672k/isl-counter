import {names,quick} from './phrases.mjs';
import {guess} from './words.mjs';

// Do not lock on a single frame, a stale image or a low-confidence gesture.
export function hold(){
  let last=null, start=0, seen=0, previous=0;
  return (label,now)=>{
    if(!label || label!==last || now-previous>420){last=label;start=now;seen=0}
    previous=now;seen++;
    return label && seen>=5 && now-start>=800?label:null;
  };
}
let loading;
function detector(){
  loading??=import('./vision_bundle.mjs').then(async ({GestureRecognizer,FilesetResolver})=>{
    const files=await FilesetResolver.forVisionTasks('/talk');
    return GestureRecognizer.createFromOptions(files,{
      baseOptions:{modelAssetPath:'/talk/gesture_recognizer.task',delegate:'CPU'},
      runningMode:'VIDEO',numHands:2,minHandDetectionConfidence:.55,
      minHandPresenceConfidence:.55,minTrackingConfidence:.55,
    });
  }).catch(e=>{loading=null;throw e});
  return loading;
}
const available=Object.entries(names).filter(([k])=>!k.startsWith('@')).map(([,v])=>v).join(' · ');
export function setup($,mode,done){
  const video=$('video'), start=$('start'), timer=$('timer'), hint=$('hint');
  const text=t=>{if(hint.textContent!==t)hint.textContent=t};
  let stream, ticket=0, raf, idle, frames=[], read, lastFrame, lastVideo, captureAt, model, task;
  const title=t=>{start.querySelector('span').textContent=t};
  const shut=()=>{
    ticket++;clearTimeout(idle);cancelAnimationFrame(raf);
    stream?.getTracks().forEach(t=>t.stop());stream=null;video.srcObject=null;
    $('feed').classList.remove('active');timer.hidden=true;frames=[];captureAt=0;
    start.disabled=false;start.hidden=false;title('Turn on camera');
  };
  const reset=t=>{shut();text(t);title('Try again')};
  function choose(m){
    shut();mode=m;
    for(const key of ['fast','sign'])$(key).setAttribute('aria-pressed',key===mode);
    $('gestures').hidden=m!=='fast';$('signHelp').hidden=m!=='sign';
    $('wordList').textContent=available;
    text(m==='fast'?'Hold one gesture for a second. These shortcuts aren’t ISL.':'Word suggestions can be wrong. Check before sending.');
  }
  const suggest=label=>{shut();done(label,mode)};
  function result(r,now){
    if(mode==='fast'){
      const g=r.gestures.length===1?r.gestures[0][0]:null;
      const label=quick(g?.categoryName,g?.score);
      const held=read(label,now);
      text(label?`Hold still… ${label}`:r.landmarks.length>1?'Show just one hand.':r.landmarks.length?'Try facing your hand toward the camera.':'Show one of the gestures below.');
      if(held)suggest(held);
      return;
    }
    if(!captureAt)return;
    const elapsed=now-captureAt;
    if(elapsed<0){timer.textContent='Get ready…';return}
    timer.textContent='Sign now · '+Math.max(1,Math.ceil((2300-elapsed)/1000));
    frames.push(r.landmarks.map(h=>h.map(({x,y,z})=>[x,y,z])));
    if(elapsed>=2300){
      const word=guess(frames,model);
      if(word)suggest(names[word]);
      else reset('No clear match. Try one word again, switch to quick gestures, or type.');
    }
  }
  function loop(id){
    if(id!==ticket)return;
    const now=performance.now();
    if(video.readyState>=2 && now-lastFrame>55 && video.currentTime!==lastVideo){
      lastVideo=video.currentTime;lastFrame=now;
      try{result(task.recognizeForVideo(video,now),now)}
      catch(e){console.warn('Vision failed:',e.message);loading=null;reset('Could not read the camera. Try a different browser or type instead.')}
    }
    if(ticket===id)raf=requestAnimationFrame(()=>loop(id));
  }
  async function begin(){
    if(stream && mode==='sign'){
      frames=[];captureAt=performance.now()+1300;start.hidden=true;timer.hidden=false;
      timer.textContent='Get ready…';text('Make one sign, then lower your hands.');return;
    }
    if(!navigator.mediaDevices?.getUserMedia){reset('Open the secure link in a browser with camera access, or type instead.');return}
    const id=++ticket;start.disabled=true;title('Preparing…');text('Loading hand recognition on this device. The first time can take a moment.');
    try{
      const ready=await Promise.all([detector(), mode==='sign'?fetch('/talk/words.json').then(r=>r.json()):null]);
      if(id!==ticket)return;
      [task,model]=ready;
      text('Allow camera access to show your hands.');
      const media=await navigator.mediaDevices.getUserMedia({video:{facingMode:'user',width:{ideal:640},height:{ideal:480}},audio:false});
      if(id!==ticket){media.getTracks().forEach(t=>t.stop());return}
      stream=media;video.srcObject=media;$('feed').classList.add('active');
      media.getVideoTracks()[0].onended=()=>{if(id===ticket)reset('Camera stopped. Try again or type.')};
      await video.play();if(id!==ticket)return;
      start.disabled=false;start.hidden=mode==='fast';title('Start signing');
      text(mode==='fast'?'Hold one gesture.':'Ready? Tap Start signing for a short countdown.');
      read=hold();lastFrame=0;lastVideo=-1;
      idle=setTimeout(()=>reset('Camera paused for privacy. Try again or type.'),45000);loop(id);
    }catch(e){
      if(id!==ticket)return;
      const denied=['NotAllowedError','SecurityError'].includes(e.name);
      if(!denied)console.warn('Camera setup:',e.message);
      reset(denied?'Camera access is off. Allow it in browser settings, or type instead.':
        e.name==='NotFoundError'?'No camera found. Please type your reply.':'Camera unavailable. Check your connection and camera, or type instead.');
    }
  }
  $('fast').onclick=()=>choose('fast');$('sign').onclick=()=>choose('sign');start.onclick=begin;choose(mode);
  return ()=>{shut();$('fast').onclick=$('sign').onclick=start.onclick=null};
}
