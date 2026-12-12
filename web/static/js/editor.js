/* Routine editor — tap a period cell, edit the class.
   Server is the only source of truth (no localStorage shadowing).
   Data shape is the canonical one from coverpage/routine_data.py:
   {periods[], times[], routine[{day, slots[{course,teacher,roll,
   isLab,colspan}]}]} — same shape the pages, bot and image read. */
'use strict';
const P = window.URL_PREFIX || '';
let week = 'odd';
let data = null;      // canonical routine for current week
let dirty = false;
let editing = null;
let editedDays = new Set();

const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g,
  c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

function setStatus(msg, kind = '') {
  const el = $('statusMsg');
  el.textContent = msg;
  el.className = 'status' + (kind ? ' ' + kind : '');
  const clean = $('cleanStatus');
  if (clean && !dirty) clean.textContent = msg;
  const top = $('topStatus');
  if (top) top.textContent = dirty ? 'Unsaved changes — not live yet.'
    : `Live ${week} week · no unsaved changes`;
}
function markDirty(dayIdx) {
  const rb = $('reloadBtn'); if (rb) rb.disabled = false;
  if (typeof dayIdx === 'number') editedDays.add(dayIdx);
  dirty = true;
  $('saveBar').hidden = false;
  document.body.classList.add('has-savebar');
  const clean = $('cleanStatus');
  if (clean) clean.textContent = '';
  setStatus('Unsaved changes — not live yet.', 'dirty');
}
function markClean(msg) {
  dirty = false;
  const rb = $('reloadBtn'); if (rb) rb.disabled = true;
  $('saveBar').hidden = true;
  document.body.classList.remove('has-savebar');
  setStatus(msg);
}

/* Expand slots to one entry per period: {slot, slotIdx, start, covered} */
function expand(day) {
  const cells = [];
  day.slots.forEach((slot, slotIdx) => {
    const span = slot.colspan || 1;
    for (let k = 0; k < span; k++)
      cells.push({slot, slotIdx, start: k === 0, covered: k > 0});
  });
  while (cells.length < data.periods.length)
    cells.push({slot: {course: null}, slotIdx: -1, start: true, covered: false});
  return cells.slice(0, data.periods.length);
}

/* Rebuild a day's slots from edited period cells, merging duration. */
function setSlot(dayIdx, periodIdx, patch) {
  const day = data.routine[dayIdx];
  const cells = expand(day).map(c => ({...c.slot}));
  // clear whatever covered this period, keep others as single cells
  const flat = [];
  day.slots.forEach(slot => {
    const span = slot.colspan || 1;
    for (let k = 0; k < span; k++)
      flat.push(k === 0 ? {...slot} : {course: null});
  });
  while (flat.length < data.periods.length) flat.push({course: null});
  const span = Math.min(patch.colspan || 1,
                        data.periods.length - periodIdx);
  flat[periodIdx] = {...patch, colspan: span > 1 ? span : undefined};
  for (let k = 1; k < span; k++) flat[periodIdx + k] = {course: null};
  // compact: walk periods, emit slot then skip its covered periods
  const slots = [];
  for (let i = 0; i < data.periods.length;) {
    const s = flat[i];
    const sp = Math.min(s.colspan || 1, data.periods.length - i);
    const out = {course: s.course || null};
    if (out.course) {
      if (s.teacher) out.teacher = s.teacher;
      if (s.roll) out.roll = s.roll;
      if (s.isLab) out.isLab = true;
    }
    if (sp > 1) out.colspan = sp;
    slots.push(out);
    i += sp;
  }
  day.slots = slots;
}

