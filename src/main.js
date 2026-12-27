import * as THREE from 'three';

// ---------- STRIKE ARENA 2 : CS2-style tactical FPS (Three.js/WebGL) ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9db8cc);
scene.fog = new THREE.Fog(0xb6a98e, 55, 180);
const camera = new THREE.PerspectiveCamera(78, innerWidth/innerHeight, .1, 400);
const renderer = new THREE.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
renderer.xr.enabled = true; // VR (WebXR / SteamVR)

const sun = new THREE.DirectionalLight(0xffe3b3, 3.2);
sun.position.set(55, 80, 25); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left=-90; sun.shadow.camera.right=90; sun.shadow.camera.top=90; sun.shadow.camera.bottom=-90;
scene.add(sun, new THREE.HemisphereLight(0xbfd9ff, 0x8a6f4d, 1.1));

// procedural realistic textures (canvas noise -> repeat)
function tex(base, noise, size=256, repeat=8){
  const c=document.createElement('canvas'); c.width=c.height=size; const g=c.getContext('2d');
  g.fillStyle=base; g.fillRect(0,0,size,size);
  for(let i=0;i<size*size/9;i++){ const v=(Math.random()-.5)*noise; g.fillStyle=`rgba(${v>0?255:0},${v>0?255:0},${v>0?240:10},${Math.abs(v)})`; g.fillRect(Math.random()*size,Math.random()*size,2,2); }
  for(let i=0;i<28;i++){ g.fillStyle=`rgba(0,0,0,${Math.random()*.08})`; g.fillRect(Math.random()*size,0,1,size); g.fillRect(0,Math.random()*size,size,1); }
  const t=new THREE.CanvasTexture(c); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(repeat,repeat); t.colorSpace=THREE.SRGBColorSpace; return t;
}
const MAT = {
  sand: new THREE.MeshStandardMaterial({map:tex('#c2a06b',.16,256,28), roughness:1}),
  wall: new THREE.MeshStandardMaterial({map:tex('#b99a68',.13,256,4), roughness:.95}),
  wall2:new THREE.MeshStandardMaterial({map:tex('#9d8560',.14,256,4), roughness:.95}),
  stone:new THREE.MeshStandardMaterial({map:tex('#8f8a80',.12,256,5), roughness:.9}),
  crate:new THREE.MeshStandardMaterial({map:tex('#8a6a3e',.2,256,2), roughness:.85}),
  metal:new THREE.MeshStandardMaterial({map:tex('#5b6670',.1,256,3), roughness:.45, metalness:.75}),
  dark: new THREE.MeshStandardMaterial({color:0x23282d, roughness:.6, metalness:.4}),
};

const colliders=[]; // {minX,maxX,minZ,maxZ,h}
function box(x,y,z,sx,sy,sz,mat=MAT.wall){
  const m=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),mat);
  m.position.set(x,y+sy/2,z); m.castShadow=m.receiveShadow=true; scene.add(m);
  colliders.push({minX:x-sx/2,maxX:x+sx/2,minZ:z-sz/2,maxZ:z+sz/2,h:sy});
  return m;
}
function free(x,y,z,sx,sy,sz,mat){ const m=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),mat); m.position.set(x,y,z); m.castShadow=m.receiveShadow=true; scene.add(m); return m; }

