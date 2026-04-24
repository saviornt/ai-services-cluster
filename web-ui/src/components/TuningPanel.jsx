export default function TuningPanel() {
  return (
    <div className="h-full border border-zinc-700 rounded-3xl bg-zinc-900/60 p-8 panel-border">
    <div className="flex-1 p-8 overflow-auto">
      <h2 className="text-3xl font-semibold mb-8">Model Tuning</h2>
      
      <div className="bg-zinc-900 border border-zinc-700 rounded-3xl p-8">
        <h3 className="font-medium mb-6">Fine-tuning &amp; Training</h3>
        
        <div className="text-zinc-400">
          Fine-tuning interface coming in next iteration.<br />
          This panel will support LoRA, full fine-tuning, dataset management, etc.
        </div>

        <div className="mt-12 text-sm text-zinc-500">
          Status: <span className="text-emerald-400 font-medium">{status}</span>
        </div>
      </div>
    </div>
    </div>
  );
}