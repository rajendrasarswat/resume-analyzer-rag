const STEP_LABELS = {
  upload: "Upload PDF",
  extract: "Extract text",
  chunk: "Chunk text",
  embed: "Embeddings",
  index: "Vector index",
};

function StepIcon({ status }) {
  if (status === "success")
    return (
      <span className="flex h-5 w-5 items-center justify-center rounded-full bg-emerald-500/20 text-xs text-emerald-400">
        ✓
      </span>
    );
  if (status === "loading")
    return (
      <span className="flex h-5 w-5 items-center justify-center">
        <span className="h-3 w-3 animate-spin rounded-full border-2 border-violet-500 border-t-transparent" />
      </span>
    );
  if (status === "error")
    return (
      <span className="flex h-5 w-5 items-center justify-center rounded-full bg-red-500/20 text-xs text-red-400">
        ✗
      </span>
    );
  return <span className="h-5 w-5 rounded-full border border-slate-700" />;
}

export default function Sidebar({
  filename,
  stepStatus,
  isRunning,
  isReady,
  error,
  onFileSelect,
  llmStatus,
}) {
  return (
    <aside className="flex w-full shrink-0 flex-col border-b border-slate-800 bg-slate-900 lg:h-screen lg:w-72 lg:border-b-0 lg:border-r xl:w-80">
      <div className="border-b border-slate-800 p-5">
        <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-violet-400">
          Phase 12
        </p>
        <h1 className="mt-1 text-xl font-bold tracking-tight text-white">
          Resume Analyzer
        </h1>
        <p className="mt-1 text-xs text-slate-500">AI RAG · ChatGPT-style UI</p>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        <label
          className={`block cursor-pointer rounded-xl border-2 border-dashed p-5 text-center transition ${
            isRunning
              ? "border-violet-500/50 bg-violet-950/20"
              : "border-slate-700 bg-slate-950/50 hover:border-violet-500 hover:bg-slate-900"
          }`}
        >
          <input
            type="file"
            accept=".pdf,application/pdf"
            className="hidden"
            disabled={isRunning}
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) onFileSelect(file);
            }}
          />
          <span className="text-2xl">📎</span>
          <p className="mt-2 text-sm font-medium text-slate-200">
            {filename || "Upload resume PDF"}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {isRunning ? "Processing…" : "Click or drop file · max 5MB"}
          </p>
        </label>

        <ul className="mt-5 space-y-1.5">
          {Object.entries(STEP_LABELS).map(([key, label]) => (
            <li
              key={key}
              className="flex items-center justify-between rounded-lg bg-slate-950/80 px-3 py-2.5 text-sm"
            >
              <span className="text-slate-400">{label}</span>
              <StepIcon status={stepStatus[key]} />
            </li>
          ))}
        </ul>

        {isReady && (
          <div className="mt-4 rounded-xl border border-emerald-800/50 bg-emerald-950/30 px-4 py-3 text-center">
            <p className="text-sm font-medium text-emerald-400">Ready to chat</p>
            <p className="mt-1 text-xs text-emerald-600">Use the panel on the right →</p>
          </div>
        )}

        {error && (
          <p className="mt-4 rounded-lg border border-red-900/50 bg-red-950/40 p-3 text-xs leading-relaxed text-red-300">
            {error}
          </p>
        )}
      </div>

      <div className="border-t border-slate-800 p-4 text-xs text-slate-600">
        <p>
          Gemini:{" "}
          {llmStatus?.configured ? (
            <span className="text-emerald-500">{llmStatus.model}</span>
          ) : (
            <span className="text-amber-500">Add GOOGLE_API_KEY to backend/.env</span>
          )}
        </p>
      </div>
    </aside>
  );
}