// ground + map (Dust-inspired layout)
const ground=new THREE.Mesh(new THREE.PlaneGeometry(220,220),MAT.sand);
ground.rotation.x=-Math.PI/2; ground.receiveShadow=true; scene.add(ground);
// perimeter
box(0,0,-62,124,7,2,MAT.wall2); box(0,0,62,124,7,2,MAT.wall2); box(-62,0,0,2,7,124,MAT.wall2); box(62,0,0,2,7,124,MAT.wall2);
// A site + boxes
box(-34,0,-34,22,5,2); box(-45,0,-23,2,5,22); box(-24,0,-42,14,3.2,8,MAT.stone);
box(-38,0,-36,3,3,3,MAT.crate); box(-34.5,0,-36,3,3,3,MAT.crate); box(-36,3,-36,3,3,3,MAT.crate); box(-30,0,-28,2.5,2.5,2.5,MAT.crate);
// mid / catwalk
box(0,0,-10,34,4,2); box(-8,0,8,2,4,34,MAT.wall2); box(14,0,-28,2,5,42); box(8,0,18,26,3,2,MAT.wall);
// tunnel (dark interior feel via roof)
box(36,0,34,28,5,2); box(36,0,50,28,5,2); free(36,5.2,42,30,.5,18,MAT.dark);
box(28,0,42,2.5,2.5,2.5,MAT.crate); box(46,0,40,3,3,3,MAT.crate);
// B site
box(38,0,-36,20,5,2); box(48,0,-25,2,5,22); box(40,0,-34,3,3,3,MAT.crate); box(43,0,-34,3,3,3,MAT.crate); box(34,0,-20,2.5,2.5,2.5,MAT.crate);
// scattered cover
for(const [x,z] of [[-10,-40],[18,34],[-28,20],[4,-46],[-48,8],[24,-6],[-16,44],[52,12]]) box(x,0,z,3,2.4,3,MAT.crate);
// doors / arches deco
free(-8,4.4,-10,10,.8,2.4,MAT.stone); free(36,5.6,50,12,.8,2.4,MAT.stone);
// palm-ish poles + lamps
for(const [x,z] of [[-50,-50],[50,-50],[-50,50],[50,50],[0,55]]){ free(x,3,z,.35,6,.35,MAT.dark); const s=free(x,6.2,z,1.4,.3,1.4,MAT.metal); }

// sky dome gradient
scene.add(new THREE.Mesh(new THREE.SphereGeometry(300,16,12), new THREE.MeshBasicMaterial({color:0xa8c6de, side:THREE.BackSide, fog:false})));

// ---------- audio (synthesized, no external files) ----------
let AC; const audio=()=>AC??=new (window.AudioContext||window.webkitAudioContext)();
function shot(){ try{ const a=audio(),t=a.currentTime,o=a.createOscillator(),g=a.createGain(),n=a.createBufferSource(),b=a.createBuffer(1,a.sampleRate*.12,a.sampleRate),d=b.getChannelData(0);
 for(let i=0;i<d.length;i++) d[i]=(Math.random()*2-1)*Math.pow(1-i/d.length,2);
 n.buffer=b; const f=a.createBiquadFilter(); f.type='lowpass'; f.frequency.value=1800;
 g.gain.setValueAtTime(.5,t); g.gain.exponentialRampToValueAtTime(.001,t+.14);
 n.connect(f).connect(g).connect(a.destination); n.start(); }catch(e){} }
function hitSnd(head){ try{ const a=audio(),o=a.createOscillator(),g=a.createGain(); o.frequency.value=head?1200:700; g.gain.setValueAtTime(.18,a.currentTime); g.gain.exponentialRampToValueAtTime(.001,a.currentTime+.09); o.connect(g).connect(a.destination); o.start(); o.stop(a.currentTime+.1);}catch(e){} }

// ---------- weapons / player ----------
const WEAPONS={
 AK:{name:'AK-47', dmg:36, head:4, rate:100, mag:30, reserve:90, auto:true, spread:.012, recoil:.028, price:2700, range:120},
 USP:{name:'USP-S', dmg:24, head:3.2, rate:260, mag:12, reserve:48, auto:false, spread:.007, recoil:.016, price:0, range:90},
 AWP:{name:'AWP', dmg:110, head:2, rate:1450, mag:5, reserve:20, auto:false, spread:.001, recoil:.09, price:4750, range:250},
};
let cur='AK';
const state={hp:100, armor:100, money:800, ammo:{AK:30,USP:12,AWP:5}, reserve:{AK:90,USP:48,AWP:20}, scoreCT:0, scoreT:0, round:1, time:115, alive:true, kills:0};
const keys={}; let yaw=0, pitch=0, velY=0, onGround=true, lastShot=0, reloading=false;
const player={pos:new THREE.Vector3(48,1.7,48), r:.55};

// viewmodel gun
const gun=new THREE.Group(); camera.add(gun);
const rig=new THREE.Group(); rig.add(camera); scene.add(rig); // VR-rig: гарнитура двигает камеру, rig - игрока
{
 const body=free(0,0,0,0,0,0,MAT.dark); body.parent?.remove(body);
 const mk=(x,y,z,sx,sy,sz,mat)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),mat); m.position.set(x,y,z); gun.add(m); return m;};
 mk(.28,-.24,-.55,.13,.16,.62,MAT.dark); mk(.28,-.18,-.95,.07,.09,.45,MAT.metal); mk(.28,-.32,-.55,.09,.22,.16,MAT.crate); mk(.28,-.13,-.32,.06,.1,.22,MAT.metal);
 gun.position.set(0,0,.1);
}
const muzzle=new THREE.PointLight(0xffb84d,0,9); scene.add(muzzle);

