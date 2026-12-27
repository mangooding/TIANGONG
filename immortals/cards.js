// The scene index stays the source of truth for gate names and playback times.
(() => {
  "use strict";
  const sky = $("sky"), library = $("sky-library"), detail = $("sky-detail");
  const search = $("sky-search"), gate = $("sky-gate"), results = $("sky-results");
  const realms = cut.map((_, i) => i).filter(i => cut[i].gate);
  const directions = ["全部", "东方", "南方", "西方", "北方", "离恨天"];
  const direction = i => Math.ceil(i / 8);
  const atlas = id => "immortals/atlas-" + (1 + Math.floor((id - 1) / 12)) + ".webp";
  const sceneURL = i => online ? "preview/" + pad(i + 1) + ".webp" : "art/" + pad(i + 1) + ".png";
  const roles = {emperor:"天帝", master:"宫主", guest:"驻仙"};
  const gods = residents.map(([i, name, token, story, aliases], n) =>
    ({id:n+1, i, name, token, story, aliases, role:n===32 ? "master" : "guest"}));
  emperors.forEach(([name, token, story, aliases], n) => {
    gods.push({id:n+41, i:n+1, name, token, story, aliases, role:"emperor"});
  });
  gods.sort((a,b) => a.i-b.i || Number(a.role==="guest")-Number(b.role==="guest"));
  // Album order follows the journey, independently of the source sprite number.
  gods.forEach((g,j)=>g.number=j+1);
  const byId = id => gods.find(g => g.id===id);
  let zone = 0, filtered = [], current = null, fromFilm = false, scroll = 0, previousFocus;
  const el = (tag, cls, label) => {
    const node=document.createElement(tag);
    if(cls)node.className=cls;
    if(label)node.textContent=label;
    return node;
  };
  function panel(g, caption) {
    const frame = el("span","sky-panel");
    const tile = (g.id-1)%12, x = tile%4, y = Math.floor(tile/4);
    const art = el("img");
    art.alt = "";
    art.style.cssText = "--x:"+x+";--y:"+y+";--ox:"+((x+.5)*25)+"%;--oy:"+((y+.5)*100/3)+"%";
    art.loading = caption ? "lazy" : "eager";
    art.src = atlas(g.id);
    frame.append(art,el("span","sky-seal"+(g.role==="guest"?"":" master"),roles[g.role]));
    if(caption){
      const legend = el("span","sky-legend");
      legend.append(el("b","",g.name),el("small","",pad(g.i)+" · "+cut[g.i].gate));
      frame.append(legend);
    }
    return frame;
  }
  function card(g){
    const button = el("button","sky-card");
    button.dataset.id = g.id;
    button.append(panel(g,true));
    button.onclick = () => {
      if(!sky.open) openSky(0,g);
      else showGod(g);
    };
    return button;
  }
  const tabs = directions.map((label,z)=>{
    const b=el("button","",label);
    b.onclick=()=>filterBy(z===5?33:0,z);
    $("sky-directions").append(b);
    return b;
  });
  gate.add(new Option("三十三天 · 全部","0"));
  realms.forEach(i=>gate.add(new Option(pad(i)+" "+cut[i].gate+" · "+cut[i].scene,i)));
  function filterBy(i, z=0){
    zone=i ? direction(i) : z;
    gate.value=String(i);
    search.value="";
    render();
  }
  function render(){
    const i=Number(gate.value);
    const key=search.value.trim().replace(/\s+/g,"");
    tabs.forEach((b,z)=>b.setAttribute("aria-pressed",String(z===zone)));
    filtered=gods.filter(g=>{
      if(i && g.i!==i || zone && direction(g.i)!==zone)return false;
      return !key || [g.name,g.aliases,g.token,roles[g.role],cut[g.i].scene,cut[g.i].gate,pad(g.i)]
        .some(s=>s.includes(key));
    });
    $("sky-count").textContent=filtered.length+" 位";
    $("sky-place").hidden=!i;
    if(i){
      $("sky-place").style.backgroundImage='url("'+sceneURL(i)+'")';
      $("sky-place-name").textContent=pad(i)+" · "+cut[i].gate;
      $("sky-watch").textContent="▶ "+cut[i].scene+"　"+stamp(starts[i]);
    }
    results.classList.toggle("is-gate",Boolean(i));
    results.replaceChildren(...filtered.map(card));
    $("sky-empty").hidden=Boolean(filtered.length);
    sky.scrollTop=0;
  }
  function openSky(i, person){
    fromFilm=!film.paused && !film.ended;
    film.pause();
    current=null;
    library.hidden=false;
    detail.hidden=true;
    filterBy(realms.includes(i)?i:0);
    sky.showModal();
    sky.scrollTop=0;
    if(person)showGod(person);
  }
  function showGod(g){
    if(!current){
      previousFocus=document.activeElement;
      scroll=sky.scrollTop;
    }
    current=g;
    library.hidden=true;
    detail.hidden=false;
    $("sky-count").textContent="神仙卡　"+pad(g.number)+" / "+gods.length;
    $("sky-image").replaceChildren(panel(g,false));
    $("sky-name").textContent=g.name;
    $("sky-home").textContent=pad(g.i)+" · "+cut[g.i].gate+"　›";
    $("sky-token").textContent=roles[g.role]+"　/　信物 · "+g.token;
    $("sky-story").textContent=g.story;
    $("sky-origin").textContent=g.role==="emperor"?"帝名据《度人经》卷一，画像与小传为创作。":
      g.role==="master"?"离恨天与老君见《西游记》第五回，画像与小传为创作。":
      "此处居所、画像与小传取自《天宫》的故事设定。";
    const peers=gods.filter(p=>p.i===g.i && p!==g).map(p=>{
      const b=el("button","",p.name);
      b.onclick=()=>showGod(p);
      return b;
    });
    $("sky-peers").replaceChildren(el("span","","同驻此天"),...peers);
    $("sky-play").textContent="▶ "+cut[g.i].scene+"　"+stamp(starts[g.i]);
    $("sky-save").hidden=!online;
    $("sky-back").focus({preventScroll:true});
    sky.scrollTop=0;
  }
  function back(home=false){
    const i=current.i;
    current=null;
    library.hidden=false;
    detail.hidden=true;
    if(home) filterBy(i);
    else {
      $("sky-count").textContent=filtered.length+" 位";
      sky.scrollTop=scroll;
    }
    const target=home ? gate : previousFocus;
    if(target?.isConnected)target.focus({preventScroll:true});
  }
  function move(step){
    if(current){
      const group=filtered.includes(current)&&filtered.length>1 ? filtered : gods;
      showGod(group[(group.indexOf(current)+step+group.length)%group.length]);
    }else{
      const i=Number(gate.value);
      const start=i || (step>0?0:1);
      filterBy((start-1+step+realms.length)%realms.length+1);
    }
  }
  function watch(i){
    fromFilm=false;
    sky.close();
    if(book.open){resume=false;book.close()}
    jump(i);
    film.scrollIntoView({block:"center"});
  }
  sky.addEventListener("keydown",e=>{
    if(e.target.matches("input,select")||e.altKey||e.ctrlKey||e.metaKey)return;
    if(e.key==="ArrowRight"||e.key==="ArrowLeft"){
      e.preventDefault();
      move(e.key==="ArrowRight"?1:-1);
    }
  });
  sky.oncancel=e=>{if(current){e.preventDefault();back()}};
  sky.onclose=()=>{if(fromFilm)play();fromFilm=false};
  $("sky-close").onclick=()=>sky.close();
  $("sky-now").onclick=()=>openSky(at);
  $("sky-scene").onclick=()=>openSky(selected);
  $("sky-all").onclick=()=>openSky(0);
  $("sky-back").onclick=()=>back();
  $("sky-home").onclick=()=>back(true);
  $("sky-play").onclick=()=>watch(current.i);
  $("sky-watch").onclick=()=>watch(Number(gate.value));
  $("sky-reset").onclick=()=>filterBy(0);
  $("sky-prev").onclick=$("sky-earlier").onclick=()=>move(-1);
  $("sky-next").onclick=$("sky-later").onclick=()=>move(1);
  gate.onchange=()=>filterBy(Number(gate.value));
  search.oninput=()=>{
    // Search the whole register even when opened from a single shot.
    if(search.value.trim()){zone=0;gate.value="0"}
    render();
  };
  $("sky-featured").replaceChildren(...[34,6,12,20,25,33].map(id=>card(byId(id))));
  for(const b of $("sky-featured").children)b.setAttribute("aria-haspopup","dialog");
  function openRegister(){
    if(location.hash==="#immortals"&&!sky.open)openSky(0);
  }
  window.addEventListener("hashchange",openRegister);
  openRegister();

  // Lay out a standalone souvenir card from the identical atlas tile and text.
  $("sky-save").onclick=async()=>{
    const g=current, button=$("sky-save"), img=$("sky-image").querySelector("img");
    button.disabled=true;
    button.textContent="生成中…";
    try{
      await img.decode();
      const canvas=document.createElement("canvas");
      canvas.width=900;canvas.height=1500;
      const ctx=canvas.getContext("2d");
      const x=(g.id-1)%4,y=Math.floor((g.id-1)%12/4);
      const w=img.naturalWidth/4,h=img.naturalHeight/3;
      ctx.fillStyle="#0c1b21";ctx.fillRect(0,0,900,1500);
      ctx.drawImage(img,(x+.012)*w,(y+.012)*h,w*.976,h*.976,0,0,900,1200);
      const shade=ctx.createLinearGradient(0,745,0,1199);
      shade.addColorStop(0,"#0c1b2100");shade.addColorStop(.82,"#0c1b21f2");shade.addColorStop(1,"#0c1b21");
      ctx.fillStyle=shade;ctx.fillRect(0,745,900,455);
      ctx.strokeStyle="#edd196";ctx.lineWidth=2;ctx.strokeRect(22,22,856,1456);
      ctx.strokeRect(30,30,840,1440);
      ctx.textAlign="center";
      const line=(text,y,size,color="#f4dfb6")=>{
        ctx.fillStyle=color;ctx.font=size+"px "+getComputedStyle(document.documentElement).getPropertyValue("--serif");
        ctx.fillText(text,450,y,760);
      };
      line(g.name,1030,82,"#fff4d7");
      line(roles[g.role]+"　·　"+cut[g.i].gate+"　/　"+cut[g.i].scene,1100,34);
      line("信物　"+g.token,1165,30);
      const words=Array.from(g.story);
      const rows=Math.ceil(words.length/23);
      for(let i=0;i<rows;i++){
        let n=Math.ceil(words.length/(rows-i));
        if("。，！？、」".includes(words[n]))n++;
        line(words.splice(0,n).join(""),1236+i*48,31,"#e6e2d6");
      }
      line("天宫 · 三十三天　　　神仙录　"+pad(g.number)+" / "+gods.length,1423,26);
      const blob=await new Promise(resolve=>canvas.toBlob(resolve));
      const a=document.createElement("a");
      a.href=URL.createObjectURL(blob);
      a.download="天宫-"+pad(g.number)+"-"+g.name+".png";
      a.click();
      setTimeout(()=>URL.revokeObjectURL(a.href),30000);
      button.textContent="保存神仙卡";
    }catch{
      button.textContent="保存失败，重试";
    }finally{button.disabled=false}
  };
})();
