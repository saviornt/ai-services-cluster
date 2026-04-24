import { 
  FaCommentDots, 
  FaToolbox, 
  FaBrain, 
  FaSlidersH,
  FaWrench 
} from 'react-icons/fa';

const tabs = [
  { id: 0, label: 'Chat',          icon: FaCommentDots },
  { id: 1, label: 'MCP Tools',     icon: FaToolbox },
  { id: 2, label: 'Ollama Models', icon: FaBrain },
  { id: 3, label: 'Tuning',        icon: FaWrench },
  { id: 4, label: 'System',        icon: FaSlidersH },
  
];

export default function Sidebar({ activeTab, setActiveTab }) {
  return (
    <div className="h-full border border-zinc-700 rounded-3xl bg-zinc-900/60 p-8 panel-border">
    <div className="w-72 bg-zinc-900 border-r border-zinc-800 flex flex-col">
      <div className="px-6 py-6 border-b border-zinc-800">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 bg-gradient-to-br from-emerald-500 to-cyan-500 rounded-2xl flex items-center justify-center text-white font-bold text-2xl">A</div>
          <div>
            <h1 className="text-2xl font-semibold tracking-tighter">AI Services</h1>
            <p className="text-xs text-zinc-400">Orchestration Cluster</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 px-3 py-6 space-y-1">
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`w-full flex items-center gap-3 px-4 py-3.5 rounded-2xl text-left font-medium transition-all hover:bg-zinc-800 ${
              activeTab === tab.id ? 'bg-zinc-800 text-emerald-400 shadow-inner' : 'text-zinc-300'
            }`}
          >
            <tab.icon className="w-5 h-5" />
            <span>{tab.label}</span>
          </button>
        ))}
      </nav>

      <div className="p-4 border-t border-zinc-800 text-xs text-zinc-500 flex items-center gap-2">
        <div className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></div>
        Connected to backend-services
      </div>
    </div>
    </div>
  );
}