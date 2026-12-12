/* Deterministic chapter-three progression; no real-world dosing model. */
(function(root){
const HAZARDS=[{id:100,x:180,lane:0,type:'alcohol'},{id:101,x:310,lane:1,type:'pills'},{id:102,x:440,lane:0,type:'pills'},{id:103,x:440,lane:2,type:'alcohol'},{id:104,x:610,lane:1,type:'conflict'},{id:105,x:750,lane:0,type:'pills'},{id:106,x:750,lane:1,type:'alcohol'},{id:107,x:950,lane:2,type:'pills'},{id:108,x:1080,lane:0,type:'conflict'}];
class RideStory {
 constructor(saved){Object.assign(this,{phase:'sailing',extra:0,bodyWidth:0,stable:0,careTaken:false,visions:0,heavy:0,unstable:0,elapsed:0,progress:0,lane:1,turn:0,fatigue:0,hits:[],fourthTaken:[],message:''},saved||{});if(['slide','submerged','climb','meditation','sunrise','next'].includes(this.phase)){this.phase='chapter4intro';this.progress=0;this.elapsed=0;this.message='';}delete this.clock;delete this.doses;delete this.due;if(['routine','choice'].includes(this.phase)){this.phase='shore';this.elapsed=0;this.progress=0;this.message='';}if(/reminder|routine|\/3/i.test(this.message))this.message='';}
 tick(dt){dt=Math.min(.1,Math.max(0,dt));this.elapsed+=dt;for(const effect of ['visions','heavy','unstable','stable'])this[effect]=Math.max(0,this[effect]-dt);
  if(this.phase==='burden'&&this.elapsed>=5)this.go('shore');
  if(this.phase==='shore'){const before=this.progress;const pace=55+(Math.floor(this.progress/240)%2?22:0);this.progress+=dt*pace*(this.heavy>0?.62:1);if(!this.careTaken&&this.lane===1&&before<=100&&this.progress>=75)this.takeCare();for(const obstacle of HAZARDS)if(!this.hits.includes(obstacle.id)&&obstacle.lane===this.lane&&before<=obstacle.x+18&&this.progress>=obstacle.x-18)this.hitHazard(obstacle);if(this.progress>=1200)this.go('chapter4intro');}
  if(this.phase==='slide'){this.progress=Math.min(1,this.elapsed/6);if(this.elapsed>=6)this.go('submerged');}
  if(this.phase==='submerged'&&this.elapsed>=4)this.go('climb');
  if(this.phase==='grass'&&this.elapsed>=4)this.go('restMeditation');
  if(this.phase==='sunrise'&&this.elapsed>=5)this.go('next');
 }
 go(phase){this.phase=phase;this.elapsed=0;this.progress=0;this.message='';if(['meditation','restMeditation'].includes(phase))this.turn=0;}
 hitHazard(o){if(this.hits.includes(o.id))return;this.hits.push(o.id);this.fatigue=Math.min(70,this.fatigue+8);if(o.type==='conflict'){this.unstable=this.stable>0?1.5:6;this.message='Conflict · step away and find your balance';}else if(o.type==='alcohol'){this.unstable=this.stable>0?1.5:7;this.message='Unsteady · keep choosing your lane';}else if(o.id%2){this.visions=6;this.message='Double vision · follow the solid path';}else{this.heavy=8;this.message='Heavy steps · movement will recover';}}
 medicine(){return false;}
 takeCare(){if(this.careTaken)return false;this.careTaken=true;this.stable=18;this.unstable=0;this.bodyWidth=8;this.message='This rider: steadier mood · body changes';return true;}
 arrive(){this.fatigue=Math.max(15,this.fatigue);this.go('shore');}
 action(){if(this.phase==='next'){this.go('chapter4intro');}else if(this.phase==='chapter4intro'){this.go('grass');}else if(this.phase==='chapter4'&&this.progress>=1180)this.go('complete');}
 climb(dt){if(this.phase==='climb'){this.progress+=Math.min(.1,dt)*.24;if(this.progress>=1)this.go('meditation');}}
 rotate(delta){if(!['meditation','restMeditation'].includes(this.phase)||Math.abs(delta)>.65)return;this.turn+=Math.abs(delta);if(this.turn>=Math.PI*2){this.fatigue=Math.max(10,this.fatigue-15);this.go(this.phase==='restMeditation'?'chapter4':'sunrise');}}
}
RideStory.HAZARDS=HAZARDS;root.RideStory=RideStory;
})(typeof window==='undefined'?globalThis:window);
