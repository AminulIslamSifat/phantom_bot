"use strict";
/* RUET Cover Page Studio — frontend.
   Rendering happens on the server (POST /api/preview, /api/download/*);
   this file only holds form state. State autosaves to localStorage and
   can be shared as a #c= link. Nothing is stored server-side. */

var SUBJECTS = [];  /* loaded from Phantom Bot: cover/api/data */
var FILTERS = [
 {id:"all",label:"All"},{id:"favourites",label:"★ Favourites"},{id:"gate",label:"Gate"},
 {id:"minimal",label:"Minimal"},{id:"floral",label:"Floral / Sakura"},
 {id:"dark",label:"Dark"},{id:"formal",label:"Formal"}
];
var PINNED = ["v50","v44"];
var MONTHS = ["January","February","March","April","May","June","July","August",
              "September","October","November","December"];
var STORE_KEY = "ruet-cover-v1";

function todayISO(){
  var d = new Date();
  function p(n){ return (n<10?"0":"")+n; }
  return d.getFullYear()+"-"+p(d.getMonth()+1)+"-"+p(d.getDate());
}
function defaultState(){
  return {
    designId:"v50", lastDownloadedId:"", downloadedIds:[], coverType:"lab", number:"", numberLabel:"experiment",
    expDate:"", subDate:todayISO(), subjectCode:null, customMode:false,
    titleDirty:false, carried:[], teacherChoices:{}, favourites:{},
    galleryFilter:"all", galleryQuery:"", showAll:false,
    fields:{
      title_lines:[], course_code:"", course_name:"",
      submitted_by_label:"SUBMITTED BY", submitted_by:"",
      submitted_by_details:["Roll: ","Section: ","Session: "],
      submitted_to_label:"SUBMITTED TO", submitted_to:"",
      submitted_to_details:[],
      university_lines:["Rajshahi University of","Engineering & Technology"],
      department:"Department of Computer Science & Engineering",
      motto:"Heaven’s Light is Our Guide"
    }
  };
}
var state = defaultState();
var designs = [], teachers = [];

/* ---------- persistence + share links ---------- */
function persistable(forShare){
  var copy = JSON.parse(JSON.stringify(state));
  delete copy.galleryQuery; delete copy.showAll; delete copy.carried;
  if(forShare){ delete copy.downloadedIds; delete copy.favourites;
    delete copy.lastDownloadedId; }
  return copy;
}
var saveTimer = null;
function save(){
  clearTimeout(saveTimer);
  saveTimer = setTimeout(function(){
    try{ localStorage.setItem(STORE_KEY, JSON.stringify(persistable())); }catch(e){}
  }, 250);
}
function mergeState(saved){
  if(!saved || typeof saved !== "object") return;
  var fresh = defaultState();
  Object.keys(fresh).forEach(function(k){
    if(k === "fields") return;
    if(saved[k] !== undefined) state[k] = saved[k];
  });
  if(!Array.isArray(state.downloadedIds)) state.downloadedIds = [];
  if(state.lastDownloadedId &&
     state.downloadedIds.indexOf(state.lastDownloadedId)<0)
    state.downloadedIds.unshift(state.lastDownloadedId);
  if(saved.fields) Object.keys(fresh.fields).forEach(function(k){
    if(saved.fields[k] !== undefined) state.fields[k] = saved.fields[k];
  });
}
function restore(){
  var shared = null;
  if(location.hash.indexOf("#c=") === 0){
    try{
      var b64 = location.hash.slice(3).replace(/-/g,"+").replace(/_/g,"/");
      shared = JSON.parse(decodeURIComponent(escape(atob(b64))));
    }catch(e){ shared = null; }
  }
  if(shared){ mergeState(shared); return "shared"; }
  try{
    var raw = localStorage.getItem(STORE_KEY);
    if(raw){ mergeState(JSON.parse(raw)); return "saved"; }
  }catch(e){}
  return "fresh";
}

