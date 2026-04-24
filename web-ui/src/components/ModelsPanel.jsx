import { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:5011';

export default function ModelsPanel() {
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(true);

  // Initial load only
  useEffect(() => {
    const loadModels = async () => {
      setLoading(true);
      try {
        // Ollama endpoint for models
        const res = await axios.get(`${API_URL.replace('/chat', '')}/api/tags`);
        setModels(res.data.models || []);
      } catch (err) {
        console.error('Failed to fetch Ollama models:', err);
        setModels([]);
      } finally {
        setLoading(false);
      }
    };
    loadModels();
  }, []);

  // Manual refresh
  const refreshModels = async () => {
    try {
      const res = await axios.get(`${API_URL.replace('/chat', '')}/api/tags`);
      setModels(res.data.models || []);
    } catch (err) {
      console.error('Failed to refresh models:', err);
    }
  };

  return (
    <div className="h-full border border-zinc-700 rounded-3xl bg-zinc-900/60 p-8 panel-border">
    <div className="flex-1 p-8 overflow-auto">
      <div className="flex justify-between items-center mb-8">
        <h2 className="text-3xl font-semibold">Ollama Models</h2>
        <button 
          onClick={refreshModels}
          className="px-4 py-2 bg-zinc-800 hover:bg-zinc-700 rounded-2xl text-sm font-medium"
        >
          Refresh
        </button>
      </div>

      {loading ? (
        <p className="text-zinc-400">Loading models...</p>
      ) : models.length === 0 ? (
        <p className="text-zinc-400">No models found. Use Ollama to pull one.</p>
      ) : (
        <div className="grid grid-cols-2 gap-4">
          {models.map(model => (
            <div key={model.name} className="bg-zinc-900 border border-zinc-700 rounded-3xl p-6 hover:border-emerald-500 transition-colors">
              <h4 className="font-semibold">{model.name}</h4>
              <p className="text-xs text-zinc-400 mt-1">
                Size: {(model.size / 1024 / 1024 / 1024).toFixed(2)} GB
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
    </div>
  );
}