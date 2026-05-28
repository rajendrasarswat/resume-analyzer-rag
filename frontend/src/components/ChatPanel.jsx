import { useEffect, useRef } from "react";
import ChatInput from "./ChatInput";
import ChatMessage from "./ChatMessage";
import TypingIndicator from "./TypingIndicator";

export default function ChatPanel({
  messages,
  isLoading,
  isReady,
  error,
  onSend,
  onClear,
}) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <main className="flex h-full min-h-0 flex-1 flex-col bg-slate-950">
      <header className="flex shrink-0 items-center justify-between border-b border-slate-800/80 bg-slate-950/90 px-4 py-3 backdrop-blur">
        <div>
          <h2 className="text-sm font-semibold text-slate-200">Resume Chat</h2>
          <p className="text-xs text-slate-500">Powered by RAG + Gemini</p>
        </div>
        {messages.length > 0 && (
          <button
            type="button"
            onClick={onClear}
            className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs text-slate-400 transition hover:border-slate-600 hover:text-slate-200"
          >
            Clear chat
          </button>
        )}
      </header>

      {error && (
        <div className="shrink-0 border-b border-red-900/40 bg-red-950/30 px-4 py-2 text-xs text-red-300">
          {error}
        </div>
      )}

      <div className="min-h-0 flex-1 overflow-y-auto px-4 py-6">
        {messages.length === 0 && !isLoading && (
          <div className="flex min-h-[40vh] flex-col items-center justify-center text-center">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-violet-600/20 text-3xl">
              📄
            </div>
            <h3 className="mt-6 text-lg font-medium text-slate-200">
              {isReady ? "Ready to chat" : "Upload your resume"}
            </h3>
            <p className="mt-2 max-w-md text-sm text-slate-500">
              {isReady
                ? "Ask about skills, experience, or job fit. Every answer is grounded in your PDF via retrieval."
                : "Use the sidebar to upload a PDF. We will extract, chunk, embed, and index it automatically."}
            </p>
          </div>
        )}

        <div className="mx-auto flex w-full max-w-3xl flex-col gap-5">
          {messages.map((m) => (
            <ChatMessage key={m.id} message={m} />
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="rounded-2xl border border-slate-800 bg-slate-900 shadow-lg">
                <TypingIndicator />
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>
      </div>

      <ChatInput
        onSend={onSend}
        disabled={!isReady || isLoading}
        showSuggestions={messages.length === 0 && isReady}
      />
    </main>
  );
}
