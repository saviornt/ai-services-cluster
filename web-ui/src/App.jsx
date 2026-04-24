// src/App.jsx
import { useState } from 'react';
import {
  FaCommentDots,
  FaToolbox,
  FaBrain,
  FaSlidersH,
  FaServer,
} from 'react-icons/fa';

function App() {
  const [activeTab, setActiveTab] = useState(0);

  const panelConfig = [
    { id: 0, label: 'Chat', Icon: FaCommentDots },
    { id: 1, label: 'MCP Tools', Icon: FaToolbox },
    { id: 2, label: 'Ollama Models', Icon: FaBrain },
    { id: 3, label: 'Tuning', Icon: FaSlidersH },
    { id: 4, label: 'System', Icon: FaServer },
  ];

  const currentPanel = panelConfig[activeTab];
  const Icon = currentPanel.Icon; // ← This fixes the parsing error

  const renderPanel = () => {
    switch (activeTab) {
      case 0:
        return <div className="flex-1 p-8 text-zinc-300">Chat Panel - Working</div>;
      case 1:
        return <div className="flex-1 p-8 text-zinc-300">MCP Tools Panel</div>;
      case 2:
        return <div className="flex-1 p-8 text-zinc-300">Ollama Models Panel</div>;
      case 3:
        return <div className="flex-1 p-8 text-zinc-300">Tuning Panel</div>;
      case 4:
        return <div className="flex-1 p-8 text-zinc-300">System Status Panel</div>;
      default:
        return <div className="flex-1 p-8 text-zinc-300">Chat Panel - Working</div>;
    }
  };

  return (
    <div className="h-screen bg-zinc-950 text-zinc-100 flex overflow-hidden">
      {/* SIDEBAR – bordered, glassmorphic, professional */}
      <div className="w-72 flex-shrink-0 border border-zinc-700 bg-zinc-900 flex flex-col rounded-r-3xl m-3 shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="px-6 py-8 border-b border-zinc-700 flex items-center gap-x-3">
          <div className="w-10 h-10 bg-gradient-to-br from-emerald-400 to-cyan-400 rounded-3xl flex items-center justify-center text-white font-bold text-3xl shadow-inner flex-shrink-0">
            A
          </div>
          <div>
            <h1
              className="text-3xl font-semibold tracking-[-1px]"
              style={{ fontFamily: "'Space Grotesk', sans-serif" }}
            >
              AI Systems
            </h1>
            <p className="text-xs font-medium text-emerald-300 tracking-widest">
              ORCHESTRATION CLUSTER
            </p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-3 py-6 space-y-1 overflow-y-auto">
          {panelConfig.map((panel) => {
            const PanelIcon = panel.Icon;
            return (
              <button
                key={panel.id}
                onClick={() => setActiveTab(panel.id)}
                className={`w-full flex items-center gap-3 px-5 py-4 rounded-3xl text-left font-medium transition-all hover:bg-zinc-800 ${
                  activeTab === panel.id
                    ? 'bg-emerald-950/60 text-emerald-400 border-l-4 border-emerald-400'
                    : 'text-zinc-300'
                }`}
              >
                <PanelIcon className="w-5 h-5" />
                <span className="text-lg">{panel.label}</span>
              </button>
            );
          })}
        </nav>

        {/* Status bar */}
        <div className="mx-4 mb-6 px-5 py-4 bg-zinc-950 border border-emerald-500/30 rounded-3xl flex items-center gap-2 text-sm font-medium">
          <div className="w-3 h-3 bg-emerald-500 rounded-full animate-pulse ring-2 ring-emerald-400/30" />
          <span className="text-emerald-300">Connected to backend-services</span>
        </div>
      </div>

      {/* MAIN CONTENT AREA – every panel now sits inside a clean bordered container */}
      <div className="flex-1 flex flex-col p-3">
        <div className="flex-1 border border-zinc-700 bg-zinc-900/80 backdrop-blur-xl rounded-3xl p-8 shadow-2xl flex flex-col overflow-hidden">
          {/* Panel header (consistent across all tabs) */}
          <div className="flex items-center justify-between mb-8 border-b border-zinc-700 pb-6">
            <div className="flex items-center gap-x-4">
              <Icon className="text-4xl text-emerald-400" />
              <h2 className="text-4xl font-semibold tracking-[-1px] text-white">
                {currentPanel.label}
              </h2>
            </div>

            <div className="flex items-center gap-x-6 text-zinc-400">
              <div className="flex items-center gap-x-1.5 text-xs uppercase tracking-widest font-medium px-4 py-2 bg-zinc-800 rounded-2xl">
                Live
              </div>
              <button
                onClick={() => window.location.reload()}
                className="flex items-center gap-x-2 px-4 py-2 hover:bg-zinc-800 rounded-2xl transition-colors text-sm"
              >
                <span className="text-emerald-400">⟳</span>
                Refresh
              </button>
            </div>
          </div>

          {/* Actual panel content (your existing panels go here) */}
          <div className="flex-1 overflow-auto">
            {renderPanel()}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;