/* ---------- helpers ---------- */
function $(id){return document.getElementById(id)}
function normCode(c){return String(c||"").toUpperCase().replace(/[^A-Z0-9]/g,"")}
function normText(t){return String(t||"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim()}
function normTeacher(n){return normText(n).replace(/^(prof |dr )+/g,"")}
function currentSubject(){
  if(state.customMode || !state.subjectCode) return null;
  for(var i=0;i<SUBJECTS.length;i++)
    if(normCode(SUBJECTS[i].code)===normCode(state.subjectCode)) return SUBJECTS[i];
  return null;
}
function designById(id){
  for(var i=0;i<designs.length;i++) if(designs[i].id===id) return designs[i];
  return null;
}
function humanName(name){
  var cleaned = String(name||"").replace(/\s*\(html port\)\s*/i,"")
    .split(/\s+[—–-]\s+|:\s+|,\s+|\s+\(/)[0].trim();
  var base = cleaned.length>=3 ? cleaned : String(name||"").trim();
  return base.charAt(0).toUpperCase()+base.slice(1);
}
function shortTitle(title){
  return title.replace(/, Microcontrollers and Assembly Language/i," & Assembly")
    .replace(/Partial Differential Equation/i,"PDE").replace(/ and /gi," & ");
}
function displayDate(iso){
  if(!iso) return "";
  var p = iso.split("-"); if(p.length!==3) return iso;
  return Number(p[2])+" "+MONTHS[Number(p[1])-1]+" "+p[0];
}
function labNumberLabel(){ return state.numberLabel==="lab" ? "Lab No." : "Experiment No."; }
function eyebrow(){
  var base = state.coverType==="lab" ? "LAB REPORT" : "ASSIGNMENT";
  var n = state.number.trim();
  if(!n) return base;
  return state.coverType==="lab"
    ? base+" — "+labNumberLabel().toUpperCase()+" "+n
    : base+" — "+n;
}
function dateLine(){
  var exp = displayDate(state.expDate), sub = displayDate(state.subDate);
  if(state.coverType==="lab" && exp && sub)
    return "Date of Experiment: "+exp+"  ·  Date of Submission: "+sub;
  if(state.coverType==="lab" && exp) return "Date of Experiment: "+exp;
  if(sub) return "Date of Submission: "+sub;
  return "";
}
function cleanLines(lines){
  return (lines||[]).map(function(s){return String(s).trim()}).filter(Boolean);
}
function coverFields(){
  var f = state.fields;
  var title = cleanLines(f.title_lines);
  return {
    eyebrow: eyebrow(),
    title_lines: title.length ? title : [""],
    course_code: f.course_code.trim(), course_name: f.course_name.trim(),
    submitted_by_label: f.submitted_by_label, submitted_by: f.submitted_by.trim(),
    submitted_by_details: cleanLines(f.submitted_by_details),
    submitted_to_label: f.submitted_to_label, submitted_to: f.submitted_to.trim(),
    submitted_to_details: cleanLines(f.submitted_to_details),
    university_lines: cleanLines(f.university_lines),
    department: f.department.trim(), motto: f.motto.trim(), date: dateLine()
  };
}
/* Preview fills blanks with sample text so a design can be judged
   before the form is complete. Downloads never use sample text. */
function previewFields(){
  var f = coverFields(), sample = false;
  function fill(key, val){ if(!f[key]){ f[key] = val; sample = true; } }
  if(!cleanLines(f.title_lines).length){
    f.title_lines = [state.coverType==="lab" ? "Your Experiment Title" : "Your Assignment Title"];
    sample = true;
  }
  fill("course_code","CSE 2206");
  fill("course_name","Microprocessors and Assembly Language Sessional");
  fill("submitted_by","Your Name");
  fill("submitted_to","Teacher Name");
  var detailsBlank = !f.submitted_by_details.length ||
    f.submitted_by_details.every(function(x){return /^(roll|section|session|group):\s*$/i.test(x)});
  if(detailsBlank){
    f.submitted_by_details = ["Roll: 0000000","Section: C","Session: 2024–2025"]; sample = true;
  }
  if(!f.submitted_to_details.length){
    f.submitted_to_details = ["Assistant Professor","Department of CSE, RUET"]; sample = true;
  }
  if(!f.date){ f.date = "Date of Submission: "+displayDate(todayISO()); sample = true; }
  return {fields:f, sample:sample};
}
var toastTimer = null;
function toast(msg){
  var t = $("toast"); t.textContent = msg; t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(function(){t.hidden = true}, 3200);
}

/* ---------- warnings / readiness ---------- */
function assess(){
  var f = state.fields, subj = currentSubject();
  var title = cleanLines(f.title_lines).join(" ");
  var missing = [];
  if(!title) missing.push({label:"a title", focus:"title"});
  if(!f.course_code.trim()) missing.push({label:"a course code", focus:"custom-code"});
  if(!f.course_name.trim()) missing.push({label:"a course name", focus:"custom-title"});
  if(!f.submitted_to.trim()) missing.push({label:"a teacher", focus:"teacher-name"});
  if(!f.submitted_by.trim()) missing.push({label:"your name", focus:"student-name"});
  var warnings = [];
  if(state.carried.indexOf("title")>=0 && title)
    warnings.push("Title carried over from the previous subject — check it fits "+
      (subj ? subj.code : "this subject"));
  else if(title && f.course_name.trim() && normText(title)===normText(f.course_name))
    warnings.push("Title is just the course name — replace it with your "+
      (state.coverType==="lab" ? "experiment" : "assignment")+" title");
  if(subj && f.submitted_to.trim() && !subj.teachers.some(function(t){
       return normTeacher(t.name)===normTeacher(f.submitted_to)}))
    warnings.push("Teacher "+f.submitted_to.trim()+" isn’t listed for "+subj.code+
      " — manual override");
  if(!state.number.trim())
    warnings.push(state.coverType==="lab" ? "No "+labNumberLabel().toLowerCase()
                                          : "No assignment number");
  else if(state.carried.indexOf("number")>=0)
    warnings.push((state.coverType==="lab"?labNumberLabel():"Assignment number")+
      " carried over from the previous subject");
  if(state.coverType==="lab" && !state.expDate) warnings.push("No experiment date");
  if(!state.subDate) warnings.push("No submission date");
  else if(state.carried.indexOf("dates")>=0)
    warnings.push("Dates carried over from the previous subject");
  var detailsBlank = f.submitted_by_details.every(function(s){
    return /^(roll|section|session):\s*$/i.test(String(s).trim())});
  if(f.submitted_by.trim() && detailsBlank)
    warnings.push("Roll / section / session still blank");
  return {missing:missing, warnings:warnings, title:title};
}

/* ---------- preview (server render, atomic swap, stale-safe) ---------- */
var renderTimer = null, previewUrl = null, renderSeq = 0, aborter = null;
function scheduleRender(delay){
  clearTimeout(renderTimer);
  renderTimer = setTimeout(doRender, delay==null ? 350 : delay);
}
function doRender(){
  var seq = ++renderSeq;
  if(aborter) aborter.abort();
  aborter = ("AbortController" in window) ? new AbortController() : null;
  var pv = previewFields();
  $("preview-loading").hidden = false;
  fetch("cover/api/preview", {
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({designId:state.designId, bw:$("bw-toggle").checked, fields:pv.fields}),
    signal: aborter ? aborter.signal : undefined
  }).then(function(r){
    if(!r.ok) throw new Error("preview "+r.status);
    return r.blob();
  }).then(function(blob){
    if(seq !== renderSeq) return;            /* a newer render won */
    var url = URL.createObjectURL(blob);
    var img = new Image();
    img.onload = function(){
      if(seq !== renderSeq){ URL.revokeObjectURL(url); return; }
      $("preview-img").src = url;
      $("mini-img").src = url;
      $("modal-img").src = url;
      $("preview-tag").hidden = !pv.sample;
      $("preview-tag").textContent = "Sample text";
      $("preview-loading").hidden = true;
      if(previewUrl) URL.revokeObjectURL(previewUrl);
      previewUrl = url;
    };
    img.onerror = function(){ $("preview-loading").hidden = true; };
    img.src = url;
  }).catch(function(err){
    if(err && err.name === "AbortError") return;
    if(seq !== renderSeq) return;
    $("preview-loading").hidden = true;
    toast("Preview failed — check your connection");
  });
}

/* ---------- download ---------- */
var downloading = false;
function download(fmt){
  var a = assess();
  if(a.missing.length){
    var first = a.missing[0];
    toast("Add "+a.missing.map(function(m){return m.label}).join(", ")+" first");
    var el = $(first.focus);
    if(el){
      if(first.focus.indexOf("custom-")===0 && !state.customMode){
        state.customMode = true; $("custom-box").hidden = false; buildSubjects();
      }
      el.scrollIntoView({behavior:"smooth", block:"center"});
      el.classList.add("invalid");
      setTimeout(function(){ el.focus(); el.classList.remove("invalid"); }, 450);
    }
    return;
  }
  if(downloading) return;
  downloading = true; refreshStatus();
  fetch("cover/api/download/"+fmt, {
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({designId:state.designId, coverType:state.coverType,
                         number:state.number, bw:$("bw-toggle").checked,
                         fields:coverFields()})
  }).then(function(r){
    if(!r.ok) throw new Error("download "+r.status);
    var name = "cover."+fmt;
    var cd = r.headers.get("Content-Disposition") || "";
    var m = cd.match(/filename="?([^";]+)"?/);
    if(m) name = m[1];
    return r.blob().then(function(blob){ return {blob:blob, name:name}; });
  }).then(function(res){
    var url = URL.createObjectURL(res.blob);
    var link = document.createElement("a");
    link.href = url; link.download = res.name;
    document.body.appendChild(link); link.click(); link.remove();
    setTimeout(function(){URL.revokeObjectURL(url)}, 4000);
    toast(fmt.toUpperCase()+" downloaded — "+res.name);
    if(fmt==="pdf"){
      state.downloadedIds = [state.designId].concat(
        state.downloadedIds.filter(function(id){return id!==state.designId})).slice(0,6);
      state.lastDownloadedId = state.designId;
      buildGallery(); save();
    }
    recordLastCover();
  }).catch(function(){
    toast("Download failed — try again");
  }).then(function(){
    downloading = false; refreshStatus();
  });
}

/* ---------- status / summaries ---------- */
function refreshStatus(){
  var a = assess(), f = state.fields, subj = currentSubject();
  var d = designById(state.designId);
  var designLabel = d ? humanName(d.name)+" · "+d.id : state.designId;
  $("sum1").textContent = state.customMode ? "Custom subject"
    : subj ? subj.code+" · "+(state.coverType==="lab"?"Lab Report":"Assignment")
    : "None picked yet";
  $("sum2").textContent = f.submitted_to.trim() || "Not set";
  $("sum2").className = "summary" +
    (a.warnings.some(function(w){return w.indexOf("isn’t listed")>=0}) ? " warn" : "");
  $("sum3").textContent = !a.title ? "No title yet"
    : (state.coverType==="lab"
        ? (state.number.trim() ? labNumberLabel()+" "+state.number.trim() : "Lab Report")
        : "Assignment"+(state.number.trim() ? " "+state.number.trim() : ""))+
      (state.subDate?" · "+displayDate(state.subDate):"");
  $("sum4").textContent = designLabel;
  $("sum5").textContent = designLabel;
  $("bb-title").textContent = designLabel;
  $("modal-title").textContent = designLabel;
  $("number-hint").textContent = state.coverType==="lab"
    ? "Printed as “LAB REPORT — "+labNumberLabel().toUpperCase()+" "+
      (state.number.trim()||"1")+"”."
    : "Printed as “ASSIGNMENT"+(state.number.trim()?" — "+state.number.trim():"")+"”.";

  var msg, cls;
  if(downloading){ msg = "Rendering your cover…"; cls = ""; }
  else if(a.missing.length){
    var labels = a.missing.map(function(m){return m.label});
    msg = "Add "+labels.join(", ").replace(/, ([^,]*)$/," and $1")+" to download.";
    cls = "warn";
  }
  else if(a.warnings.length){
    msg = a.warnings.length+" thing"+(a.warnings.length===1?"":"s")+" to check below.";
    cls = "warn";
  }
  else { msg = "No warnings — looks ready to print."; cls = "ok"; }
  var line = $("status-line");
  line.textContent = msg; line.className = "status-line "+cls;
  var bb = $("bb-status");
  bb.textContent = msg; bb.className = "s"+(cls==="warn"?" warn":"");

  var started = !!(state.subjectCode || state.customMode || a.title ||
                   f.submitted_by.trim());
  var showWarn = a.warnings.length>0 && started;
  [["warnbox","warn-list"],["modal-warnbox","modal-warn-list"]].forEach(function(pair){
    $(pair[0]).hidden = !showWarn;
    var ul = $(pair[1]); ul.innerHTML = "";
    a.warnings.forEach(function(w){
      var li = document.createElement("li"); li.textContent = w; ul.appendChild(li);
    });
  });
  ["dl-pdf","bb-pdf","modal-pdf"].forEach(function(id){
    $(id).textContent = downloading ? "Rendering…" :
      (id==="bb-pdf" ? "PDF" : "Download PDF");
  });
}
function changed(){
  refreshStatus(); save(); scheduleRender();
}

/* ---------- step 1: subjects ---------- */
function buildSubjects(){
  var box = $("subjects"); box.innerHTML = "";
  SUBJECTS.forEach(function(s){
    var b = document.createElement("button");
    b.type = "button"; b.className = "subject";
    b.setAttribute("aria-pressed", String(!state.customMode && state.subjectCode===s.code));
    b.setAttribute("aria-label","Select subject "+s.code+" "+s.title);
    b.innerHTML = '<span class="code"></span><span class="ttl"></span>';
    b.children[0].textContent = s.code;
    b.children[1].textContent = shortTitle(s.title);
    b.onclick = function(){ selectSubject(s) };
    box.appendChild(b);
  });
  var c = document.createElement("button");
  c.type = "button"; c.className = "subject custom";
  c.setAttribute("aria-pressed", String(state.customMode));
  c.setAttribute("aria-label","Use a custom subject");
  c.innerHTML = '<span class="code">Custom subject</span>'+
    '<span class="ttl">Any other course — type code &amp; title</span>';
  c.onclick = function(){
    state.customMode = true; state.subjectCode = null;
    $("custom-box").hidden = false;
    $("custom-code").value = state.fields.course_code;
    $("custom-title").value = state.fields.course_name;
    buildSubjects(); buildChooser(); changed();
    $("custom-code").focus();
  };
  box.appendChild(c);
}
var TEACHER_KEY = "ruet-cover-teachers-v1";
function savedTeachers(){
  try{ return JSON.parse(localStorage.getItem(TEACHER_KEY) || "{}"); }
  catch(e){ return {}; }
}
function savedTeacherFor(code){
  var all = savedTeachers();
  return (code && (all[normCode(code)] || all[code])) || null;
}
function teacherPatch(t){
  state.fields.submitted_to = t.name;
  state.fields.submitted_to_details =
    [t.designation, "Department of "+t.deptLong+", RUET"];
  syncTeacherInputs();
}
function selectSubject(s){
  var switching = normCode(state.fields.course_code)!==normCode(s.code);
  var title = cleanLines(state.fields.title_lines).join(" ");
  var carried = [];
  if(switching && title) carried.push("title");
  if(switching && state.number.trim()) carried.push("number");
  if(switching && state.expDate) carried.push("dates");
  state.carried = carried;
  state.customMode = false; state.subjectCode = s.code;
  $("custom-box").hidden = true;
  setCoverType(s.type==="sessional" ? "lab" : "assignment", true);
  state.fields.course_code = s.code;
  state.fields.course_name = s.title;
  var remembered = state.teacherChoices[s.code];
  var teacher = s.teachers.filter(function(t){return t.name===remembered})[0] || s.teachers[0];
  var savedT = savedTeacherFor(s.code);
  if(savedT && savedT.name){
    state.fields.submitted_to = savedT.name;
    state.fields.submitted_to_details = savedT.details || [];
    syncTeacherInputs();
    teacher = {name:savedT.name};
  } else if(teacher) teacherPatch(teacher);
  syncMoreInputs();
  buildSubjects(); buildChooser(); buildExpPicker();
  changed();
  if(teacher) toast(s.code+" · "+teacher.name+" auto-filled"+
    (s.teachers.length>1 ? " — pick your teacher in step 2" : ""));
}
function buildExpPicker(){
  var subj = currentSubject(), box = $("exp-picker"), chips = $("exp-chips");
  var exps = (subj && subj.experiments) || [];
  box.hidden = !exps.length;
  chips.innerHTML = "";
  exps.forEach(function(exp){
    var b = document.createElement("button");
    b.type = "button"; b.className = "chip";
    b.textContent = exp.no+". "+exp.title;
    b.setAttribute("aria-label","Use experiment "+exp.no+": "+exp.title);
    b.onclick = function(){
      state.number = exp.no;
      state.fields.title_lines = [exp.title];
      state.titleDirty = true;
      state.carried = [];
      $("number").value = exp.no;
      $("title").value = exp.title;
      changed();
      toast("Experiment "+exp.no+" filled in");
    };
    chips.appendChild(b);
  });
}
function syncTypeSeg(){
  var mode = state.coverType==="assignment" ? "assignment" : state.numberLabel;
  $("type-assignment").setAttribute("aria-pressed", String(mode==="assignment"));
  $("type-lab").setAttribute("aria-pressed", String(mode==="lab"));
  $("type-experiment").setAttribute("aria-pressed", String(mode==="experiment"));
}
function setCoverType(type, silent){
  state.coverType = type;
  syncTypeSeg();
  $("title-label").textContent = type==="lab" ? "Experiment title" : "Assignment title";
  $("title").placeholder = type==="lab"
    ? "e.g. Study of 8086 addressing modes\n(one line per row, as it should print)"
    : "Your assignment title\n(one line per row, as it should print)";
  $("number-label").textContent = type==="lab" ? labNumberLabel() : "Assignment number";
  $("exp-wrap").hidden = type!=="lab";
  if(!silent) changed(); else refreshStatus();
}
function setNumberLabel(label){
  state.numberLabel = label;
  syncTypeSeg();
  if(state.coverType==="lab") $("number-label").textContent = labNumberLabel();
  changed();
}

/* ---------- step 2: teacher ---------- */
function buildChooser(){
  var box = $("teacher-chooser"), subj = currentSubject();
  box.innerHTML = "";
  if(!subj || subj.teachers.length<2){ box.hidden = true; return; }
  box.hidden = false;
  subj.teachers.forEach(function(t){
    var b = document.createElement("button");
    b.type = "button"; b.className = "teacher-opt";
    b.setAttribute("aria-pressed",
      String(normTeacher(state.fields.submitted_to)===normTeacher(t.name)));
    b.setAttribute("aria-label","Select teacher "+t.name);
    b.innerHTML = '<span class="nm"></span><span class="ds"></span>';
    b.children[0].textContent = t.name;
    b.children[1].textContent = t.designation+" · "+t.deptLong;
    b.onclick = function(){
      state.teacherChoices[subj.code] = t.name;
      teacherPatch(t); buildChooser(); changed();
    };
    box.appendChild(b);
  });
}
function syncTeacherInputs(){
  $("teacher-name").value = state.fields.submitted_to;
  $("teacher-details").value = state.fields.submitted_to_details.join("\n");
}
function teacherSearch(q){
  var box = $("teacher-results"), hint = $("teacher-search-hint");
  box.innerHTML = "";
  q = q.trim().toLowerCase();
  if(q.length<2){ hint.hidden = true; return; }
  var results = teachers.filter(function(t){
    return t.name.toLowerCase().indexOf(q)>=0 ||
           t.deptLong.toLowerCase().indexOf(q)>=0 ||
           t.dept.toLowerCase()===q;
  }).sort(function(a,b){
    var as = normTeacher(a.name).indexOf(normText(q))===0 ? 0 : 1;
    var bs = normTeacher(b.name).indexOf(normText(q))===0 ? 0 : 1;
    return as-bs || a.name.localeCompare(b.name);
  }).slice(0,8);
  hint.hidden = results.length>0;
  if(!results.length)
    hint.textContent = teachers.length
      ? "No teacher matches “"+q+"”."
      : "Teacher list still loading…";
  results.forEach(function(t){
    var b = document.createElement("button");
    b.type = "button"; b.className = "result";
    b.setAttribute("aria-label","Use teacher "+t.name+", "+t.post+", "+t.deptLong);
    b.innerHTML = '<span class="nm"></span><br><span class="ds"></span>';
    b.children[0].textContent = t.name;
    b.children[2].textContent = t.post+" · Department of "+t.deptLong;
    b.onclick = function(){
      teacherPatch({name:t.name, designation:t.post, deptLong:t.deptLong});
      $("teacher-search").value = ""; box.innerHTML = ""; hint.hidden = true;
      buildChooser(); changed();
      toast(t.name+" applied");
    };
    box.appendChild(b);
  });
}

/* ---------- step 4: gallery ---------- */
function matchesFilter(d){
  var tags = d.tags.map(function(t){return t.toLowerCase()});
  var name = d.name.toLowerCase();
  switch(state.galleryFilter){
    case "all": return true;
    case "favourites":
      return PINNED.indexOf(d.id)>=0 || !!state.favourites[d.id];
    case "gate": return tags.indexOf("gate")>=0 || tags.indexOf("ruet-gate")>=0 ||
      name.indexOf("gate")>=0;
    case "minimal": return tags.some(function(t){
      return ["minimal","no-cards","rules"].indexOf(t)>=0}) || name.indexOf("minimal")>=0;
    case "floral": return tags.some(function(t){
      return ["floral","sakura","rose"].indexOf(t)>=0});
    case "dark": return tags.some(function(t){
      return ["dark","noir","terminal","blueprint"].indexOf(t)>=0});
    case "formal": return tags.some(function(t){
      return ["formal","classic","elegant"].indexOf(t)>=0});
  }
  return true;
}
function buildChips(){
  var box = $("gallery-chips"); box.innerHTML = "";
  FILTERS.forEach(function(flt){
    var b = document.createElement("button");
    b.type = "button"; b.className = "chip"; b.textContent = flt.label;
    b.setAttribute("aria-pressed", String(state.galleryFilter===flt.id));
    b.setAttribute("aria-label","Filter designs: "+flt.label);
    b.onclick = function(){
      state.galleryFilter = flt.id; state.showAll = false;
      buildChips(); buildGallery(); save();
    };
    box.appendChild(b);
  });
}
function buildGallery(){
  var q = state.galleryQuery.trim().toLowerCase();
  var list = designs.filter(function(d){
    if(!matchesFilter(d)) return false;
    if(!q) return true;
    return d.id.indexOf(q)>=0 || d.name.toLowerCase().indexOf(q)>=0 ||
      d.tags.join(" ").indexOf(q)>=0;
  });
  if(state.galleryFilter==="all" || state.galleryFilter==="favourites"){
    list = list.slice().sort(function(a,b){
      function rank(d){
        var di = state.downloadedIds.indexOf(d.id);
        if(di>=0) return di;
        var p = PINNED.indexOf(d.id);
        if(p>=0) return 10+p;
        if(state.favourites[d.id]) return 20;
        return 30;
      }
      return rank(a)-rank(b);
    });
  }
  var visible;
  if(state.showAll || q || state.galleryFilter!=="all"){
    visible = state.showAll ? list : list.slice(0,6);
  } else {
    /* default rail: first 3 = your last downloaded choices (filled with
       pinned/favourites), next 3 = random picks, stable for this visit */
    var first = list.slice(0,3);
    if(!window.__coverRandomIds){
      var pool = designs.filter(function(d){
        return first.every(function(f){return f.id!==d.id});
      });
      window.__coverRandomIds = [];
      while(window.__coverRandomIds.length<3 && pool.length){
        var pick = pool.splice(Math.floor(Math.random()*pool.length),1)[0];
        window.__coverRandomIds.push(pick.id);
      }
    }
    var randoms = window.__coverRandomIds
      .map(function(id){return designById(id)})
      .filter(function(d){return d && first.every(function(f){return f.id!==d.id})});
    if(randoms.length<3){
      var refill = designs.filter(function(d){
        return first.every(function(f){return f.id!==d.id}) &&
               randoms.every(function(r){return r.id!==d.id});
      });
      while(randoms.length<3 && refill.length){
        var extra = refill.splice(Math.floor(Math.random()*refill.length),1)[0];
        randoms.push(extra); window.__coverRandomIds.push(extra.id);
      }
    }
    visible = first.concat(randoms).slice(0,6);
  }
  var selectedOutside = designs.length && !list.some(function(d){return d.id===state.designId});
  $("gallery-count").textContent = designs.length
    ? visible.length+" of "+list.length+" shown · "+designs.length+
      " total · thumbnails show sample text"+
      (selectedOutside ? " · selected "+state.designId+" is outside this filter" : "")
    : "Loading designs…";
  var box = $("gallery"); box.innerHTML = "";
  if(designs.length && !list.length){
    var p = document.createElement("p");
    p.className = "hint"; p.style.gridColumn = "1 / -1";
    p.textContent = q ? "No designs match “"+state.galleryQuery.trim()+"”."
                      : "No designs in this filter yet — star one with ☆.";
    box.appendChild(p);
  }
  visible.forEach(function(d){
    var card = document.createElement("div");
    card.className = "card"+(d.id===state.designId ? " selected" : "");
    var btn = document.createElement("button");
    btn.type = "button"; btn.style.cssText = "display:block;width:100%;padding:0;text-align:left";
    btn.setAttribute("aria-label","Select design "+d.id+" "+humanName(d.name));
    btn.setAttribute("aria-pressed", String(d.id===state.designId));
    var img = document.createElement("img");
    img.className = "thumb"; img.loading = "lazy"; img.decoding = "async";
    img.src = d.thumb || ("static/cover/thumbs/"+d.id+".jpg");
    img.alt = d.id+" "+humanName(d.name)+" cover design";
    var meta = document.createElement("span"); meta.className = "meta";
    meta.innerHTML = '<span class="id"></span><span class="nm"></span>';
    meta.children[0].textContent = d.id;
    meta.children[1].textContent = humanName(d.name);
    btn.appendChild(img); btn.appendChild(meta);
    btn.onclick = function(){ selectDesign(d.id) };
    var star = document.createElement("button");
    star.type = "button"; star.className = "star";
    var starred = PINNED.indexOf(d.id)>=0 || !!state.favourites[d.id];
    star.textContent = starred ? "★" : "☆";
    star.setAttribute("aria-pressed", String(starred));
    star.setAttribute("aria-label",(starred?"Remove ":"Add ")+d.id+
      (starred?" from":" to")+" favourites");
    star.onclick = function(){
      if(state.favourites[d.id]) delete state.favourites[d.id];
      else state.favourites[d.id] = true;
      buildGallery(); save();
    };
    card.appendChild(btn); card.appendChild(star);
    box.appendChild(card);
  });
  var more = $("gallery-more");
  if(list.length>6){
    more.hidden = false;
    more.textContent = state.showAll ? "Show fewer designs"
      : "Show all "+list.length+" designs";
    more.setAttribute("aria-expanded", String(state.showAll));
  } else more.hidden = true;
}
function selectDesign(id){
  if(id===state.designId) return;
  state.designId = id;
  buildGallery(); refreshStatus(); save();
  scheduleRender(60);
}
function stepDesign(delta){
  if(!designs.length) return;
  var i = designs.findIndex(function(d){return d.id===state.designId});
  var next = designs[(i+delta+designs.length)%designs.length];
  selectDesign(next.id);
  toast(next.id+" · "+humanName(next.name));
}

/* ---------- inputs ---------- */
function syncMoreInputs(){
  var f = state.fields;
  $("m-course-code").value = f.course_code;
  $("m-course-name").value = f.course_name;
  $("m-department").value = f.department;
  $("m-university").value = f.university_lines.join("\n");
  $("m-motto").value = f.motto;
  $("m-by-label").value = f.submitted_by_label;
  $("m-to-label").value = f.submitted_to_label;
}
function syncAllInputs(){
  var f = state.fields;
  $("custom-box").hidden = !state.customMode;
  $("custom-code").value = f.course_code;
  $("custom-title").value = f.course_name;
  syncTeacherInputs();
  $("title").value = f.title_lines.join("\n");
  $("number").value = state.number;
  $("exp-date").value = state.expDate;
  $("sub-date").value = state.subDate;
  $("student-name").value = f.submitted_by;
  $("student-details").value = f.submitted_by_details.join("\n");
  syncMoreInputs();
  setCoverType(state.coverType, true);
  setNumberLabelSilent(state.numberLabel);
}
function setNumberLabelSilent(label){
  state.numberLabel = label;
  syncTypeSeg();
  if(state.coverType==="lab") $("number-label").textContent = labNumberLabel();
}
function bind(){
  $("type-assignment").onclick = function(){ setCoverType("assignment") };
  $("type-lab").onclick = function(){ state.coverType="lab"; setNumberLabel("lab"); setCoverType("lab"); };
  $("type-experiment").onclick = function(){ state.coverType="lab"; setNumberLabel("experiment"); setCoverType("lab"); };
  $("custom-code").addEventListener("input", function(e){
    state.fields.course_code = e.target.value; syncMoreInputs(); changed();
  });
  $("custom-code").addEventListener("change", function(e){
    var savedT = savedTeacherFor(e.target.value);
    if(savedT && savedT.name){
      state.fields.submitted_to = savedT.name;
      state.fields.submitted_to_details = savedT.details || [];
      syncTeacherInputs(); changed();
      toast(savedT.name+" filled in for "+e.target.value.trim());
    }
  });
  $("custom-title").addEventListener("input", function(e){
    state.fields.course_name = e.target.value; syncMoreInputs(); changed();
  });
  $("teacher-search").addEventListener("input", function(e){
    teacherSearch(e.target.value);
  });
  $("teacher-name").addEventListener("input", function(e){
    state.fields.submitted_to = e.target.value; buildChooser(); changed();
  });
  $("teacher-details").addEventListener("input", function(e){
    state.fields.submitted_to_details = e.target.value.split("\n"); changed();
  });
  $("teacher-save").onclick = function(){
    var code = normCode(state.customMode ? state.fields.course_code : state.subjectCode);
    var name = state.fields.submitted_to.trim();
    if(!code){ toast("Pick a subject first"); return; }
    if(!name){ toast("Add a teacher name first"); $("teacher-name").focus(); return; }
    var all = savedTeachers();
    all[code] = {name:name, details:state.fields.submitted_to_details.slice()};
    try{ localStorage.setItem(TEACHER_KEY, JSON.stringify(all)); }catch(e){}
    state.teacherChoices[code] = name;
    save();
    toast(name+" saved for "+code+" on this device");
  };
  $("title").addEventListener("input", function(e){
    state.titleDirty = true;
    state.carried = state.carried.filter(function(k){return k!=="title"});
    state.fields.title_lines = e.target.value.split("\n"); changed();
  });
  $("number").addEventListener("input", function(e){
    state.number = e.target.value;
    state.carried = state.carried.filter(function(k){return k!=="number"});
    changed();
  });
  $("exp-date").addEventListener("change", function(e){
    state.expDate = e.target.value;
    state.carried = state.carried.filter(function(k){return k!=="dates"});
    changed();
  });
  $("sub-date").addEventListener("change", function(e){
    state.subDate = e.target.value;
    state.carried = state.carried.filter(function(k){return k!=="dates"});
    changed();
  });
  $("student-name").addEventListener("input", function(e){
    state.fields.submitted_by = e.target.value; changed();
  });
  $("student-details").addEventListener("input", function(e){
    state.fields.submitted_by_details = e.target.value.split("\n"); changed();
  });
  $("gallery-search").addEventListener("input", function(e){
    state.galleryQuery = e.target.value; state.showAll = false; buildGallery();
  });
  $("gallery-more").onclick = function(){
    state.showAll = !state.showAll; buildGallery();
  };
  $("shuffle-btn").onclick = function(){
    if(designs.length<2) return;
    var next;
    do{ next = designs[Math.floor(Math.random()*designs.length)]; }
    while(next.id===state.designId);
    selectDesign(next.id);
    toast("Shuffled to "+next.id+" · "+humanName(next.name));
  };
  $("prev-design").onclick = function(){ stepDesign(-1) };
  $("next-design").onclick = function(){ stepDesign(1) };
  var moreMap = [["m-course-code","course_code"],["m-course-name","course_name"],
    ["m-department","department"],["m-motto","motto"],
    ["m-by-label","submitted_by_label"],["m-to-label","submitted_to_label"]];
  moreMap.forEach(function(pair){
    $(pair[0]).addEventListener("input", function(e){
      state.fields[pair[1]] = e.target.value;
      if(pair[1]==="course_code") $("custom-code").value = e.target.value;
      if(pair[1]==="course_name") $("custom-title").value = e.target.value;
      changed();
    });
  });
  $("m-university").addEventListener("input", function(e){
    state.fields.university_lines = e.target.value.split("\n"); changed();
  });
  ["dl-pdf","bb-pdf","modal-pdf"].forEach(function(id){
    $(id).onclick = function(){ download("pdf") };
  });
  ["dl-png","bb-png","modal-png"].forEach(function(id){
    $(id).onclick = function(){ download("png") };
  });
  $("theme-btn").onclick = function(){
    var next = document.documentElement.dataset.theme==="light" ? "dark" : "light";
    document.documentElement.dataset.theme = next;
    try{ localStorage.setItem("cover-theme", next); }catch(e){}
  };
  $("reset-btn").onclick = function(){
    if(!confirm("Reset this cover? Your saved profile stays. You can undo right after.")) return;
    var backup = JSON.stringify(persistable());
    try{ localStorage.removeItem(STORE_KEY); }catch(e){}
    history.replaceState(null, "", location.pathname);
    var favourites = state.favourites, downloadedIds = state.downloadedIds;
    state = defaultState(); state.favourites = favourites;
    state.downloadedIds = downloadedIds;
    state.lastDownloadedId = downloadedIds[0] || "";
    syncAllInputs(); buildSubjects(); buildChooser(); buildExpPicker(); buildChips(); buildGallery();
    changed(); toast("Reset — fresh start");
    var undo = document.createElement("button");
    undo.textContent = " Undo"; undo.style.cssText = "color:var(--accent-2);font-weight:800";
    undo.onclick = function(){
      mergeState(JSON.parse(backup));
      syncAllInputs(); buildSubjects(); buildChooser(); buildExpPicker(); buildGallery();
      changed(); toast("Restored");
    };
    $("toast").appendChild(undo);
  };
  $("share-btn").onclick = function(){
    if(!confirm("This link contains your name, roll, teacher and dates. Anyone with it can open a copy of this cover. Continue?")) return;
    var encoded = btoa(unescape(encodeURIComponent(JSON.stringify(persistable(true)))))
      .replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"");
    var url = location.origin+location.pathname+"#c="+encoded;
    function done(){ toast("Share link copied — it carries these exact details"); }
    if(navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(url).then(done, function(){ prompt("Copy your share link:", url); });
    } else prompt("Copy your share link:", url);
  };
  var modal = $("modal"), lastFocus = null;
  function openModal(){
    lastFocus = document.activeElement;
    modal.hidden = false; $("modal-close").focus();
  }
  function closeModal(){
    modal.hidden = true;
    if(lastFocus && lastFocus.focus) lastFocus.focus();
  }
  $("preview-open").onclick = openModal;
  $("mini-open").onclick = openModal;
  $("modal-close").onclick = closeModal;
  modal.addEventListener("click", function(e){ if(e.target===modal) closeModal(); });
  document.addEventListener("keydown", function(e){
    if(e.key==="Escape" && !modal.hidden) closeModal();
  });
}


/* ---------- student profile (saved on this device) ---------- */
var PROFILE_KEY = "ruet-cover-profiles-v1";
var profileStore = {activeId:null, profiles:[]};
var profileEditing = false;
function loadProfiles(){
  try{
    var raw = localStorage.getItem(PROFILE_KEY);
    if(raw) profileStore = JSON.parse(raw);
  }catch(e){}
  if(!Array.isArray(profileStore.profiles)) profileStore.profiles = [];
}
function saveProfiles(){
  try{ localStorage.setItem(PROFILE_KEY, JSON.stringify(profileStore)); }catch(e){}
}
function activeProfile(){
  return profileStore.profiles.filter(function(p){return p.id===profileStore.activeId})[0] || null;
}
function profileFromForm(){
  return {
    id: profileStore.activeId || ("p"+Date.now().toString(36)),
    name: $("profile-name").value.trim(),
    roll: $("profile-roll").value.trim(),
    section: $("profile-section").value.trim(),
    session: $("profile-session").value.trim(),
    group: $("profile-group").value.trim()
  };
}
function fillProfileForm(p){
  $("profile-name").value = p ? p.name : "";
  $("profile-roll").value = p ? p.roll : "";
  $("profile-section").value = p ? p.section : "";
  $("profile-session").value = p ? p.session : "";
  $("profile-group").value = p ? p.group : "";
}
function buildProfileSelect(){
  var sel = $("profile-select"); sel.innerHTML = "";
  if(!profileStore.profiles.length){
    var o = document.createElement("option");
    o.value = ""; o.textContent = "No saved profile yet";
    sel.appendChild(o);
  }
  profileStore.profiles.forEach(function(p){
    var o = document.createElement("option");
    o.value = p.id;
    o.textContent = p.name+(p.roll ? " · "+p.roll : "");
    o.selected = p.id === profileStore.activeId;
    sel.appendChild(o);
  });
  var active = activeProfile();
  $("profile-chip").hidden = !active || profileEditing;
  $("profile-form").hidden = !!active && !profileEditing;
  if(active) $("profile-chip-text").textContent =
    "👤 "+active.name+(active.roll?" · Roll "+active.roll:"")+
    (active.section?" · Section "+active.section:"");
  $("sum-profile").textContent = active
    ? active.name+(active.roll ? " · Roll "+active.roll : "")
    : "Not saved yet";
  $("profile-delete").disabled = !active;
  /* profile already carries name/details — don't duplicate them in Details */
  $("student-fields").hidden = !!active;
}
function applyProfile(p, silent){
  if(!p) return;
  state.fields.submitted_by = p.name;
  var details = [];
  if(p.roll) details.push("Roll: "+p.roll);
  if(p.section) details.push("Section: "+p.section);
  if(p.session) details.push("Session: "+p.session);
  if(p.group) details.push("Group: "+p.group);
  if(details.length) state.fields.submitted_by_details = details;
  $("student-name").value = p.name;
  $("student-details").value = state.fields.submitted_by_details.join("\n");
  if(!silent) changed(); else { refreshStatus(); save(); }
}
function deriveFromRoll(){
  var roll = $("profile-roll").value.trim();
  if(/^\d{7}$/.test(roll)){
    var last3 = Number(roll.slice(4));
    var section = last3<=60 ? "A" : last3<=120 ? "B" : last3<=180 ? "C" : "";
    if(section && !$("profile-section").value.trim())
      $("profile-section").value = section;
    if(!$("profile-session").value.trim()){
      var yr = 2000+Number(roll.slice(0,2));
      $("profile-session").value = yr+"–"+(yr+1);
    }
  }
}
function bindProfile(){
  $("profile-roll").addEventListener("input", deriveFromRoll);
  $("profile-save").onclick = function(){
    deriveFromRoll();
    var p = profileFromForm();
    if(!p.name){ toast("Add your name first"); $("profile-name").focus(); return; }
    var i = profileStore.profiles.findIndex(function(x){return x.id===p.id});
    if(i>=0) profileStore.profiles[i] = p; else profileStore.profiles.push(p);
    profileStore.activeId = p.id;
    profileEditing = false;
    saveProfiles(); buildProfileSelect(); applyProfile(p);
    toast("Profile saved — it will fill itself next time");
  };
  $("profile-change").onclick = function(){
    profileEditing = true; buildProfileSelect(); $("profile-name").focus();
  };
  $("profile-new").onclick = function(){
    profileEditing = true;
    profileStore.activeId = null;
    fillProfileForm(null); buildProfileSelect();
    $("profile-name").focus();
  };
  $("profile-delete").onclick = function(){
    var active = activeProfile();
    if(!active) return;
    if(!confirm("Delete profile for "+active.name+"?")) return;
    profileStore.profiles = profileStore.profiles.filter(function(p){return p.id!==active.id});
    profileStore.activeId = profileStore.profiles.length ? profileStore.profiles[0].id : null;
    saveProfiles();
    fillProfileForm(activeProfile()); buildProfileSelect();
    if(activeProfile()) applyProfile(activeProfile());
    toast("Profile deleted");
  };
  $("profile-select").addEventListener("change", function(e){
    profileStore.activeId = e.target.value || null;
    saveProfiles();
    fillProfileForm(activeProfile()); buildProfileSelect();
    if(activeProfile()){ applyProfile(activeProfile()); toast("Profile applied"); }
  });
}


/* ---------- last cover / repeat ---------- */
var LAST_KEY = "ruet-cover-last-v1";
function recordLastCover(){
  try{
    localStorage.setItem(LAST_KEY, JSON.stringify({
      savedAt: Date.now(), state: persistable()
    }));
  }catch(e){}
  buildLastCover();
}
function lastCover(){
  try{ return JSON.parse(localStorage.getItem(LAST_KEY) || "null"); }
  catch(e){ return null; }
}
function buildLastCover(){
  var last = lastCover(), box = $("last-cover");
  if(!last || !last.state){ box.hidden = true; return; }
  var st = last.state, f = st.fields || {};
  var label = (st.coverType==="lab"
    ? "Lab Report"+(st.number ? " — "+(st.numberLabel==="lab"?"Lab No. ":"Experiment No. ")+st.number : "")
    : "Assignment"+(st.number ? " "+st.number : ""));
  $("last-cover-title").textContent = "Last cover: "+(f.course_code||"")+" · "+label;
  $("last-cover-sub").textContent =
    [cleanLines(f.title_lines).join(" "), f.submitted_to, st.designId]
      .filter(Boolean).join(" · ");
  var nextNo = /^\d+$/.test(String(st.number||"").trim())
    ? String(Number(st.number)+1) : "";
  $("last-number").value = nextNo;
  var exps = ((SUBJECTS.filter(function(x){return x.code===f.course_code})[0]||{})
    .experiments || []);
  var known = exps.filter(function(e){return e.no===nextNo})[0];
  $("last-title").value = known ? known.title : "";
  $("last-date").value = todayISO();
  box.hidden = false;
}
function useLastCover(next){
  var last = lastCover();
  if(!last) return;
  mergeState(JSON.parse(JSON.stringify(last.state)));
  if(next && /^\d+$/.test(state.number.trim())){
    state.number = String(Number(state.number.trim())+1);
    state.fields.title_lines = [];
    state.titleDirty = false;
    state.expDate = "";
    state.subDate = todayISO();
    toast("Next cover — "+labNumberLabel()+" "+state.number+", add its title");
  } else toast("Last cover loaded");
  syncAllInputs(); buildSubjects(); buildChooser(); buildExpPicker(); buildGallery();
  changed();
  if(next) $("title").focus();
}
function bindExtras(){
  $("last-use").onclick = function(){ useLastCover(false) };
  $("last-pdf").onclick = function(){
    useLastCover(false);
    state.number = $("last-number").value.trim();
    if($("last-title").value.trim())
      state.fields.title_lines = [$("last-title").value.trim()];
    state.subDate = $("last-date").value || todayISO();
    syncAllInputs(); buildExpPicker(); changed();
    download("pdf");
  };
  $("last-next").onclick = function(){ useLastCover(true) };
  function stepNumber(delta){
    var n = parseInt(state.number, 10);
    state.number = String(Math.max(1, (isNaN(n)?0:n)+delta));
    $("number").value = state.number;
    changed();
  }
  $("number-minus").onclick = function(){ stepNumber(-1) };
  $("number-plus").onclick = function(){ stepNumber(1) };
  $("exp-today").onclick = function(){
    state.expDate = todayISO(); $("exp-date").value = state.expDate; changed();
  };
  $("sub-today").onclick = function(){
    state.subDate = todayISO(); $("sub-date").value = state.subDate; changed();
  };
  $("bw-toggle").addEventListener("change", function(){ scheduleRender(60) });
  $("share-file-btn").onclick = function(){
    var a = assess();
    if(a.missing.length){ download("pdf"); return; }
    fetch("cover/api/download/pdf", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({designId:state.designId, coverType:state.coverType,
                           number:state.number, bw:$("bw-toggle").checked,
                           fields:coverFields()})
    }).then(function(r){
      if(!r.ok) throw new Error("share "+r.status);
      return r.blob();
    }).then(function(blob){
      var file = new File([blob], "cover.pdf", {type:"application/pdf"});
      if(navigator.canShare && navigator.canShare({files:[file]})){
        return navigator.share({files:[file], title:"RUET cover page"});
      }
      toast("Sharing files is not supported here — downloading instead");
      download("pdf");
    }).catch(function(err){
      if(err && err.name==="AbortError") return;
      toast("Share failed — try Download PDF");
    });
  };
  document.addEventListener("focusin", function(e){
    if(e.target.matches && e.target.matches("input,textarea,select"))
      document.body.classList.add("kb-open");
  });
  document.addEventListener("focusout", function(){
    setTimeout(function(){ document.body.classList.remove("kb-open"); }, 120);
  });
}

