import { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:5011';

export default function ToolsPanel() {
  const [tools, setTools] = useState([]);
  const [loading, setLoading] = useState(true);
  const [newToolName, setNewToolName] = useState('');
  const [newToolDesc, setNewToolDesc] = useState('');

  // Initial load only
  useEffect(() => {
    const loadTools = async () => {
      setLoading(true);
      try {
        const res = await axios.get(`${API_URL}/tools`);
        setTools(res.data || []);
      } catch (err) {
        console.error('Failed to fetch tools:', err);
        setTools([]);
      } finally {
        setLoading(false);
      }
    };
    loadTools();
  }, []);

  // Manual refresh (no loading state change to avoid warning)
  const refreshTools = async () => {
    try {
      const res = await axios.get(`${API_URL}/tools`);
      setTools(res.data || []);
    } catch (err) {
      console.error('Failed to refresh tools:', err);
    }
  };

  const installTool = async (e) => {
    e.preventDefault();
    if (!newToolName.trim()) return;

    try {
      await axios.post(`${API_URL}/install`, {
        name: newToolName,
        description: newToolDesc || `Custom tool: ${newToolName}`,
        parameters: {}
      });
      setNewToolName('');
      setNewToolDesc('');
      refreshTools(); // refresh list
    } catch (err) {
      console.error('Failed to install tool:', err);
      alert('Failed to install tool');
    }
  };

  return (
    <div className="flex-1 p-8 overflow-auto">
      <div className="flex justify-between items-center mb-8">
        <h2 className="text-3xl font-semibold">MCP Tools</h2>
        <button 
          onClick={refreshTools}
          className="px-4 py-2 bg-zinc-800 hover:bg-zinc-700 rounded-2xl text-sm font-medium"
        >
          Refresh
        </button>
      </div>

      {/* Install New Tool */}
      <div className="bg-zinc-900 border border-zinc-700 rounded-3xl p-6 mb-8">
        <h3 className="font-medium mb-4">Install New Tool</h3>
        <form onSubmit={installTool} className="flex gap-4">
          <input
            type="text"
            placeholder="Tool name"
            value={newToolName}
            onChange={(e) => setNewToolName(e.target.value)}
            className="flex-1 bg-zinc-800 border border-zinc-700 rounded-2xl px-5 py-3 outline-none"
          />
          <input
            type="text"
            placeholder="Description (optional)"
            value={newToolDesc}
            onChange={(e) => setNewToolDesc(e.target.value)}
            className="flex-1 bg-zinc-800 border border-zinc-700 rounded-2xl px-5 py-3 outline-none"
          />
          <button
            type="submit"
            className="bg-emerald-600 hover:bg-emerald-500 px-8 rounded-2xl font-medium"
          >
            Install
          </button>
        </form>
      </div>

      {/* Tools List */}
      <div className="h-full border border-zinc-700 rounded-3xl bg-zinc-900/60 p-8 panel-border">
      <div className="grid grid-cols-2 gap-4">
        {loading ? (
          <p className="text-zinc-400 col-span-2">Loading tools...</p>
        ) : tools.length === 0 ? (
          <p className="text-zinc-400 col-span-2">No tools installed yet.</p>
        ) : (
          tools.map(tool => (
            <div key={tool.name} className="bg-zinc-900 border border-zinc-700 rounded-3xl p-6 hover:border-emerald-500 transition-colors">
              <h4 className="font-semibold">{tool.name}</h4>
              <p className="text-sm text-zinc-400 mt-1">{tool.description}</p>
            </div>
          ))
        )}
      </div>
    </div>
    </div>
  );
}