function render() {
  renderPeriods();
  const jump = $('dayJump');
  if (jump) jump.innerHTML = data.routine.map((d, i) =>
    `<a href="#day-${i}">${esc(d.day.slice(0, 3))}</a>`).join('');
  const summary = $('periodsSummary');
  if (summary) {
    const start = (data.times[0] || '').split('-')[0];
    const last = data.times[data.times.length - 1] || '';
    const end = last.replace(/^-/, '').split('-').pop();
    summary.textContent = `${data.periods.length} periods · ${start} – ${end}`;
  }
  const list = $('dayList');
  list.innerHTML = '';
  data.routine.forEach((day, dayIdx) => {
    const block = document.createElement('section');
    block.className = 'day-block';
    block.id = 'day-' + dayIdx;
    const classes = day.slots.filter(s => s.course).length;
    block.innerHTML = `<h2>${esc(day.day)}
      <span class="count">${classes} class${classes === 1 ? '' : 'es'}</span>
      ${editedDays.has(dayIdx) ? '<span class="edited-dot">● edited</span>' : ''}
      <details class="day-menu"><summary aria-label="Day options">⋯</summary>
        <div class="menu-items">
          <button type="button" data-copy-day="${dayIdx}">Copy day to other week</button>
          <button type="button" class="danger" data-remove-day="${dayIdx}">Remove day</button>
        </div></details></h2>`;
    const grid = document.createElement('div');
    grid.className = 'period-grid';
    expand(day).forEach((cell, periodIdx) => {
      if (cell.covered) return; // duration shows on the starting cell
      if (/^break$/i.test(data.periods[periodIdx]) && !cell.slot.course) {
        const div = document.createElement('div');
        div.className = 'break-divider';
        div.style.gridColumn = '1 / -1';
        div.textContent = `Break · ${data.times[periodIdx] || ''}`;
        grid.appendChild(div);
        return;
      }
      const slot = cell.slot;
      const span = slot.colspan || 1;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'cell' + (slot.isLab && slot.course ? ' lab' : '')
        + (slot.course ? '' : ' free');
      if (span === 2) btn.style.gridColumn = 'span 2';
      const when = span > 1
        ? `${data.periods[periodIdx]}–${data.periods[periodIdx + span - 1]}`
        : data.periods[periodIdx];
      let time = data.times[periodIdx] || '';
      if (span > 1) {  // "2:30-" + "---" + "-4:00" reads as one range
        const a = time.replace(/-$/, '');
        const b = (data.times[periodIdx + span - 1] || '').replace(/^-/, '');
        if (a && b) time = `${a}–${b}`;
      }
      const nextCell = expand(day)[periodIdx + span];
      const continues = !!(slot.course && nextCell && !nextCell.covered
        && nextCell.slot.course === slot.course
        && nextCell.slot.teacher === slot.teacher);
      const isBreak = /^break$/i.test(data.periods[periodIdx]) && !slot.course;
      btn.innerHTML = `
        <span class="when">${esc(when)} · ${esc(time)}</span>
        ${slot.course ? `<span class="course">${esc(slot.course)}</span>`
                      : '<span class="add">+ Add class</span>'}
        ${slot.teacher ? `<span class="who">${esc(slot.teacher.replace(/\s+-\s+/g, ' · '))}</span>` : ''}
        ${slot.roll ? `<span class="roll">Roll ${esc(slot.roll.split(',')
          .map(r => r.trim()).sort((a, b) => parseInt(a) - parseInt(b))
          .join(', ').replace(/-/g, '–'))}</span>` : ''}
        ${continues ? '<span class="continues">continues next period →</span>' : ''}`;
      btn.addEventListener('click', () => openCell(dayIdx, periodIdx));
      grid.appendChild(btn);
    });
    block.appendChild(grid);
    list.appendChild(block);
  });
  list.querySelectorAll('[data-copy-day]').forEach(b =>
    b.addEventListener('click', async () => {
      const day = data.routine[+b.dataset.copyDay];
      const other = week === 'odd' ? 'even' : 'odd';
      if (!confirm(`Copy ${day.day} to the ${other} week? ` +
                   `Its current ${other} ${day.day} will be replaced.`))
        return;
      try {
        const res = await fetch(`${P}/routine/data/${other}.json`,
                                {cache: 'no-store'});
        const otherData = await res.json();
        const i = otherData.routine.findIndex(d => d.day === day.day);
        const copy = JSON.parse(JSON.stringify(day));
        if (i >= 0) otherData.routine[i] = copy;
        else otherData.routine.push(copy);
        const save = await fetch(`${P}/routine/save`, {
          method: 'POST', headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({week: other, data: otherData})});
        const out = await save.json().catch(() => ({}));
        if (!save.ok) throw new Error(out.error || save.status);
        showToast(`${day.day} copied to ${other} week ✓`);
      } catch (e) { showToast('Copy failed: ' + e.message, 'error'); }
    }));
  list.querySelectorAll('[data-remove-day]').forEach(b =>
    b.addEventListener('click', () => {
      const day = data.routine[+b.dataset.removeDay];
      if (!confirm(`Remove ${day.day} and all its classes?`)) return;
      data.routine.splice(+b.dataset.removeDay, 1);
      markDirty(); render();
    }));
  $('viewLink').href = `${P}/routine/${week}`;
  $('pngLink').href = `${P}/routine/${week}.png`;
}

