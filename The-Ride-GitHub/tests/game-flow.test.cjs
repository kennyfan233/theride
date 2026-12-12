const assert=require('node:assert/strict');
const fs=require('node:fs');const vm=require('node:vm');const path=require('node:path');
const root=path.join(__dirname,'..');
const env={};vm.createContext(env);vm.runInContext(fs.readFileSync(path.join(root,'web/chapter3-story.js'),'utf8'),env);
const advance=(s,n)=>{for(let i=0;i<n*10;i++)s.tick(.1)};
const s=new env.RideStory();assert.equal(s.medicine(),false);advance(s,40);assert.equal(s.phase,'sailing');assert.equal(s.due,undefined);assert.equal(s.doses,undefined);
const migrated=new env.RideStory({phase:'routine',doses:1,due:true,clock:12,message:'Routine recorded · 1/3'});assert.equal(migrated.phase,'shore');assert.equal(migrated.due,undefined);assert.equal(migrated.message,'');
s.arrive();assert.equal(s.phase,'shore');
for(let i=0;i<600&&s.phase==='shore';i++)s.tick(.1);assert.equal(s.phase,'chapter4intro');
s.action();assert.equal(s.phase,'grass');advance(s,4.2);assert.equal(s.phase,'restMeditation');for(let i=0;i<65;i++)s.rotate(.1);assert.equal(s.phase,'chapter4');s.progress=1180;s.action();assert.equal(s.phase,'complete');
const legacy=new env.RideStory({phase:'choice',extra:2,message:'Taking more makes this character feel heavier.'});assert.equal(legacy.phase,'shore');assert.equal(legacy.message,'');assert.equal(legacy.medicine(),false);
const source=fs.readFileSync(path.join(root,'web/game.html'),'utf8');
const original=source.match(/function boatAct\(k\)\{[^\n]+/)[0];
const gate={boatMode:'play',roomActive:false,keys:new Set(['KeyF']),boatGates:[1050,2450,3850],bx:500,bv:0,story:{message:''},boatOpen:new Set(),bl:0,emotion:90,boatChoice:0,saves:0,effect(){},saveBoat(){this.saves++}};
vm.createContext(gate);vm.runInContext(original,gate);vm.runInContext("boatAct('KeyF')",gate);assert.equal(gate.boatOpen.size,1);vm.runInContext("boatAct('KeyF')",gate);assert.equal(gate.boatOpen.size,1);
assert(!source.includes("type==='ride:pause'"));
console.log('PASS: no dosing schedule, old-save migration, direct shore transition, every story transition, saved state, one-circle completion, stale-key gate interaction, no workflow pause.');
const lifeFunction=source.slice(source.indexOf('function lifeStep(dt)'),source.indexOf('function drawLifeIcon'));
const support={supportTimer:0,wavePower:0,wheelSpinning:0,wheelWait:100,wheelTurns:0,lifeObjects:[{item:['barbell','fitness','Exercise',1],x:100,y:355,age:0}],bx:100,boatDepth:0,boatLift:0,emotion:50,wheelStress:20,bl:0,bv:0,medTimer:0,meditate:0,boatMode:'play',seaY(){return 355},effect(){},spinLife(){}};
vm.createContext(support);vm.runInContext(lifeFunction,support);vm.runInContext('lifeStep(.1)',support);assert.equal(support.emotion,57);assert.equal(support.supportTimer,8);vm.runInContext('lifeStep(.1)',support);assert(support.supportTimer<8);assert(source.includes("['🏋','健身','Exercise / barbell',1]"));console.log('PASS: yellow support pickup restores energy and grants a timed movement buff.');
const restartSource=source.slice(source.indexOf('function restartCurrentChapter(){'),source.indexOf("$('restartChapter').onclick"));
for(const chapter of [1,2,3,4]){
 const calls=[];const context={fourthPhases:['chapter4intro','grass','restMeditation','chapter4','complete'],keys:new Set(['ArrowUp']),storyPointer:true,storyAngle:1,supportTimer:7,boating:chapter>=3,walking:chapter===2,story:{phase:chapter===4?'chapter4':'sailing',fatigue:20,go(p){this.phase=p;this.progress=0}},RideStory:env.RideStory,storyLoaded:false,lastReminder:true,storySaveClock:5,careCooldown:20,mode:'play',boatMode:'paused',roomActive:true,$(){return {}},begin(){calls.push('ride')},enterWalk(v){assert.equal(v,false);calls.push('walk')},enterBoat(v){assert.equal(v,false);calls.push('boat')},saveWalk(){},saveBoat(){},persistStory(){}};
 vm.createContext(context);vm.runInContext(restartSource,context);vm.runInContext('restartCurrentChapter()',context);assert.equal(context.keys.size,0);assert.equal(context.supportTimer,0);
 if(chapter<4)assert.equal(calls[0],['ride','walk','boat'][chapter-1]);else{assert.equal(context.story.progress,0);assert.equal(context.boatMode,'play');}
}
console.log('PASS: restart dispatch for all four chapters.');

const handler=source.slice(source.indexOf('function handleGameKeyDown(e){'),source.indexOf("window.addEventListener('keydown',handleGameKeyDown"));
const keyCalls=[];const keyboard={press(k){keyCalls.push(k)},mode:'play',walking:false,boating:true,story:{phase:'chapter4'}};vm.createContext(keyboard);vm.runInContext(handler,keyboard);
for(const target of [{tagName:'INPUT',type:'range'},{tagName:'BUTTON'},{tagName:'CANVAS'}])keyboard.handleGameKeyDown({code:'KeyF',key:'f',target,preventDefault(){},stopImmediatePropagation(){}});
assert.equal(keyCalls.length,3);keyboard.handleGameKeyDown({code:'KeyF',key:'f',target:{tagName:'INPUT',type:'text'},preventDefault(){},stopImmediatePropagation(){}});assert.equal(keyCalls.length,3);
console.log('PASS: F dispatch from volume slider, button and canvas; typing fields unaffected.');
const roomCode=source.slice(source.indexOf('function darkRoomStep(dt)'),source.indexOf('function darkRoomDraw()'));
const room={roomClock:0,roomX:480,roomY:380,roomTarget:{x:480,y:380},keys:new Set(['ArrowRight']),roomBlocks:[],roomPickups:[],roomCare:0,emotion:100,roomActive:true,roomDone:false,wheelStress:0,lifeObjects:[],effect(){},boatPanel(){}};
vm.createContext(room);vm.runInContext(roomCode,room);vm.runInContext('darkRoomStep(.1)',room);assert(room.roomX>480);room.keys.clear();const stopped=room.roomX;vm.runInContext('darkRoomStep(.1)',room);assert.equal(room.roomX,stopped);room.roomTarget={x:600,y:380};vm.runInContext('darkRoomStep(.1)',room);assert(room.roomX>stopped);room.roomX=925;room.keys.add('ArrowRight');vm.runInContext('darkRoomStep(.1)',room);assert.equal(room.roomX,925);console.log('PASS: quiet-room keyboard movement, key release, pointer target and boundaries.');

const groundContext={};vm.createContext(groundContext);vm.runInContext(source.match(/function fourthGround\(position\)\{[^\n]+/)[0],groundContext);assert(groundContext.fourthGround(270)<groundContext.fourthGround(0));assert(groundContext.fourthGround(570)>groundContext.fourthGround(300));assert(groundContext.fourthGround(1020)<groundContext.fourthGround(600));assert.equal(groundContext.fourthGround(1200),160);console.log('PASS: fourth-chapter rest, seated meditation, ascending/descending/new staircase and door ending.');
const memoryCode=source.slice(source.indexOf('function activeChapter()'),source.indexOf('const chooser=document.createElement'));
const local=new Map();const memoryContext={boating:true,walking:false,fourthPhases:['chapter4intro','grass','restMeditation','chapter4','complete'],story:{phase:'next',progress:0},journeyProfile:{last:3,unlocked:3,completed:[]},unlockedChapter:3,mode:'play',walkMode:'play',$(){return {hidden:true}},saveBoat(){},persistStory(){},saveWalk(){},saveLocal(){},localStorage:{setItem(k,v){local.set(k,v)}}};
vm.createContext(memoryContext);vm.runInContext(memoryCode,memoryContext);vm.runInContext('rememberJourney()',memoryContext);assert.equal(memoryContext.journeyProfile.unlocked,4);assert(local.has('ride-story-chapter-3'));memoryContext.story={phase:'chapter4',progress:420};vm.runInContext('rememberJourney()',memoryContext);assert.equal(JSON.parse(local.get('ride-profile-v1')).last,4);assert.equal(JSON.parse(local.get('ride-story-chapter-4')).progress,420);assert.equal(JSON.parse(local.get('ride-story-chapter-3')).phase,'next');console.log('PASS: chapter unlock, last-played memory and separate chapter-three/four checkpoints.');

const bottle=new env.RideStory({phase:'next'});bottle.hitHazard({id:200,type:'alcohol'});assert.equal(bottle.unstable,7);bottle.hitHazard({id:200,type:'alcohol'});assert.equal(bottle.fatigue,8);advance(bottle,7.2);assert.equal(bottle.unstable,0);
const pills=new env.RideStory({phase:'next'});pills.hitHazard({id:201,type:'pills'});assert.equal(pills.visions,6);pills.hitHazard({id:202,type:'pills'});assert.equal(pills.heavy,8);advance(pills,8.2);assert.equal(pills.visions,0);assert.equal(pills.heavy,0);
const normal=new env.RideStory({phase:'shore',progress:20}),heavy=new env.RideStory({phase:'shore',progress:20,heavy:8});normal.tick(.1);heavy.tick(.1);assert(heavy.progress<normal.progress);for(const x of new Set(env.RideStory.HAZARDS.map(o=>o.x)))assert(env.RideStory.HAZARDS.filter(o=>o.x===x).length<3);console.log('PASS: distinct hazard effects, expiry, single collision penalty, heavy movement and an open lane at each obstacle row.');

keyboard.story.phase='sailing';const beforeGateKey=keyCalls.length;keyboard.handleGameKeyDown({code:'KeyF',key:'f',target:{tagName:'CANVAS'},preventDefault(){},stopImmediatePropagation(){}});assert.equal(keyCalls.length,beforeGateKey);assert(source.includes("gateButton.onclick=()=>{boatAct('KeyF')"));console.log('PASS: sailing gates use click activation; keyboard F is ignored while sailing.');
