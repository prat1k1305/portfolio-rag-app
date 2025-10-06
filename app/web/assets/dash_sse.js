// assets/dash_sse.js
// Handles EventSource streaming and updates the bot placeholder element in the DOM.
// Behavior:
//  - Listens for clicks on the send button.
//  - Reads the last msg-id written to the hidden store 'last-send-id' via DOM observation
//    (we cannot directly read Dash stores from plain JS easily, so we rely on the DOM rendering).
//  - Waits briefly for Dash to render the placeholder, then attaches EventSource
//    and streams partial chunks into the placeholder element with data-msg-id=<id>.

(function() {
  function findBotPlaceholder(msgId) {
    if (!msgId) return null;
    // find element with data-msg-id attribute equal to msgId inside chat-history
    const chat = document.getElementById('chat-history');
    if (!chat) return null;
    return chat.querySelector('[data-msg-id="' + msgId + '"]');
  }

  async function getToken() {
    const response = await fetch('http://127.0.0.1:8000/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: 'username=prat1k@gmail.com&password=de@dpool123'
    });
    if (!response.ok) throw new Error('Failed to get token');
    const data = await response.json();
    return data.access_token;
  }

  async function startSSEStreamingWithAuth(placeholderElem, msgId, question) {
    let token;
    try {
      token = await getToken();
    } catch (err) {
      console.error('Auth error:', err);
      placeholderElem.innerText = 'Authentication failed.';
      return;
    }
    const sseUrl = 'http://127.0.0.1:8000/api/query_sse';
    try {
      const response = await fetch(sseUrl, {
        method: 'POST',
        headers: {
          'Authorization': 'Bearer ' + token,
          'Content-Type': 'application/json',
          'accept': 'application/json'
        },
        body: JSON.stringify({ question: question, top_k: 4 })
      });
      if (!response.ok) {
        placeholderElem.innerText = 'SSE request failed.';
        return;
      }
      const reader = response.body.getReader();
      let decoder = new TextDecoder();
      let buffer = '';
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        let lines = buffer.split('\n\n');
        buffer = lines.pop();
        for (let line of lines) {
          if (line.startsWith('data: ')) {
            const chunk = line.slice(6);
            if (chunk === '[DONE]') return;
            if (chunk.startsWith('Error:')) {
              console.error('Server-sent error:', chunk);
              placeholderElem.innerText = chunk;
              return;
            }
            if (placeholderElem.innerText === '...' || placeholderElem.innerText === '') {
              placeholderElem.innerText = chunk;
            } else {
              placeholderElem.innerText += chunk;
            }
            const chat = document.getElementById('chat-history');
            if (chat) chat.scrollTop = chat.scrollHeight;
          }
        }
      }
    } catch (err) {
      console.error('SSE fetch error:', err);
      placeholderElem.innerText = 'An error occurred while connecting to the server.';
    }
  }

  function waitForPlaceholderAndStream(msgId, question) {
    const maxWait = 3000; // ms
    const interval = 100;
    let waited = 0;
    const timer = setInterval(() => {
      const placeholder = findBotPlaceholder(msgId);
      if (placeholder) {
        clearInterval(timer);
        startSSEStreamingWithAuth(placeholder, msgId, question);
      } else {
        waited += interval;
        if (waited >= maxWait) {
          clearInterval(timer);
          console.warn('Placeholder not rendered within timeout — creating fallback element.');
          const chat = document.getElementById('chat-history');
          if (!chat) return;
          const botDiv = document.createElement('div');
          botDiv.className = 'd-flex flex-row';
          botDiv.innerHTML = `
            <div class="card bg-light mb-2" style="max-width:80%;">
              <div class="card-body" data-msg-id="${msgId}">...</div>
            </div>`;
          chat.appendChild(botDiv);
          const fallbackPlaceholder = findBotPlaceholder(msgId);
          if (fallbackPlaceholder) {
            startSSEStreamingWithAuth(fallbackPlaceholder, msgId, question);
          }
        }
      }
    }, interval);
  }

  // Listen for clicks on send button and read the current input and last placeholder id
  document.addEventListener('click', function(evt) {
    const el = evt.target;
    if (!el) return;
    if (el.id !== 'send-button') return;

    // read question from input
    const input = document.getElementById('user-input');
    const question = input ? input.value : '';

    // After send, Dash server will create entries with a shared msg id.
    // We can attempt to discover the msg-id from the last bot placeholder rendered.
    // Strategy: look for the last bot placeholder element in the DOM with empty content or '...'
    // but better: find the last bot placeholder by scanning elements with data-msg-id and picking the last one.

    // small delay to allow Dash to update the DOM
    setTimeout(() => {
      // pick the last data-msg-id attribute in the chat history
      const chat = document.getElementById('chat-history');
      if (!chat) return;

      const placeholders = chat.querySelectorAll('[data-msg-id]');
      if (!placeholders || placeholders.length === 0) {
        // nothing found — wait using waitForPlaceholderAndStream with unknown id -> fallback creation
        const randomId = 'client-fallback-' + Date.now();
        waitForPlaceholderAndStream(randomId, question);
        return;
      }

      // placeholders NodeList contains both user and bot elements (we added ids to both).
      // The last placeholder corresponds to the bot placeholder we appended server-side.
      const lastPlaceholder = placeholders[placeholders.length - 1];
      const msgId = lastPlaceholder.getAttribute('data-msg-id') || ('client-fallback-' + Date.now());

      // Now wait for the bot placeholder that matches msgId specifically
      waitForPlaceholderAndStream(msgId, question);
    }, 180); // 180ms gives Dash some time to render the new placeholder
  }, false);

})();
