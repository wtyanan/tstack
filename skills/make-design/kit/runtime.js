/* make-design runtime. Inline this inside <script> at the end of the body.
   Optional config, set before this script:
     window.MAKE_DESIGN = {
       tabs: [["home","Home","i-people"],["settings","Settings","i-gear"]], // [id, label, sprite symbol id]
       time: "9:41",
       neutrals: [["ink","#17181A","#F4F4F1","Text"], ...],               // [token, light, dark, role] -> #neutral-grid
       types: [["display","SF 34 Bold","sans",34,700,"Settings","Large titles"], ...] // -> #type-scale
     };
   What it does:
   1. Adds a status bar, Dynamic Island and home indicator to every .phone .scr
      (data-status="photo" = light text over imagery, "none" = no status bar).
   2. Fills every .tabbar[data-tab="<id>"] with the configured tabs, <id> selected.
   3. Clones the full mockup #s-<ref> .phone into every .thumb[data-ref="<ref>"]
      (UX-flow storyboard, permission cards, header strip). Pins and ids are stripped.
   4. Renders neutral swatches and the type scale when their containers exist.
   5. Wires the .mode-switch buttons (light/dark mockups) and remembers the choice. */
(function(){
  var C=window.MAKE_DESIGN||{};
  function lum(h){var c=[1,3,5].map(function(i){var v=parseInt(h.substr(i,2),16)/255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]}
  function txt(h){return lum(h)>.35?"#17181A":"#FFFFFF"}

  var g=document.getElementById("neutral-grid");
  if(g&&C.neutrals)C.neutrals.forEach(function(n){
    var d=document.createElement("div");d.className="swatch";
    d.innerHTML='<div class="chips"><div style="background:'+n[1]+';color:'+txt(n[1])+'">'+n[1]+'</div><div style="background:'+n[2]+';color:'+txt(n[2])+'">'+n[2]+'</div></div><div class="info"><b>'+n[0]+'</b><span class="muted">'+n[3]+'</span></div>';
    g.appendChild(d);
  });
  var ts=document.getElementById("type-scale");
  if(ts&&C.types)C.types.forEach(function(t){
    var d=document.createElement("div");d.className="type-row";
    d.innerHTML='<div><div style="font:600 14px var(--sans)">'+t[0]+'</div><div class="k">'+t[1]+'</div><div class="muted" style="font-size:12px">'+t[6]+'</div></div><div style="font:'+t[4]+' '+t[3]+'px/1.2 var(--'+t[2]+')">'+t[5]+'</div>';
    ts.appendChild(d);
  });

  document.querySelectorAll(".phone .scr").forEach(function(scr){
    var mode=scr.getAttribute("data-status");
    if(mode!=="none"){
      var st=document.createElement("div");st.className="status"+(mode==="photo"?" on-photo":"");st.setAttribute("aria-hidden","true");
      st.innerHTML='<span>'+(C.time||"9:41")+'</span><span class="ic"><i style="width:3px;height:5px"></i><i style="width:3px;height:7px"></i><i style="width:3px;height:9px"></i><i style="width:20px;height:9px;border-radius:3px"></i></span>';
      scr.insertBefore(st,scr.firstChild);
      if(mode!=="photo"&&getComputedStyle(scr).justifyContent==="center"){st.style.position="absolute";st.style.left="0";st.style.right="0";st.style.top="0"}
      var isl=document.createElement("div");isl.className="island";scr.appendChild(isl);
    }
    var hb=document.createElement("div");hb.className="homebar";scr.appendChild(hb);
  });

  var TABS=C.tabs||[];
  document.querySelectorAll(".tabbar[data-tab]").forEach(function(bar){
    var on=bar.getAttribute("data-tab");
    bar.innerHTML=TABS.map(function(t){return '<span class="tb'+(t[0]===on?' on':'')+'"><svg><use href="#'+t[2]+'"/></svg>'+t[1]+'</span>'}).join("");
  });

  document.querySelectorAll(".thumb[data-ref]").forEach(function(t){
    var ref=t.getAttribute("data-ref"),src=document.querySelector("#s-"+ref+" .phone");
    if(!src){console.warn("make-design: no mockup #s-"+ref);return}
    var c=src.cloneNode(true);
    c.querySelectorAll(".pin,[id]").forEach(function(n){if(n.classList.contains("pin"))n.remove();else n.removeAttribute("id")});
    c.setAttribute("aria-hidden","true");
    t.appendChild(c);
  });

  var btns=document.querySelectorAll(".mode-switch button");
  function setMode(m){
    document.body.classList.toggle("mocks-dark",m==="dark");
    btns.forEach(function(b){b.setAttribute("aria-pressed",String(b.dataset.mode===m))});
    try{localStorage.setItem("make-design-mocks",m)}catch(e){}
  }
  btns.forEach(function(b){b.addEventListener("click",function(){setMode(b.dataset.mode)})});
  try{var s=localStorage.getItem("make-design-mocks");if(s)setMode(s)}catch(e){}
})();
