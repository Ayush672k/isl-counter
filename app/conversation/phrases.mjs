// Keyword cues, never a sentence-level translation. Preserve the full original text.
const vocabulary = {
  HELP:'help|assistance|madad', WAIT:'wait|rukiye|intezar', TOMORROW:'tomorrow|kal aaiye|kal aana',
  YES:'yes|haan', NO:'no|nahi', WHERE:'where|kahan', WHICH:'which|kaunsa', WHY:'why|kyun',
  THANK_YOU:'thank you|thanks|thankyou|dhanyavad', TODAY:'today|aaj',
  PLEASE:'please|krpya|kripya', TEACHER:'teacher|adhyapak',
  '@card':'student id|id card|id|identity card', '@paper':'documents?|papers?|kagaz|forms?',
};
const patterns=Object.entries(vocabulary).map(([key,p])=>[key,new RegExp(`\\b(?:${p})\\b`,'g')]);
export const names={HELP:'Help',WAIT:'Wait',TOMORROW:'Tomorrow',YES:'Yes',NO:'No',WHERE:'Where',
  WHICH:'Which',WHY:'Why',THANK_YOU:'Thank you',TODAY:'Today',PLEASE:'Please',TEACHER:'Teacher','@card':'ID card','@paper':'Document'};
export const playbackOnly=new Set(['PLEASE','TEACHER']);
export function cue(text){
  const line=text.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
  const found=patterns.flatMap(([key,re])=>Array.from(line.matchAll(re),m=>[m.index,key]));
  return [...new Set(found.sort((a,b)=>a[0]-b[0]).map(m=>m[1]))].slice(0,5);
}
export const shortcuts={Thumb_Up:'Yes',Thumb_Down:'No',Open_Palm:'Wait',Pointing_Up:'I have a question'};
export function quick(name,score){
  return score>=.6 && Object.hasOwn(shortcuts,name) ? shortcuts[name] : null;
}
