// Shared by the FastAPI and browser-only editions.
const scheduleToggle = document.getElementById('includeSchedule');
const durationInput = document.getElementById('minutes');

function updateSchedule() {
  durationInput.disabled = !scheduleToggle.checked;
  durationInput.parentElement.hidden = durationInput.disabled;
}
scheduleToggle.onchange = updateSchedule;
updateSchedule();

function studyMinutes() {
  return scheduleToggle.checked ? durationInput.valueAsNumber : null;
}

function displayStudy(study) {
  document.getElementById('schedule').hidden = !study;
  document.getElementById('study').replaceChildren();
  if (study) renderStudy(study);
}

function documentState(field, fileName = '') {
  const panel = field.closest('.document');
  const label = panel.querySelector('summary');
  panel.querySelector('output').textContent = fileName ? '✓ '+fileName+' · Ready' : '';
  label.textContent = fileName ? 'Review or edit extracted text' : 'Paste text';
  field.closest('details').open = !fileName;
}

function resetDocuments() {
  for (const field of document.querySelectorAll('.document textarea')) documentState(field);
  scheduleToggle.checked = false;
  updateSchedule();
  displayStudy(null);
}

function validateDocuments() {
  for (const field of document.querySelectorAll('.document textarea')) {
    if (field.value.trim()) continue;
    const title = field.id === 'job' ? 'job description' : 'CV';
    documentState(field);
    document.getElementById('statusMsg').textContent = 'Upload a readable '+title+' or paste its text.';
    field.focus();
    return false;
  }
  return true;
}

function describePriority(li, link, row) {
  const gap = !row.cv_quote;
  const level = row.requirement === 'required' || (gap && row.requirement !== 'preferred')
    ? 'High' : row.requirement === 'preferred' && !row.overlap && !row.company ? 'Lower' : 'Medium';
  const badge = document.createElement('span');
  badge.className = 'priority '+level;
  badge.textContent = level+' priority';
  const reasons = [row.requirement === 'required' ? 'Required by the role' :
    row.requirement === 'preferred' ? 'Preferred by the role' : 'Mentioned in the job description',
    gap ? 'no matching CV excerpt' : 'mentioned in your CV'];
  if (row.overlap) reasons.push('also in interviewer notes');
  if (row.company) reasons.push('also in company notes');
  const why = document.createElement('p');
  why.textContent = reasons.join(' · ');
  li.append(link, badge, why);
}
