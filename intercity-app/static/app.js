'use strict';
const $=id=>document.getElementById(id);
const body=$('body');
function node(tag,text='',cls=''){const n=document.createElement(tag);n.className=cls;n.textContent=text;return n;}
function add(...items){body.append(...items);}
function btn(text,fn,cls='primary'){const b=node('button',text,cls);b.type='button';b.addEventListener('click',()=>safe(fn));return b;}
function link(text,icon,fn,sub=''){const b=node('button','','action');b.append(glyph(icon));const copy=node('div',text,'copy');if(sub)copy.append(node('span',sub,'hint'));b.append(copy);b.addEventListener('click',()=>safe(fn));return b;}
function card(title,subtitle='',icon='route'){const c=node('div','','card route-card');c.append(glyph(icon));const cp=node('div',title,'copy');if(subtitle){const p=node('p',subtitle,'hint');p.style.margin='4px 0 0';cp.append(p);}c.append(cp);return c;}
function panel(...children){const p=node('div','','detail');p.append(...children);return p;}
function field(f,name,label,type='text',value='',opts={}){
  const l=node('label',label);l.append(glyph(type==='datetime-local'?'clock':type==='number'?'list':'pin'));
  const i=document.createElement(type==='select'?'select':'input');i.name=name;
  if(type==='select'){for(const [v,t] of opts.choices){const o=node('option',t);o.value=v;i.append(o);}}else i.type=type;
  i.value=value;i.required=opts.required!==false;if(opts.min!==undefined)i.min=opts.min;if(opts.max!==undefined)i.max=opts.max;if(opts.step)i.step=opts.step;if(opts.placeholder)i.placeholder=opts.placeholder;if(opts.maxLength)i.maxLength=opts.maxLength;
  l.append(i);f.append(l);return i;
}
function form(submit,callback){const f=node('form');f.addEventListener('submit',async e=>{e.preventDefault();const b=f.querySelector('button[type=submit]');if(b)b.disabled=true;try{await safe(()=>callback(Object.fromEntries(new FormData(f))));}finally{if(b)b.disabled=false;}});f.finish=()=>{const b=node('button',submit,'primary');b.type='submit';f.append(b);add(f);};return f;}
async function api(path,data){const r=await fetch('/api'+path,{method:data===undefined?'GET':'POST',headers:data===undefined?{}:{'Content-Type':'application/json','X-Intercity':'1'},body:data===undefined?undefined:JSON.stringify(data)});const j=await r.json();if(!r.ok)throw Error(j.error||'Үйлдэл амжилтгүй.');return j;}
let me=null, mode='PASSENGER',driver=false, page='home', history=[], args={}, busy=false;
const states={OPEN:'Нээлттэй',PENDING:'Хүлээгдэж байна',CONFIRMED:'Баталгаажсан',REJECTED:'Татгалзсан',CANCEL_REQUESTED:'Цуцлах хүсэлт',CANCELLED:'Цуцлагдсан',PICKED_UP:'Ачаа авсан',IN_TRANSIT:'Замд явж байна',IN_PROGRESS:'Замд явж байна',ARRIVED:'Очсон · код хүлээж байна',DELIVERED:'Хүргэгдсэн',COMPLETED:'Дууссан'};
const S=x=>states[x]||x, C=()=>mode==='CARGO', route=t=>t.origin+' → '+t.destination, date=t=>t.depart.replace('T',' · '), amount=r=>r.quantity+(r.kind==='CARGO'?' кг':' хүн'), kindTitle=()=>C()?'Хүргэлт':'Зорчигч тээвэр';
function status(msg=''){ $('status').textContent=msg; }
async function safe(fn){try{status();await fn();}catch(e){status(e.message);}}
function nav(){const n=$('nav');n.replaceChildren();const items=driver?[['home','home','Нүүр'],['newtrip','car','Үүсгэх'],['mytrips','list','Аяллууд'],['inbox','bell','Хүсэлт'],['profile','user','Профайл']]:[['home','home','Нүүр'],['search',C()?'box':'car','Хайх'],['orders','list','Захиалга'],['notifications','bell','Мэдэгдэл'],['profile','user','Профайл']];for(const [p,icon,t] of items){const b=node('button','','navbutton'+(p===page?' active':''));b.append(glyph(icon),node('span',t));b.addEventListener('click',()=>safe(()=>go(p)));n.append(b);}n.hidden=!me;}
function title(t){$('title').textContent=t;body.replaceChildren();nav();$('back').disabled=history.length===0;}
async function go(p,a={},push=true){if(push&&p!==page)history.push([page,args]);page=p;args=a;status();await render();}
$('back').onclick=()=>safe(async()=>{const prev=history.pop();if(prev)await go(prev[0],prev[1],false);});
$('brand').append(glyph('route'));
function switching(isDriver,kind){driver=isDriver;mode=kind;history=[];return go('home',{},false);}
function modes(current,cb){const d=node('div','','mode');for(const [v,t] of [['INTERCITY','Хот хооронд'],['CITY','Хот дотор']])d.append(btn(t,()=>cb(v),v===current?'selected':''));return d;}
function defaultTime(){const d=new Date(Date.now()+86400000);return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16);}
function showTrip(t,fn){return link(route(t),C()?'box':'car',fn,date(t)+' · '+t.driver_name+' · '+(C()?t.free_weight+' кг':t.free_seats+' сул суудал')+' · '+S(t.status));}
function reqCard(r,received){const p=panel(node('strong',route(r)),node('span',S(r.status),'status-pill'),node('p',amount(r)+' · '+(received?r.requester_name:r.driver_name)+' · '+date(r),'hint'));if(r.note)p.append(node('p',r.note,'hint'));p.append(btn('Дэлгэрэнгүй',()=>go('request',{id:r.id,received}),'secondary'));return p;}
async function act(r,action,received,extra={}){await api('/requests/'+r.id+'/action',{action,...extra});await go('request',{id:r.id,received},false);}
async function tripAct(t,action){if(action==='cancel'&&!confirm('Аяллыг цуцлах уу?'))return;await api('/trips/'+t.id+'/action',{action});await go('trip',{id:t.id,own:true},false);}
async function render(){
 if(!me&&!['home','login','register','tracking'].includes(page)){page='login';args={};}
 if(page==='tracking'){
  title('Хүргэлтийн төлөв шалгах');
  const token=args.token||'';
  if(!token){const f=form('Шалгах',d=>go('tracking',{token:d.token},false));field(f,'token','Илгээгчээс авсан хяналтын түлхүүр');f.finish();}
  else{const {delivery:r}=await api('/tracking?token='+encodeURIComponent(token));add(card(route(r),date(r)+' · '+amount(r),'route'),card(S(r.status),'Хүргэлт #'+r.id,'check'));if(r.status==='ARRIVED'){const f=form('Ачаа хүлээн авснаа баталгаажуулах',async d=>{await api('/tracking',{token,code:d.code});await go('tracking',{token},false);});field(f,'code','Илгээгчээс авсан 6 оронтой код','text','',{maxLength:6});f.finish();}add(btn('Төлөв шинэчлэх',()=>go('tracking',{token},false),'secondary'));}
  add(btn('Нүүр хуудас',()=>go('home'),'secondary'));
 }else if(page==='home'){
  title(driver?'Жолоочийн самбар':'Үйлчилгээ сонгох');add(art(C()?'D':'T',driver));
  if(!me){add(btn('Хүргэлтийн төлөв шалгах',()=>go('tracking'),'secondary'));add(card('Intercity-д тавтай морил','Хүн болон бараа, эд зүйл дайгдах үйлчилгээ','user'),btn('Нэвтрэх',()=>go('login')),btn('Бүртгүүлэх',()=>go('register'),'secondary'));return;}
  add(card(me.name,driver?'Жолоочийн горим': 'Хэрэглэгчийн горим','user'));
  if(driver){add(btn(C()?'Хүргэлт үүсгэх':'+ Шинэ аялал үүсгэх',()=>go('newtrip')),link('Миний аяллууд','car',()=>go('mytrips')),link('Ирсэн хүсэлтүүд','bell',()=>go('inbox')),link(C()?'Аяллын жолооч болох':'Хүргэлтийн жолооч болох','route',()=>switching(true,C()?'PASSENGER':'CARGO')),link('Зорчигч / илгээгч болох','user',()=>switching(false,mode)));}
  else {add(btn('Зорчигч тээвэр',()=>{mode='PASSENGER';return go('search');},'primary service-tile'),btn('Хүргэлт',()=>{mode='CARGO';return go('search');},'primary service-tile'),link('Миний захиалгууд','list',()=>go('orders')),link('Жолоочийн горимд шилжих','car',()=>me.driver?switching(true,mode):go('driver')));}
 }else if(page==='login'||page==='register'){
  const reg=page==='register';title(reg?'Бүртгүүлэх':'Нэвтрэх');add(art('T'));
  const f=form(reg?'Бүртгэл үүсгэх':'Нэвтрэх',async d=>{me=(await api(reg?'/register':'/login',d)).user;driver=false;history=[];await go('home',{},false);});
  if(reg)field(f,'name','Нэр','text','',{maxLength:80});field(f,'phone','Утасны дугаар','tel','',{maxLength:15});field(f,'password','Нууц үг (8-аас дээш тэмдэгт)','password');f.finish();add(btn(reg?'Нэвтрэх':'Бүртгүүлэх',()=>go(reg?'login':'register'),'secondary'));
 }else if(page==='search'){
  title(C()?'Хүргэлт захиалах':'Аялал хайх');add(art(C()?'D':'T'));
  const scope=args.scope||'INTERCITY';add(modes(scope,v=>go('search',{scope:v},false)));
  const f=form(C()?'Маршрут хайх':'Аялал хайх',async d=>{await go('results',{...d,kind:mode,scope});});
  field(f,'origin',C()?'Авах хаяг':'Суух цэг','text',args.origin||'',{required:false,placeholder:scope==='CITY'?'Сүхбаатарын талбай':'Улаанбаатар'});
  field(f,'destination',C()?'Хүргэх хаяг':'Буух цэг','text',args.destination||'',{required:false,placeholder:scope==='CITY'?'Баянзүрх':'Дархан'});
  field(f,'date','Явах өдөр (заавал биш)','date','',{required:false});
  field(f,'quantity',C()?'Ачааны жин (кг)':'Зорчигчдын тоо','number',C()?'5':'1',{min:C()?0.001:1,max:C()?10000:20,step:C()?'0.001':'1'});
  if(C()){field(f,'note','Ачааны тайлбар','text','',{maxLength:500});field(f,'recipient','Хүлээн авагчийн утас','tel','',{maxLength:15});}
  f.finish();add(node('p','Чиглэлээ хоосон үлдээвэл бүх боломжит аяллыг харуулна.','hint'));
 }else if(page==='results'){
  title(C()?'Боломжит маршрут':'Боломжит аяллууд');const q=new URLSearchParams({kind:args.kind,scope:args.scope,origin:args.origin,destination:args.destination,date:args.date,quantity:args.quantity});const {trips}=await api('/trips?'+q);add(node('div',trips.length+' тохирох аялал олдлоо','title2'));
  for(const t of trips)add(showTrip(t,()=>go('trip',{id:t.id,search:args})));if(!trips.length)add(card('Тохирох маршрут алга','Чиглэл, өдөр, суудал эсвэл даацаа өөрчилнө үү.','route'));add(btn('Дахин хайх',()=>go('search',args),'secondary'));
 }else if(page==='trip'){
  const {trip:t}=await api('/trips/'+args.id);const own=t.owner===me.id;title('Аяллын дэлгэрэнгүй');add(card(route(t),date(t)+' · '+S(t.status),'route'),card(t.driver_name,t.vehicle+' · '+t.plate+(t.rating?' · ★ '+t.rating:''),'user'),card('Сул суудал: '+t.free_seats+'/'+t.seats,'Үлдсэн даац: '+t.free_weight+'/'+t.weight+' кг','car'),card('Уулзах цэг',t.meeting||t.origin,'pin'));
  if(own){add(link('Хүсэлтүүд','list',()=>go('inbox',{trip:t.id})));if(t.status==='OPEN'){add(btn('Мэдээлэл засах',()=>go('newtrip',{trip:t}),'secondary'),btn('Аялал эхлүүлэх',()=>tripAct(t,'start')),btn('Аялал цуцлах',()=>tripAct(t,'cancel'),'danger'));}if(t.status==='IN_PROGRESS')add(btn('Аялал дуусгах',()=>tripAct(t,'finish')));}
  else if(t.status==='OPEN')add(btn(C()?'Хүргэлт захиалах':'Дайгдах хүсэлт илгээх',()=>go('confirm',{trip:t,search:args.search||{}})));
 }else if(page==='confirm'){
  const t=args.trip, a=args.search;title('Хүсэлт баталгаажуулах');add(card(route(t),date(t),'route'));
  const f=form('Хүсэлт илгээх',async d=>{const {id}=await api('/requests',{trip:t.id,kind:mode,origin:t.origin,destination:t.destination,quantity:Number(d.quantity),note:d.note||'',recipient:d.recipient||''});await go('request',{id,received:false});});
  field(f,'quantity',C()?'Жин (кг)':'Зорчигчдын тоо','number',a.quantity||1,{min:C()?0.001:1,max:C()?t.free_weight:t.free_seats,step:C()?'0.001':'1'});
  field(f,'note',C()?'Ачааны тайлбар':'Нэмэлт мэдээлэл','text',a.note||'',{required:C(),maxLength:500});
  if(C())field(f,'recipient','Хүлээн авагчийн утас','tel',a.recipient||'');f.finish();
 }else if(page==='orders'||page==='inbox'){
  const received=page==='inbox';title(received?'Ирсэн хүсэлтүүд':'Миний захиалгууд');const {requests}=await api('/requests?mode='+(received?'received':'sent'));const selected=requests.filter(r=>r.kind===mode&&(!args.trip||r.trip===args.trip));const other=mode==='CARGO'?'PASSENGER':'CARGO';add(btn(C()?'Зорчигчийн хүсэлтүүд':'Хүргэлтийн хүсэлтүүд',()=>{mode=other;return go(page,args,false);},'secondary'));
  for(const r of selected)add(reqCard(r,received));if(!selected.length)add(card('Хүсэлт байхгүй','Шинэ хүсэлт энд харагдана.','list'));if(!received)add(link('Давтамжтай захиалга','clock',()=>go('recurring')));
 }else if(page==='request'){
  const rec=!!args.received;const {requests}=await api('/requests?mode='+(rec?'received':'sent'));const r=requests.find(x=>x.id===args.id);if(!r)throw Error('Хүсэлт олдсонгүй.');title(r.kind==='CARGO'?'Хүргэлтийн төлөв':'Захиалгын дэлгэрэнгүй');add(card(route(r),date(r)+' · '+amount(r),'route'),card(S(r.status),rec?r.requester_name:r.driver_name,'check'));if(r.note)add(card('Нэмэлт мэдээлэл',r.note,'list'));if(r.recipient)add(card('Хүлээн авагчийн утас',r.recipient,'user'));
  if(r.kind==='CARGO'&&['CONFIRMED','PICKED_UP','IN_TRANSIT','ARRIVED','DELIVERED'].includes(r.status)){const seq=['CONFIRMED','PICKED_UP','IN_TRANSIT','ARRIVED','DELIVERED'];const p=panel();seq.forEach((s,i)=>p.append(node('div',(i<=seq.indexOf(r.status)?'✓ ':'○ ')+S(s),'step'+(i<=seq.indexOf(r.status)?' done':''))));add(p);}
  if(rec&&r.status==='PENDING')add(btn('Хүлээн авах',()=>act(r,'accept',rec),'primary approve'),btn('Татгалзах',()=>act(r,'reject',rec),'danger'));
  if(rec&&r.status==='CANCEL_REQUESTED')add(btn('Цуцлалтыг зөвшөөрөх',()=>act(r,'accept_cancel',rec)),btn('Цуцлалтыг татгалзах',()=>act(r,'reject_cancel',rec),'danger'));
  if(!rec&&['PENDING','CONFIRMED'].includes(r.status))add(btn('Цуцлах хүсэлт',()=>confirm('Хүсэлтийг цуцлах уу?')&&act(r,'cancel',rec),'danger'));
  if(rec&&r.kind==='CARGO'&&r.status==='CONFIRMED')add(btn('Ачаа хүлээн авах',()=>act(r,'pickup',rec)));
  if(rec&&r.kind==='CARGO'&&r.status==='ARRIVED'){const f=form('Кодоор баталгаажуулах',d=>act(r,'deliver',rec,d));field(f,'code','Хүлээн авагчийн 6 оронтой код','text','',{maxLength:6});f.finish();}
  if(!rec&&r.tracking){const share=window.location.origin+'/#track='+r.tracking;const a=node('a','Хүлээн авагчид дамжуулах холбоос');a.href=share;const box=panel(a,node('p',share,'hint'));box.style.overflowWrap='anywhere';add(box);}
  if(!rec&&r.code){add(card('Хүлээн авах код: '+r.code,'Кодыг зөвхөн хүлээн авагчдаа дамжуулна уу.','check'));if(r.status==='ARRIVED')add(btn('Шинэ код үүсгэх',()=>act(r,'reset_code',rec),'secondary'));}
  if(!rec&&['COMPLETED','DELIVERED'].includes(r.status)&&!r.rating){const f=form('Үнэлгээ өгөх',d=>act(r,'rate',rec,{rating:Number(d.rating)}));field(f,'rating','Жолоочийн үнэлгээ','select','5',{choices:[1,2,3,4,5].map(i=>[String(i),'★'.repeat(i)])});f.finish();}else if(r.rating)add(card('Үнэлгээ','★'.repeat(r.rating),'check'));
  if(rec)add(link('Аяллын мэдээлэл','car',()=>go('trip',{id:r.trip,own:true})));add(btn('Төлөв шинэчлэх',()=>go('request',args,false),'secondary'));
 }else if(page==='newtrip'){
  const t=args.trip;title(t?'Аялал засах':C()?'Хүргэлт үүсгэх':'Шинэ аялал үүсгэх');const scope=args.scope||t?.scope||'INTERCITY';add(modes(scope,v=>go('newtrip',{...args,scope:v},false)));
  const f=form(t?'Хадгалах':'Аялал үүсгэх',async d=>{const data={...d,scope,seats:Number(d.seats),weight:Number(d.weight)};if(t){await api('/trips/'+t.id+'/action',{action:'edit',...data});await go('trip',{id:t.id,own:true});}else{const r=await api('/trips',data);await go('trip',{id:r.id,own:true});}});
  field(f,'origin','Суух / авах цэг','text',t?.origin||'');field(f,'destination','Буух / хүргэх цэг','text',t?.destination||'');field(f,'depart','Явах өдөр, цаг','datetime-local',t?.depart||defaultTime());field(f,'seats','Сул суудал','number',t?.seats??(C()?0:3),{min:0,max:20,step:1});field(f,'weight','Ачааны даац (кг)','number',t?.weight??(C()?30:0),{min:0,max:10000,step:'0.001'});field(f,'meeting','Уулзах цэг','text',t?.meeting||'',{required:false});f.finish();
 }else if(page==='mytrips'){
  title('Миний аяллууд');const {trips}=await api('/my-trips');for(const t of trips)add(showTrip(t,()=>go('trip',{id:t.id,own:true})));if(!trips.length)add(card('Аялал байхгүй','Шинэ аялал үүсгээрэй.','car'));add(btn('Шинэ аялал',()=>go('newtrip')));
 }else if(page==='profile'){
  title('Профайл');add(card(me.name,me.phone,'user'),link('Миний мэдээлэл','user',()=>go('personal')),link(me.driver?'Жолоочийн мэдээлэл':'Жолоочоор бүртгүүлэх','car',()=>go('driver')),link('Мэдэгдэл','bell',()=>go('notifications')),link('Аяллын / хүргэлтийн түүх','list',()=>go(driver?'mytrips':'orders')),link(driver?'Зорчигч болох':'Жолоочийн горимд шилжих','route',()=>driver?switching(false,mode):me.driver?switching(true,mode):go('driver')),btn('Гарах',async()=>{await api('/logout',{});me=null;history=[];driver=false;await go('home',{},false);},'danger'));
 }else if(page==='personal'){
  title('Хувийн мэдээлэл');const f=form('Хадгалах',async d=>{me=(await api('/profile',d)).user;await go('profile');});field(f,'name','Нэр','text',me.name);add(card('Утасны дугаар',me.phone,'user'));f.finish();
 }else if(page==='driver'){
  title('Жолоочийн бүртгэл');add(node('p','Туршилтын хувилбар — тээврийн хэрэгслийн мэдээллээ бүртгэнэ. Албан ёсны үнэмлэх шалгалт хийгдэхгүй.','hint'));const f=form('Бүртгүүлэх',async d=>{me=(await api('/driver',d)).user;await switching(true,mode);});field(f,'vehicle','Машин','text',me.vehicle||'');field(f,'plate','Улсын дугаар','text',me.plate||'');f.finish();
 }else if(page==='notifications'){
  title('Мэдэгдэл');const {notifications}=await api('/notifications');for(const n of notifications)add(card((n.seen?'':'● ')+n.message,n.created,'bell'));if(!notifications.length)add(card('Мэдэгдэл байхгүй','','bell'));add(btn('Уншсан болгох',async()=>{await api('/notifications/read',{});await go('notifications',{},false);},'secondary'));
 }else if(page==='recurring'){
  title('Давтамжтай захиалга');add(node('p','Чиглэл, цагийг хадгална. Автоматаар суудал нөөцлөхгүй.','hint'));const {recurring}=await api('/recurring');for(const r of recurring.filter(r=>r.kind===mode))add(panel(node('strong',r.name),node('p',route(r)+' · '+r.schedule+' · '+amount(r),'hint'),btn(r.active?'Идэвхгүй болгох':'Идэвхжүүлэх',async()=>{await api('/recurring/'+r.id+'/toggle',{});await go('recurring',{},false);},'secondary')));add(btn('Шинээр нэмэх',()=>go('newrecurring')));
 }else if(page==='newrecurring'){
  title('Давтамж нэмэх');const f=form('Хадгалах',async d=>{await api('/recurring',{...d,kind:mode,quantity:Number(d.quantity)});await go('recurring');});field(f,'name','Нэр');field(f,'origin','Суух / авах цэг');field(f,'destination','Буух / хүргэх цэг');field(f,'quantity',C()?'Жин (кг)':'Зорчигчдын тоо','number',1,{min:C()?0.001:1,step:C()?'0.001':'1'});field(f,'schedule','Давтамж ба цаг','text','',{placeholder:'Даваа–Баасан 08:00'});f.finish();
 }
}
safe(async()=>{me=(await api('/me')).user;const track=new URLSearchParams(window.location.hash.slice(1)).get('track');if(track){page='tracking';args={token:track};}await render();});