function renderPeriods() {
  const box = $('periodsEditor');
  box.innerHTML = '';
  data.periods.forEach((period, i) => {
    const cell = document.createElement('div');
    cell.className = 'p-cell';
    cell.innerHTML = `
      <label>Period ${i + 1} label</label>
      <input type="text" value="${esc(period)}" data-p="${i}">
      <label style="margin-top:.5rem">Time</label>
      <input type="text" value="${esc(data.times[i] || '')}" data-t="${i}"
        placeholder="8:00-8:50">`;
    box.appendChild(cell);
  });
  box.querySelectorAll('[data-p]').forEach(inp =>
    inp.addEventListener('input', () => {
      data.periods[+inp.dataset.p] = inp.value.trim();
      markDirty();
    }));
  box.querySelectorAll('[data-t]').forEach(inp =>
    inp.addEventListener('input', () => {
      data.times[+inp.dataset.t] = inp.value.trim();
      markDirty();
    }));
  box.querySelectorAll('input').forEach(inp =>
    inp.addEventListener('change', render));
}

function openCell(dayIdx, periodIdx) {
  const day = data.routine[dayIdx];
  const cell = expand(day)[periodIdx];
  editing = {dayIdx, periodIdx};
  $('cellTitle').textContent =
    `${day.day} — ${data.periods[periodIdx]} period`;
  $('cellWhen').textContent = data.times[periodIdx]
    ? `Time ${data.times[periodIdx]}` : '';
  $('fCourse').value = cell.slot.course || '';
  $('fTeacher').value = cell.slot.teacher || '';
  $('fRoll').value = cell.slot.roll || '';
  $('fSpan').value = String(cell.slot.colspan || 1);
  $('fLab').checked = !!cell.slot.isLab;
  openModal('cellModal');
  setTimeout(() => $('fCourse').focus(), 60);
}

function applyCell(clear) {
  if (!editing) return;
  const patch = clear ? {course: null} : {
    course: $('fCourse').value.trim() || null,
    teacher: $('fTeacher').value.trim() || undefined,
    roll: $('fRoll').value.trim() || undefined,
    isLab: $('fLab').checked || undefined,
    colspan: parseInt($('fSpan').value, 10) || 1,
  };
  setSlot(editing.dayIdx, editing.periodIdx, patch);
  closeModal('cellModal');
  markDirty(editing.dayIdx); render();
}

async function load(which) {
  setStatus('Loading…');
  try {
    const res = await fetch(`${P}/routine/data/${which}.json`,
                            {cache: 'no-store'});
    if (!res.ok) throw new Error('server returned ' + res.status);
    data = await res.json();
    week = which;
    $('weekOdd').classList.toggle('active', week === 'odd');
    $('weekEven').classList.toggle('active', week === 'even');
    render();
    editedDays.clear();
    markClean(`No unsaved changes — showing the live ${week} week routine.`);
  } catch (e) {
    setStatus('Could not load routine: ' + e.message, 'error');
  }
}