/* ---------- init ---------- */
var restoredFrom = restore();
syncAllInputs();
buildSubjects(); buildChooser(); buildChips(); buildGallery();
bind(); bindProfile(); bindExtras(); buildLastCover();
loadProfiles(); fillProfileForm(activeProfile()); buildProfileSelect();
if(activeProfile() && restoredFrom!=="shared") applyProfile(activeProfile(), true);
refreshStatus(); scheduleRender(0);
if(restoredFrom==="saved") toast("Welcome back — your details were restored");
if(restoredFrom==="shared") toast("Opened from a share link — details filled in");
fetch("cover/api/designs").then(function(r){return r.json()})
  .then(function(d){
    designs = d.designs || [];
    if(designs.length && !designById(state.designId)) state.designId = designs[0].id;
    buildGallery(); refreshStatus();
  })
  .catch(function(){ $("gallery-count").textContent = "Designs failed to load — refresh the page."; });
fetch("cover/api/data").then(function(r){return r.json()})
  .then(function(c){
    SUBJECTS = c.subjects || [];
    teachers = c.teachers || [];
    if(c.semester) $("semester-label").textContent = "Subjects: "+c.semester+".";
    buildSubjects(); buildChooser(); buildExpPicker(); refreshStatus();
  })
  .catch(function(){
    $("sum1").textContent = "Subjects failed to load";
    toast("Could not load subjects — refresh, or use Custom subject");
  });
