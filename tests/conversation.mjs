import { strict as assert } from 'node:assert';
import {cue, quick} from '../app/conversation/phrases.mjs';
assert.deepEqual(cue('Do you need HELP?'),['HELP']);
assert.deepEqual(cue('do you need any help today?'),['HELP','TODAY']);
assert.deepEqual(cue('Please show your student ID.'),['@card']);
assert.deepEqual(cue('please come back tomorrow'),['TOMORROW']);
assert.deepEqual(cue('No, thank you.'),['NO','THANK_YOU']);
assert.deepEqual(cue('what is your name?'),[]);
assert.deepEqual(cue('yahan rukiye'),['WAIT']);
assert.deepEqual(cue('noteworthy'),[]);
assert.deepEqual(cue('can you show your documents?'),['@paper']);
assert.equal(quick('Thumb_Up',.9),'Yes');
assert.equal(quick('None',.9),null);
assert.equal(quick('Thumb_Down',.2),null);
import {hold} from '../app/conversation/camera.mjs';
const read=hold();
for(let t=0;t<500;t+=100)assert.equal(read('Yes',t),null);
assert.equal(read(null,520),null);
assert.equal(read('Yes',750),null);
assert.equal(read('No',800),null);
for(let t=900;t<1600;t+=100)assert.equal(read('No',t),null);
assert.equal(read('No',1600),'No');
assert.equal(read('No',3100),null);

// One missing detection should pause progress, not lose a valid hold.
const steady = hold();
for (const t of [0,120,240,360,480]) assert.equal(steady('Wait',t),null);
assert.equal(steady(null,540),null);
for (const t of [620,730,850]) assert.equal(steady('Wait',t),null);
assert.equal(steady('Wait',965),'Wait');

const changes=[];
const check=hold((label,p)=>changes.push([label,p]));
for (let t=0;t<=600;t+=100) check('Yes',t);
assert.deepEqual(changes.at(-1),['Yes',.75]);
assert.equal(check(null,650,true),null); // second hand breaks the hold
assert.deepEqual(changes.at(-1),[null,0]);
assert.equal(check('Yes',700),null);
assert.equal(check('Yes',800),null);
check('No',880);
assert.deepEqual(changes.at(-1),['No',0]);
check(null,920);check(null,990);
assert.deepEqual(changes.at(-1),[null,0]);
for(const t of [1100,1500,1900,1900])assert.equal(check('No',t),null);
assert.deepEqual(changes.at(-1),['No',0]);
console.log('Phrase, gesture and stability checks passed');