async function save() {
  if (!data) return;
  $('saveBtn').disabled = true;
  setStatus('Saving…');
  try {
    const res = await fetch(`${P}/routine/save`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({week, data}),
    });
    const out = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(out.error || ('server returned ' + res.status));
    data = out.data; editedDays.clear(); render();
    markClean(out.changed
      ? 'Saved ✓ Routine changed — pages, bot and image are updating.'
      : 'Saved ✓ Nothing changed, so the existing image was kept.');
    showToast(out.changed ? 'Routine saved — image regenerating'
                          : 'Saved — no change, image kept');
  } catch (e) {
    setStatus('Save failed: ' + e.message, 'error');
    showToast('Save failed: ' + e.message, 'error');
  } finally {
    $('saveBtn').disabled = false;
  }
}

function switchWeek(which) {
  if (which === week) return;
  if (dirty && !confirm('You have unsaved changes. Switch week anyway?'))
    return;
  load(which);
}

document.addEventListener('DOMContentLoaded', () => {
  $('weekOdd').addEventListener('click', () => switchWeek('odd'));
  $('weekEven').addEventListener('click', () => switchWeek('even'));
  $('saveBtn').addEventListener('click', save);
  $('cellSave').addEventListener('click', () => applyCell(false));
  $('cellClear').addEventListener('click', () => applyCell(true));
  $('discardBtn').addEventListener('click', () => {
    if (confirm('Discard unsaved changes and reload the live routine?'))
      load(week);
  });
  $('cellCopy').addEventListener('click', () => {
    if (!editing) return;
    const day = data.routine[editing.dayIdx];
    const cells = expand(day);
    const target = cells.findIndex((c, i) =>
      i > editing.periodIdx && !c.covered && !c.slot.course
      && !/^break$/i.test(data.periods[i]));
    if (target < 0) {
      showToast('No free period after this one today', 'error'); return;
    }
    applyCell(false);
    const src = expand(data.routine[editing.dayIdx])[editing.periodIdx].slot;
    setSlot(editing.dayIdx, target, {...src, colspan: undefined});
    markDirty(); render();
    showToast(`Copied to ${data.periods[target]} period`);
  });
  $('reloadBtn').addEventListener('click', () => {
    if (dirty && !confirm('Reloading discards unsaved changes. Continue?'))
      return;
    load(week);
  });
  $('addDayBtn').addEventListener('click', () => {
    const ORDER = ['Saturday','Sunday','Monday','Tuesday','Wednesday',
                   'Thursday','Friday'];
    const used = new Set(data.routine.map(d => d.day));
    const next = ORDER.find(d => !used.has(d));
    if (!next) { showToast('All seven days are already here', 'error'); return; }
    data.routine.push({day: next,
      slots: data.periods.map(() => ({course: null}))});
    markDirty(); render();
    window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'});
  });
  $('addPeriodBtn').addEventListener('click', () => {
    data.periods.push('Break');
    data.times.push('');
    data.routine.forEach(d => d.slots.push({course: null}));
    markDirty(); render();
  });
  $('removePeriodBtn').addEventListener('click', () => {
    if (data.periods.length <= 1) return;
    if (!confirm('Remove the last period from every day?')) return;
    data.periods.pop(); data.times.pop();
    data.routine.forEach(day => {
      let used = 0;
      day.slots = day.slots.filter(slot => {
        used += slot.colspan || 1;
        return used <= data.periods.length;
      });
      while (day.slots.reduce((n, s) => n + (s.colspan || 1), 0)
             < data.periods.length)
        day.slots.push({course: null});
    });
    markDirty(); render();
  });
  window.addEventListener('beforeunload', e => {
    if (dirty) e.preventDefault();
  });
  load('odd');
});
