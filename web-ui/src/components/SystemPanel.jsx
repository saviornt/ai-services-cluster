import { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:5011';

export default function SystemPanel() {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await axios.get(`${API_URL}/health`);
        setHealth(res.data);
      } catch (err) {
        console.error('Health check failed:', err);   // ← logged
        setHealth({ status: 'error' });
      } finally {
        setLoading(false);
      }
    };
    checkHealth();
  }, []);

  return (
    <div className="h-full border border-zinc-700 rounded-3xl bg-zinc-900/60 p-8 panel-border">
    <div className="flex-1 p-8">
      <h2 className="text-3xl font-semibold mb-8">System Status</h2>
      <div className="grid grid-cols-2 gap-6">
        <div className="bg-zinc-900 border border-zinc-700 p-6 rounded-3xl">
          <h3 className="font-medium text-emerald-400 mb-1">Backend Services</h3>
          {loading ? (
            <p className="text-zinc-400">Checking status...</p>
          ) : health && health.status === 'ok' ? (
            <p className="text-emerald-400 flex items-center gap-2">
              <span className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse"></span>
              Healthy • Running
            </p>
          ) : (
            <p className="text-red-400">Not reachable</p>
          )}
        </div>
      </div>
    </div>
    </div>
  );
}