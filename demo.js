const el = id => document.getElementById(id);
const repo = 'https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/blob/main/';
const guides = Object.keys(catalog).map(key => 'docs/' + key + '.md');
let hindi = false;
let selected = 'laptop';
let request = 0;
const labels = [...document.querySelectorAll('[data-hi]')];
for (const label of labels) label.dataset.en = label.textContent;

function clearAnswer() {
  request++;
  el('result').hidden = true;
  el('submit').disabled = false;
}

function choose(key) {
  clearAnswer();
  el('question').value = '';
  selected = key;
  const [name, duration, place, extra] = catalog[key];
  el('item').textContent = name;
  el('duration').textContent = hindi ? duration.replace('days', 'din').replace('hours', 'ghante') : duration;
  el('place').textContent = place.replace(/^the /, '');
  el('extra').textContent = extra;
  el('guide').href = repo + 'docs/' + key + '.md';
  el('items').value = key;
  updateMenu();
  for (const button of document.querySelectorAll('[data-key]')) {
    button.setAttribute('aria-pressed', button.dataset.key === key);
  }
}

for (const button of document.querySelectorAll('[data-key]')) {
  button.onclick = () => choose(button.dataset.key);
}
for (const [key, [title]] of Object.entries(catalog)) {
  el('items').add(new Option(title, key));
}
function updateMenu() {
  const prefix = hindi ? '24 items mein se chuno' : 'Browse all 24 items';
  for (const option of el('items').options) {
    option.textContent = (option.selected ? prefix + ' · ' : '') + catalog[option.value][0];
  }
}
el('items').onchange = () => choose(el('items').value);
el('lang').onclick = () => {
  hindi = !hindi;
  el('lang').textContent = hindi ? 'English' : 'Hinglish';
  for (const label of labels) label.textContent = hindi ? label.dataset.hi : label.dataset.en;
  const duration = catalog[selected][1];
  el('duration').textContent = hindi ? duration.replace('days', 'din').replace('hours', 'ghante') : duration;
  updateMenu();
};
choose(selected);
let python;

async function boot() {
  if (!window.loadPyodide) {
    await new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js';
      script.onload = resolve;
      script.onerror = reject;
      document.head.append(script);
    });
  }
  const runtime = await loadPyodide({indexURL: 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'});
  runtime.FS.mkdir('/home/pyodide/docs');
  const files = ['lab.py', 'v3.py', 'v4.py', 'v5.py', ...guides];
  await Promise.all(files.map(async path => {
    const response = await fetch(path);
    if (!response.ok) throw new Error(path);
    runtime.FS.writeFile('/home/pyodide/' + path, await response.text());
  }));
  runtime.runPython(`
import sys, json
sys.path.insert(0, '/home/pyodide')
import lab, v3, v4, v5

def ask(question, version):
    pipelines = [(lab.bm25, lab.baseline_generate), (lab.retrieve, lab.generate),
                 (v3.retrieve, v3.generate), (v4.retrieve, v4.generate),
                 (v5.retrieve, v5.generate)]
    rank, generate = pipelines[int(version) - 1]
    context = rank(question)[:3]
    return json.dumps([generate(question, context), [(k, *lab.DOCS[k]) for k in context]])
`);
  return runtime.globals.get('ask');
}

function show(answer, guides) {
  el('answer').textContent = answer ? answer[2] : 'I can’t confirm that from these guides.';
  el('status').textContent = answer ? answer[0] + ' · ' + answer[1] :
    'Try a specific item and ask about borrowing time, pickup or accessories.';
  el('source').hidden = !answer;
  if (answer) {
    el('source').textContent = 'Source · ' + answer[3] + '.md ↗';
    el('source').href = repo + 'docs/' + answer[3] + '.md';
  }
  el('evidence').hidden = !guides.length;
  el('facts').replaceChildren();
  for (const [key, title, fields] of guides) {
    const card = document.createElement('div');
    const link = document.createElement('a');
    link.href = repo + 'docs/' + key + '.md';
    link.textContent = title;
    card.append(link);
    for (const [label, value] of Object.entries(fields)) {
      const line = document.createElement('small');
      line.textContent = label + ' · ' + value;
      card.append(line);
    }
    el('facts').append(card);
  }
}

async function submit() {
  const question = el('question').value.trim();
  if (!question) return;
  const id = ++request;
  el('submit').disabled = true;
  el('result').hidden = false;
  el('source').hidden = el('evidence').hidden = true;
  el('evidence').open = false;
  el('answer').textContent = hindi ? 'Jawab dhoondh rahe hain…' : 'Looking up your question…';
  el('status').textContent = hindi ? 'Pehli baar thoda time lag sakta hai.' : 'The first question takes a moment to load.';
  el('result').scrollIntoView({block:'nearest'});
  try {
    python ??= boot();
    const ask = await python;
    if (id !== request) return;
    show(...JSON.parse(ask(question, el('version').value)));
  } catch (error) {
    console.error(error);
    python = null;
    if (id !== request) return;
    el('answer').textContent = 'Couldn’t load custom answers. Try again.';
    el('status').textContent = 'You can still choose any item above.';
  } finally {
    if (id === request) el('submit').disabled = false;
  }
}
el('ask').onsubmit = event => {event.preventDefault(); submit();};
el('version').onchange = submit;
el('question').oninput = clearAnswer;
for (const button of document.querySelectorAll('[data-question]')) {
  button.onclick = () => {el('question').value = button.dataset.question; submit();};
}
