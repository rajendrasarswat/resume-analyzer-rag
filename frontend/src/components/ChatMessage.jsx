export default function ChatMessage({ message }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex w-full ${isUser ? "justify-end" : "justify-start"}`}>
      {!isUser && (
        <div
          className="mr-3 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-violet-600/30 text-sm"
          aria-hidden
        >
          AI
        </div>
      )}
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed shadow-md sm:max-w-[78%] ${
          isUser
            ? "bg-gradient-to-br from-violet-600 to-violet-700 text-white"
            : message.isError
              ? "border border-red-900/50 bg-red-950/40 text-red-200"
              : "border border-slate-800/80 bg-slate-900/90 text-slate-100"
        }`}
      >
        {!isUser && message.model && (
          <p className="mb-2 text-[10px] font-medium uppercase tracking-wide text-violet-400/90">
            {message.model}
            {message.isAnimating ? " · typing…" : ""}
          </p>
        )}
        <p className="whitespace-pre-wrap">{message.content}</p>
        {!isUser && message.sources?.length > 0 && !message.isAnimating && (
          <details className="mt-3 border-t border-slate-800 pt-2 text-xs text-slate-500">
            <summary className="cursor-pointer hover:text-violet-400">
              View {message.sources.length} source chunks
            </summary>
            <ul className="mt-2 max-h-32 space-y-2 overflow-y-auto">
              {message.sources.map((s) => (
                <li key={s.rank} className="rounded-lg bg-slate-950/80 p-2 text-slate-400">
                  <span className="text-violet-500">#{s.rank}</span> chunk{" "}
                  {s.chunk_index ?? "—"} · score {s.score}
                </li>
              ))}
            </ul>
          </details>
        )}
      </div>
    </div>
  );
}