function collide(p){
 for(const c of colliders){ if(p.x>c.minX-p.r&&p.x<c.maxX+p.r&&p.z>c.minZ-p.r&&p.z<c.maxZ+p.r&&p.y-1.6<c.h){
   const dx1=p.x-(c.minX-p.r), dx2=(c.maxX+p.r)-p.x, dz1=p.z-(c.minZ-p.r), dz2=(c.maxZ+p.r)-p.z;
   const m=Math.min(dx1,dx2,dz1,dz2); if(m===dx1)p.x=c.minX-p.r; else if(m===dx2)p.x=c.maxX+p.r; else if(m===dz1)p.z=c.minZ-p.r; else p.z=c.maxZ+p.r; } }
 p.x=THREE.MathUtils.clamp(p.x,-59,59); p.z=THREE.MathUtils.clamp(p.z,-59,59);
}
// ray vs box for bullets / bots
function rayHit(origin,dir,maxD){
 let best=maxD, hit=null;
 for(const c of colliders){ const inv=new THREE.Vector3(1/dir.x,1/dir.y,1/dir.z); const min=new THREE.Vector3(c.minX,0,c.minZ), max=new THREE.Vector3(c.maxX,c.h,c.maxZ);
  const t0=min.clone().sub(origin).multiply(inv), t1=max.clone().sub(origin).multiply(inv);
  const tmin=Math.max(Math.min(t0.x,t1.x),Math.min(t0.y,t1.y),Math.min(t0.z,t1.z)), tmax=Math.min(Math.max(t0.x,t1.x),Math.max(t0.y,t1.y),Math.max(t0.z,t1.z));
  if(tmax>=Math.max(tmin,0)&&tmin<best){best=tmin;hit=c;} }
 return {d:best,hit};
}

// ---------- bots ----------
const bots=[];
const botMat=new THREE.MeshStandardMaterial({map:tex('#6b4a35',.15,128,2),roughness:.9});
const botMat2=new THREE.MeshStandardMaterial({map:tex('#3f4a3a',.15,128,2),roughness:.9});
function makeBot(i){
 const g=new THREE.Group();
 const mk=(x,y,z,sx,sy,sz,mat)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),mat);m.position.set(x,y,z);m.castShadow=true;g.add(m);return m;};
 mk(0,.85,0,.62,.78,.34,i%2?botMat:botMat2); mk(0,1.48,0,.34,.34,.34,new THREE.MeshStandardMaterial({color:0xd9a77c,roughness:.7})); // body/head
 mk(-.18,.32,0,.2,.65,.22,MAT.dark); mk(.18,.32,0,.2,.65,.22,MAT.dark); mk(-.42,.95,0,.16,.55,.16,i%2?botMat:botMat2); mk(.42,.95,.1,.16,.55,.16,i%2?botMat:botMat2);
 mk(.3,1.05,-.3,.12,.12,.8,MAT.dark); // rifle
 g.userData={hp:100, alive:true, speed:2.2+Math.random(), target:new THREE.Vector3((Math.random()*90-45),1.7,(Math.random()*90-45)), shootCd:Math.random()*2, legSwing:Math.random()*6};
 scene.add(g); bots.push(g); return g;
}
const spawns=[[-40,-40],[-20,-45],[40,-40],[20,45],[-45,20]];
spawns.forEach((s,i)=>{const b=makeBot(i); b.position.set(s[0],0,s[1]);});
function feed(t){ const el=document.getElementById('feed'); el.innerHTML=`<div>${t}</div>`+el.innerHTML; setTimeout(()=>{ if(el.lastChild) el.removeChild(el.lastChild); },5000); }
function msg(t,ms=2200){ const e=document.getElementById('msg'); e.textContent=t; setTimeout(()=>e.textContent='',ms); }

