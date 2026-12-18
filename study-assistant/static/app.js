const $ = s => document.querySelector(s);
let docId = null, history = [];

const post = (url, body) => fetch(url, {method: "POST", headers: {"Content-Type": "application/json"},
  body: JSON.stringify({doc_id: docId, ...body})}).then(r => r.json());

$("#uploadBtn").onclick = async () => {
  const f = $("#file").files[0];
  if (!f) return ($("#status").textContent = "Choose a PDF first.");
  $("#status").textContent = "Reading PDF…";
  const fd = new FormData(); fd.append("file", f);
  const r = await (await fetch("/api/upload", {method: "POST", body: fd})).json();
  if (r.error) return ($("#status").textContent = "⚠ " + r.error);
  docId = r.doc_id; history = []; $("#log").innerHTML = "";
  $("#status").textContent = "";
  $("#meta").hidden = false;
  $("#meta").textContent = `${r.name} — ${r.pages} pages, ${r.words} words. Key terms: ${r.keywords.join(", ")}`;
  $("#workspace").hidden = false;
};

document.querySelectorAll(".tab").forEach(t => t.onclick = () => {
  document.querySelectorAll(".tab").forEach(x => x.classList.toggle("active", x === t));
  document.querySelectorAll(".pane").forEach(p => p.hidden = p.id !== t.dataset.tab);
});

$("#sumBtn").onclick = async () => {
  $("#sumOut").textContent = "Summarizing…";
  const r = await post("/api/summary", {length: $("#len").value});
  $("#sumOut").textContent = r.error || r.summary;
};

function addMsg(role, text) {
  const d = document.createElement("div"); d.className = "msg " + (role === "user" ? "user" : "bot");
  d.textContent = text; $("#log").appendChild(d); $("#log").scrollTop = 1e9;
}
async function ask() {
  const q = $("#q").value.trim(); if (!q) return;
  $("#q").value = ""; addMsg("user", q);
  const r = await post("/api/ask", {question: q, history});
  const a = r.error || r.answer;
  addMsg("bot", a); history.push({role: "user", content: q}, {role: "assistant", content: a});
}
$("#askBtn").onclick = ask;
$("#q").onkeydown = e => e.key === "Enter" && ask();

$("#quizBtn").onclick = async () => {
  const out = $("#quizOut"); out.textContent = "Generating…";
  const r = await post("/api/quiz", {n: 5});
  if (r.error) return (out.textContent = r.error);
  out.innerHTML = ""; let score = 0, answered = 0;
  const scoreEl = document.createElement("p"); scoreEl.className = "muted";
  r.questions.forEach((q, qi) => {
    const box = document.createElement("div"); box.className = "q";
    box.innerHTML = `<b>${qi + 1}. </b>`; box.append(q.question);
    const expl = document.createElement("p"); expl.className = "muted"; expl.hidden = true; expl.textContent = q.explanation;
    q.options.forEach((o, oi) => {
      const b = document.createElement("button"); b.className = "opt"; b.textContent = o;
      b.onclick = () => {
        if (box.dataset.done) return; box.dataset.done = 1; answered++;
        const ok = oi === q.answer_index; if (ok) score++;
        b.classList.add(ok ? "right" : "wrong");
        if (!ok) box.querySelectorAll(".opt")[q.answer_index].classList.add("right");
        expl.hidden = false; scoreEl.textContent = `Score: ${score}/${answered} (of ${r.questions.length})`;
      };
      box.append(b);
    });
    box.append(expl); out.append(box);
  });
  out.append(scoreEl);
};

$("#cardBtn").onclick = async () => {
  const out = $("#cardOut"); out.textContent = "Generating…";
  const r = await post("/api/flashcards", {n: 8});
  if (r.error) return (out.textContent = r.error);
  out.innerHTML = "";
  r.cards.forEach(c => {
    const d = document.createElement("div"); d.className = "flip"; d.textContent = c.front;
    let back = false;
    d.onclick = () => { back = !back; d.textContent = back ? c.back : c.front; d.classList.toggle("back", back); };
    out.append(d);
  });
};
