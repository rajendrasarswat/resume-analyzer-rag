import { useEffect, useState } from "react";
import AnalysisPanel from "../components/AnalysisPanel";
import ChatPanel from "../components/ChatPanel";
import Sidebar from "../components/Sidebar";
import { getLlmStatus } from "../api/client";
import { useChat } from "../hooks/useChat";
import { useResumePipeline } from "../hooks/useResumePipeline";

export default function HomePage() {
  const [llmStatus, setLlmStatus] = useState(null);
  const [activeTab, setActiveTab] = useState("chat");
  const pipeline = useResumePipeline();
  const chatReady = pipeline.isReady && llmStatus?.configured;
  const chat = useChat(pipeline.resumeId, chatReady);

  useEffect(() => {
    getLlmStatus()
      .then(setLlmStatus)
      .catch(() => setLlmStatus({ configured: false, message: "Backend offline" }));
  }, []);

  function handleFileSelect(file) {
    chat.clearChat();
    pipeline.runFullPipeline(file);
  }

  const tabClass = (tab) =>
    `flex-1 py-2.5 text-sm font-medium transition ${
      activeTab === tab
        ? "border-b-2 border-violet-500 text-violet-300"
        : "text-slate-500 hover:text-slate-300"
    }`;

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-slate-950 lg:flex-row">
      <Sidebar
        filename={pipeline.filename}
        stepStatus={pipeline.stepStatus}
        isRunning={pipeline.isRunning}
        isReady={pipeline.isReady}
        error={pipeline.error}
        onFileSelect={handleFileSelect}
        llmStatus={llmStatus}
      />

      <div className="flex min-h-0 flex-1 flex-col">
        <nav className="flex shrink-0 border-b border-slate-800 bg-slate-950 lg:hidden">
          <button type="button" className={tabClass("chat")} onClick={() => setActiveTab("chat")}>
            Chat
          </button>
          <button
            type="button"
            className={tabClass("analysis")}
            onClick={() => setActiveTab("analysis")}
          >
            Analysis
          </button>
        </nav>

        <div className="hidden min-h-0 flex-1 lg:flex">
          <div className="flex min-h-0 flex-1 flex-col border-r border-slate-800">
            <div className="border-b border-slate-800 px-4 py-2 text-center text-xs font-medium text-violet-400">
              Chat
            </div>
            <ChatPanel
              messages={chat.messages}
              isLoading={chat.isLoading}
              isReady={chatReady}
              error={chat.error}
              onSend={chat.sendMessage}
              onClear={chat.clearChat}
            />
          </div>
          <div className="flex min-h-0 w-[42%] max-w-xl flex-col xl:w-[38%]">
            <div className="border-b border-slate-800 px-4 py-2 text-center text-xs font-medium text-violet-400">
              Analysis
            </div>
            <AnalysisPanel
              resumeId={pipeline.resumeId}
              isReady={pipeline.isReady}
              llmConfigured={llmStatus?.configured}
            />
          </div>
        </div>

        <div className="min-h-0 flex-1 lg:hidden">
          {activeTab === "chat" ? (
            <ChatPanel
              messages={chat.messages}
              isLoading={chat.isLoading}
              isReady={chatReady}
              error={chat.error}
              onSend={chat.sendMessage}
              onClear={chat.clearChat}
            />
          ) : (
            <AnalysisPanel
              resumeId={pipeline.resumeId}
              isReady={pipeline.isReady}
              llmConfigured={llmStatus?.configured}
            />
          )}
        </div>
      </div>
    </div>
  );
}
