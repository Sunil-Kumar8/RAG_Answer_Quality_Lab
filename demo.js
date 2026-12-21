const el = id => document.getElementById(id);
const repo = 'https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/blob/main/';
const guides = [
  "docs/audio-recorder.md",
  "docs/birding-kit.md",
  "docs/board-game.md",
  "docs/camera-kit.md",
  "docs/drawing-tablet.md",
  "docs/garden-tools.md",
  "docs/guitar.md",
  "docs/keyboard.md",
  "docs/laptop-stand.md",
  "docs/laptop.md",
  "docs/microscope.md",
  "docs/mobile-hotspot.md",
  "docs/phone-charger.md",
  "docs/podcast-kit.md",
  "docs/projector-screen.md",
  "docs/projector.md",
  "docs/puzzle.md",
  "docs/repair-kit.md",
  "docs/sewing-machine.md",
  "docs/tablet.md",
  "docs/telescope.md",
  "docs/tripod.md",
  "docs/usb-microphone.md",
  "docs/video-camera.md"
];
let python;

async function boot() {
  const runtime = await loadPyodide();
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
  el('submit').disabled = true;
  try {
    python ??= boot();
    const ask = await python;
    if (question === el('question').value.trim()) {
      show(...JSON.parse(ask(question, el('version').value)));
    }
  } catch (error) {
    console.error(error);
    el('answer').textContent = 'The library couldn’t load.';
    el('status').textContent = 'Check your connection and reload this page.';
    el('source').hidden = el('evidence').hidden = true;
  } finally {
    el('submit').disabled = false;
  }
}

el('ask').onsubmit = event => { event.preventDefault(); submit(); };
el('version').onchange = submit;
el('question').oninput = () => {
  el('source').hidden = el('evidence').hidden = true;
  el('answer').textContent = 'Ready for your question';
  el('status').textContent = 'Press Enter or select Ask.';
};
for (const button of document.querySelectorAll('[data-question]')) {
  button.onclick = () => { el('question').value = button.dataset.question; submit(); };
}
submit();
