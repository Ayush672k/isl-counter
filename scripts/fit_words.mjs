import {readFileSync,writeFileSync} from 'node:fs';
import {fit,guess,rank} from '../app/conversation/words.mjs';
const {train,dev}=JSON.parse(readFileSync(0,'utf8'));
const model=fit(train);
if(Object.keys(model).length!==10) throw Error('incomplete train data');
let correct=0,miss=0,unknown=0,other=0,wrong=0;
for(const [label,frames] of dev){
  const pred=guess(frames,model);
  if(label==null){ unknown++; if(pred) other++; }
  else if(!pred) miss++;
  else if(pred===label) correct++;
  else wrong++;
  if(process.env.DETAIL){
    const [[top,s],[,next]]=rank(frames,model);
    console.log(label,top,s.toFixed(2),(s-next).toFixed(3),pred);
  }
}
console.log('Development only, NOT a live or held-out accuracy estimate:',{correct,wrong,miss,other,unknown});
if(!unknown || other || wrong || correct<26) throw Error('Review dev false accepts or coverage before staging');
writeFileSync(process.argv[2],JSON.stringify(model));