function damageBot(bot,dmg,head){
 bot.userData.hp-=dmg; hitSnd(head); const h=document.getElementById('hit'); h.style.opacity=1; h.style.color=head?'#ffd700':'#ff4545'; setTimeout(()=>h.style.opacity=0,90);
 if(bot.userData.hp<=0&&bot.userData.alive){ bot.userData.alive=false; bot.rotation.x=-Math.PI/2; bot.position.y=.25; state.kills++; state.money+=300; feed(`ВЫ ▸ ${head?'☠ HEADSHOT':'ВРАГ'} <span style="color:#7dff8a">+$300</span>`);
   setTimeout(()=>{ if(state.alive) respawnBot(bot); },3500); checkRound(); }
}
function respawnBot(bot){ const s=spawns[Math.floor(Math.random()*spawns.length)]; bot.position.set(s[0],0,s[1]); bot.rotation.x=0; bot.userData.hp=100; bot.userData.alive=true; }
function checkRound(){
 if(bots.every(b=>!b.userData.alive)){ state.scoreCT++; state.money+=1400; endRound('РАУНД ВЫИГРАН! +$1400'); }
}
function endRound(t){ msg(t+' • Раунд '+(state.round+1),3000); feed(t); setTimeout(()=>{ state.round++; state.time=115; bots.forEach(respawnBot); state.hp=100; player.pos.set(48,1.7,48); updateHUD(); },3200); }
function hurtPlayer(d){
 if(!state.alive) return; const absorbed=Math.min(state.armor, Math.ceil(d*.6)); state.armor-=absorbed; state.hp-=(d-absorbed);
 const dm=document.getElementById('dmg'); dm.style.opacity=.9; setTimeout(()=>dm.style.opacity=0,180);
 if(state.hp<=0){ state.hp=0; state.alive=false; state.scoreT++; feed('ВРАГ ▸ ВЫ'); msg('ВЫ ПОГИБЛИ — раунд за T',3000); setTimeout(()=>{state.alive=true; state.hp=100; state.armor=Math.max(state.armor,50); state.time=115; bots.forEach(respawnBot); player.pos.set(48,1.7,48);},3200); }
 updateHUD();
}
function updateHUD(){
 document.getElementById('hp').textContent=Math.max(0,Math.round(state.hp));
 document.getElementById('ar').textContent=Math.round(state.armor);
 document.getElementById('money').textContent='$'+state.money;
 document.getElementById('ammo').textContent=state.ammo[cur];
 document.getElementById('reserve').textContent=state.reserve[cur];
 document.getElementById('weapon').textContent=WEAPONS[cur].name+(WEAPONS[cur].auto?' • AUTO':' • SEMI');
 document.getElementById('score').textContent=`CT ${state.scoreCT} : ${state.scoreT} T`;
}
// --- VR: курок контроллера = огонь, стик = движение ---
const vrControllers=[renderer.xr.getController(0), renderer.xr.getController(1)];
vrControllers.forEach(c=>{ c.addEventListener('selectstart',()=>{ if(renderer.xr.isPresenting) shoot(); }); rig.add(c); });
function shoot(){
 const now=performance.now(), w=WEAPONS[cur]; if(reloading||!state.alive) return;
 if(now-lastShot<w.rate) return; if(state.ammo[cur]<=0){ reload(); return; }
 lastShot=now; state.ammo[cur]--; shot();
 pitch+=w.recoil; gun.position.z=.22; setTimeout(()=>gun.position.z=.1,55);
 const dir=new THREE.Vector3(0,0,-1).applyEuler(new THREE.Euler(pitch,yaw,0,'YXZ'));
 dir.x+=(Math.random()-.5)*w.spread*2; dir.y+=(Math.random()-.5)*w.spread*2; dir.normalize();
 const origin=camera.position.clone(); const wall=rayHit(origin,dir,w.range);
 let bestD=wall.d, bestBot=null, head=false;
 for(const b of bots){ if(!b.userData.alive) continue;
   for(const [cy,r,hh] of [[1.48,.22,true],[.9,.42,false]]){ const c=b.position.clone(); c.y=cy; const oc=origin.clone().sub(c); const t=-oc.dot(dir); if(t<0||t>bestD) continue; const d2=oc.lengthSq()+t*t - t*t; const perp=origin.clone().add(dir.clone().multiplyScalar(t)).distanceTo(c); if(perp<r){ bestD=t; bestBot=b; head=hh; } } }
 // tracer + impact
 const end=origin.clone().add(dir.clone().multiplyScalar(bestD));
 const line=new THREE.Line(new THREE.BufferGeometry().setFromPoints([origin.clone().add(dir.clone().multiplyScalar(.6)),end]), new THREE.LineBasicMaterial({color:0xffe9a8,transparent:true,opacity:.9}));
 scene.add(line); setTimeout(()=>scene.remove(line),45);
 muzzle.position.copy(end); muzzle.intensity=18; setTimeout(()=>muzzle.intensity=0,40);
 if(bestBot) damageBot(bestBot, w.dmg*(head?w.head:1), head);
 updateHUD();
}
function reload(){ if(reloading) return; const w=WEAPONS[cur], need=w.mag-state.ammo[cur]; if(!need||!state.reserve[cur]) return; reloading=true; msg('ПЕРЕЗАРЯДКА…',900);
 setTimeout(()=>{ const take=Math.min(need,state.reserve[cur]); state.ammo[cur]+=take; state.reserve[cur]-=take; reloading=false; updateHUD(); },1100); }
