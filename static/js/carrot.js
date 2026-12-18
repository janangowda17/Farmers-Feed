(function () {
  const root = document.getElementById('gajar');
  if (!root) return;

  const role = root.dataset.role;
  const panel = document.getElementById('gajar-panel');
  const msgs = document.getElementById('gajar-messages');
  const chips = document.getElementById('gajar-chips');
  const form = document.getElementById('gajar-form');
  const input = document.getElementById('gajar-input');

  const KCC = 'For pest, soil or weather problems, please call the Kisan Call Centre: 1800-180-1551 (free).';

  const intents = [
    { keys: ['keeda', 'pest', 'insect', 'mitti', 'soil', 'barish', 'rain', 'weather', 'mausam', 'rog', 'disease'],
      reply: () => KCC },
    { keys: ['daam', 'bhav', 'price', 'rate', 'kimat'],
      reply: r => r === 'farmer'
        ? 'Check what similar crops cost in your district on the feed, then set your price per kg close to that.'
        : 'Use the max price filter on the feed to find crops within your budget. Prices are per kg.' },
    { keys: ['bechna', 'sell', 'post', 'list'],
      reply: r => r === 'farmer'
        ? 'Click "Post a crop", add a photo, crop name, price/kg, quantity, district and harvest date.'
        : 'Only farmers can post crops. Buyers can browse the feed and chat with farmers.' },
    { keys: ['kharidna', 'buy', 'find', 'search', 'khareed'],
      reply: () => 'Use the search on the feed: filter by crop, district or max price, then open a post and start a chat.' },
    { keys: ['chat', 'contact', 'message', 'baat', 'phone'],
      reply: () => 'Open a crop post and click the chat button to message the farmer directly. Your messages show up in Messages.' },
    { keys: ['signup', 'sign up', 'register', 'login'],
      reply: () => 'Use Sign up in the top bar and choose whether you are a farmer or a buyer.' },
    { keys: ['hi', 'hello', 'namaste', 'hey'],
      reply: () => 'Namaste! I am Gajar 🥕. Ask me about prices, posting crops or chatting.' }
  ];

  const chipSets = {
    farmer: ['How do I post a crop?', 'What price should I set?', 'Pest problem'],
    buyer: ['How do I find crops?', 'How do I chat with a farmer?', 'Daam kaise dekhe?'],
    guest: ['What is Farmers Feed?', 'How do I sign up?']
  };

  function add(text, who) {
    const d = document.createElement('div');
    d.className = 'g-msg ' + who;
    d.textContent = text;
    msgs.appendChild(d);
    msgs.scrollTop = msgs.scrollHeight;
  }

  function answer(text) {
    const t = text.toLowerCase();
    if (t.includes('what is farmers feed')) {
      return 'Farmers Feed connects farmers directly with buyers, with no middlemen.';
    }
    for (const it of intents) {
      if (it.keys.some(k => t.includes(k))) return it.reply(role);
    }
    return 'I am not sure about that. Try asking about prices, posting crops or chatting. ' + KCC;
  }

  function ask(text) {
    if (!text.trim()) return;
    add(text, 'me');
    setTimeout(() => add(answer(text), 'bot'), 300);
  }

  (chipSets[role] || chipSets.guest).forEach(label => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = label;
    b.addEventListener('click', () => ask(label));
    chips.appendChild(b);
  });

  let greeted = false;
  function toggle(open) {
    panel.hidden = !open;
    if (open && !greeted) {
      greeted = true;
      add('Namaste! I am Gajar 🥕. How can I help?', 'bot');
    }
  }

  document.getElementById('gajar-toggle').addEventListener('click', () => toggle(panel.hidden));
  document.getElementById('gajar-close').addEventListener('click', () => toggle(false));
  form.addEventListener('submit', e => {
    e.preventDefault();
    ask(input.value);
    input.value = '';
  });
})();