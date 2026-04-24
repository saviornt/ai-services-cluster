import { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:5011';

export default function ChatPanel() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [isTyping, setIsTyping] = useState(false);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMsg = { role: 'user', content: input };
    setMessages(prev => [...prev, userMsg]);
    const currentInput = input;
    setInput('');
    setIsTyping(true);

    try {
      const res = await axios.post(`${API_URL}/chat`, {
        message: currentInput,
        session_id: sessionId,
        model: 'llama3'
      });
      setSessionId(res.data.session_id);
      setMessages(prev => [...prev, { role: 'assistant', content: res.data.response }]);
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, { role: 'assistant', content: 'Could not reach backend-services. Is the backend running?' }]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="h-full border border-zinc-700 rounded-3xl bg-zinc-900/60 p-8 panel-border">
    <div className="flex-1 flex flex-col">
      <div className="flex-1 overflow-y-auto p-8 space-y-8" id="chat-window">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[70%] px-6 py-4 rounded-3xl ${
              msg.role === 'user' ? 'bg-emerald-600 text-white' : 'bg-zinc-800 text-zinc-100'
            }`}>
              {msg.content}
            </div>
          </div>
        ))}
        {isTyping && (
          <div className="flex justify-start">
            <div className="bg-zinc-800 px-6 py-4 rounded-3xl text-zinc-400 flex items-center gap-2">
              <span className="animate-pulse">thinking</span>
              <span className="text-xl leading-none">...</span>
            </div>
          </div>
        )}
      </div>

      <div className="p-8 border-t border-zinc-800 bg-zinc-900">
        <div className="flex gap-3">
          <input
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyPress={e => e.key === 'Enter' && sendMessage()}
            placeholder="Ask the agent anything..."
            className="flex-1 bg-zinc-800 border border-zinc-700 focus:border-emerald-500 rounded-3xl px-6 py-4 outline-none text-white placeholder-zinc-400"
          />
          <button onClick={sendMessage} className="bg-emerald-600 hover:bg-emerald-500 px-10 rounded-3xl font-medium transition-colors">
            Send
          </button>
        </div>
      </div>
    </div>
    </div>
  );
}