function buy(code){ const w=WEAPONS[code]; if(state.money>=w.price){ state.money-=w.price; cur=code; state.ammo[code]=w.mag; state.reserve[code]=w.reserve; feed('Куплено: '+w.name); } else feed('<span style="color:#ff6666">Не хватает денег на '+w.name+'</span>'); updateHUD(); }

// input
addEventListener('keydown',e=>{ keys[e.code]=true; if(e.code==='KeyR')reload(); if(e.code==='Digit1'){cur='AK';updateHUD();} if(e.code==='Digit2'){cur='USP';updateHUD();}
 if(e.code==='KeyB'){ const choice=prompt('МАГАЗИН:\n1 — AK-47 ($2700)\n2 — AWP ($4750)\n3 — Броня+здоровье ($1000)','1'); if(choice==='1')buy('AK'); else if(choice==='2')buy('AWP'); else if(choice==='3'&&state.money>=1000){state.money-=1000;state.armor=100;state.hp=Math.min(100,state.hp+40);updateHUD();} }});
addEventListener('keyup',e=>keys[e.code]=false);
let mouseDown=false;
addEventListener('mousedown',e=>{ if(document.pointerLockElement&&e.button===0){ mouseDown=true; shoot(); }});
addEventListener('mouseup',()=>mouseDown=false);
document.getElementById('play').onclick=()=>{ audio(); document.getElementById('menu').style.display='none'; renderer.domElement.requestPointerLock(); msg('РАУНД '+state.round+' — ЗАЧИСТИ КАРТУ!',2600); };
document.getElementById('vr').onclick=async()=>{
 try{
  if(!navigator.xr){ alert('Этот браузер не умеет WebXR. Открой игру в Chrome/Edge на ПК с запущенным SteamVR.'); return; }
  const ok=await navigator.xr.isSessionSupported('immersive-vr');
  if(!ok){ alert('VR-гарнитура не найдена. Подключи SteamVR-гарнитуру, запусти SteamVR и попробуй ещё раз. На обычном экране играй кнопкой ИГРАТЬ.'); return; }
  const session=await navigator.xr.requestSession('immersive-vr',{optionalFeatures:['local-floor','bounded-floor']});
  await renderer.xr.setSession(session);
  document.getElementById('menu').style.display='none'; audio(); msg('VR-РЕЖИМ! Курок контроллера - огонь',3000);
 }catch(e){ alert('VR не запустился: '+e.message); }
};
renderer.domElement.addEventListener('click',()=>{ if(!document.pointerLockElement) renderer.domElement.requestPointerLock(); });
addEventListener('mousemove',e=>{ if(document.pointerLockElement){ yaw-=e.movementX*.0021; pitch-=e.movementY*.0021; pitch=THREE.MathUtils.clamp(pitch,-1.45,1.45); }});
addEventListener('resize',()=>{ camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth,innerHeight); });

