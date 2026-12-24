import "./style.css";

const app = document.querySelector("#app");
app.innerHTML = `
  <main class="shell">
    <header><div><span class="eyebrow">DEMOSTORE • SUPPORT</span><h1>How can we help?</h1><p>Ask about orders, returns, refunds, or store policies.</p></div><span class="status">● AI assistant online</span></header>
    <section id="chat" class="chat"><div class="bubble bot">Hi! I'm your DemoStore support assistant. Try asking about the return policy or order <b>ORD-1001</b>.</div></section>
    <div id="sources" class="sources"></div>
    <form id="form"><input id="message" autocomplete="off" placeholder="Type your question..." required maxlength="4000"><button>Send</button></form>
    <p class="hint">Demo data only. Do not enter real passwords, payment details, or sensitive personal information.</p>
  </main>`;

const chat = document.querySelector("#chat");
const form = document.querySelector("#form");
const input = document.querySelector("#message");
const sources = document.querySelector("#sources");
let conversationId = null;

function addBubble(text, who="bot") {
  const div = document.createElement("div");
  div.className = `bubble ${who}`;
  div.textContent = text;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
  return div;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  addBubble(message, "user");
  input.value = "";
  const responseBubble = addBubble("Thinking…");
  sources.textContent = "";
  try {
    const response = await fetch("http://127.0.0.1:8000/chat/stream", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({message, conversation_id:conversationId})
    });
    if (!response.ok) throw new Error("API request failed");
    responseBubble.textContent = "";
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const {value, done} = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, {stream:true});
      const events = buffer.split("\n\n");
      buffer = events.pop() || "";
      for (const eventText of events) {
        const line = eventText.split("\n").find(x => x.startsWith("data: "));
        if (!line) continue;
        const data = JSON.parse(line.slice(6));
        if (data.token) responseBubble.textContent += data.token;
        if (data.done) {
          conversationId = data.conversation_id;
          if (data.sources?.length) sources.textContent = "Sources: " + data.sources.join(", ");
          if (data.handoff) addBubble("This conversation may need a human support agent.", "notice");
        }
      }
    }
  } catch (error) {
    responseBubble.textContent = "Could not connect to the API. Make sure the FastAPI server is running.";
  }
});