// main loop
const clock=new THREE.Clock(); let timerAcc=0;
function animate(){
 const dt=Math.min(clock.getDelta(),.05);
 if((document.pointerLockElement||renderer.xr.isPresenting)&&state.alive){
   const speed=(keys.ShiftLeft?8.2:keys.ControlLeft||keys.KeyC?3:5.2);
   const f=new THREE.Vector3(-Math.sin(yaw),0,-Math.cos(yaw)), r=new THREE.Vector3(-f.z,0,f.x), mv=new THREE.Vector3();
   if(keys.KeyW)mv.add(f); if(keys.KeyS)mv.sub(f); if(keys.KeyD)mv.add(r); if(keys.KeyA)mv.sub(r);
   if(mv.lengthSq()){ mv.normalize().multiplyScalar(speed*dt); player.pos.add(mv); }
   if(keys.Space&&onGround){ velY=7.5; onGround=false; }
   if(WEAPONS[cur].auto&&mouseDown) shoot();
   // стик левого контроллера в VR
   if(renderer.xr.isPresenting){ const sess=renderer.xr.getSession(); if(sess) for(const src of sess.inputSources){ if(src.handedness==='left'&&src.gamepad){ const ax=src.gamepad.axes; if(Math.abs(ax[2])>.15||Math.abs(ax[3])>.15){ const hd=new THREE.Vector3(); camera.getWorldDirection(hd); hd.y=0; hd.normalize(); const f=hd, r=new THREE.Vector3(-f.z,0,f.x); player.pos.add(f.multiplyScalar(-ax[3]*5*dt)).add(r.multiplyScalar(ax[2]*5*dt)); } } } }
 }
 velY-=22*dt; player.pos.y+=velY*dt; const eye=(keys.ControlLeft||keys.KeyC)?1.25:1.7;
 if(player.pos.y<=eye){ player.pos.y=eye; velY=0; onGround=true; }
 collide(player.pos);
 if(renderer.xr.isPresenting){ rig.position.set(player.pos.x,0,player.pos.z); camera.position.set(0,0,0); }
 else { rig.position.set(0,0,0); camera.position.copy(player.pos); camera.position.y=player.pos.y; camera.rotation.set(pitch,yaw,0,'YXZ'); }
 gun.rotation.x=THREE.MathUtils.lerp(gun.rotation.x, (keys.KeyW||keys.KeyA||keys.KeyS||keys.KeyD)?Math.sin(performance.now()*.012)*.012:0, .2);

 // bots AI: patrol -> chase -> shoot
 for(const b of bots){ const u=b.userData; if(!u.alive) continue;
   const toP=player.pos.clone().sub(b.position); const dist=toP.length();
   if(dist<38&&state.alive){ u.target.copy(player.pos); if(dist>7){ b.position.add(toP.normalize().multiplyScalar(u.speed*dt)); } b.lookAt(player.pos.x,0,player.pos.z);
     u.shootCd-=dt; if(u.shootCd<=0&&dist<42){ u.shootCd=.7+Math.random()*1.1; shot(); const acc=Math.max(.12,.55-dist*.008); if(Math.random()<acc) hurtPlayer(6+Math.random()*13); const o=b.position.clone(); o.y=1.25; const e2=player.pos.clone(); const l=new THREE.Line(new THREE.BufferGeometry().setFromPoints([o,e2]),new THREE.LineBasicMaterial({color:0xff9a7a,transparent:true,opacity:.65})); scene.add(l); setTimeout(()=>scene.remove(l),50); }
   } else { if(b.position.distanceTo(u.target)<2) u.target.set(Math.random()*100-50,1.7,Math.random()*100-50); const d=u.target.clone().sub(b.position); d.y=0; b.position.add(d.normalize().multiplyScalar(u.speed*.55*dt)); b.lookAt(u.target.x,0,u.target.z); }
   // simple collision keep-out
   const bp=new THREE.Vector3(b.position.x,1.7,b.position.z); collide(bp); b.position.x=bp.x; b.position.z=bp.z;
   b.position.y=Math.abs(Math.sin(performance.now()*.008+u.legSwing))*.04;
 }
 // round timer
 timerAcc+=dt; if(timerAcc>=1){ timerAcc=0; if(state.time>0) state.time--; const m=Math.floor(state.time/60), s=String(state.time%60).padStart(2,'0'); document.getElementById('timer').textContent=`${m}:${s} • РАУНД ${state.round}`;
   if(state.time===0){ state.scoreT++; endRound('ВРЕМЯ ВЫШЛО'); state.time=115; } }
 renderer.render(scene,camera);
}
updateHUD(); renderer.setAnimationLoop(animate);
