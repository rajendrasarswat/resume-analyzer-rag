import { useCallback, useRef, useState } from "react";
import { chatWithResume } from "../api/client";
import { animateTypewriter } from "../utils/typewriter";

let messageId = 0;
function nextId() {
  messageId += 1;
  return String(messageId);
}

/**
 * Chat state + RAG messages with typing animation.
 */
export function useChat(resumeId, isResumeReady) {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const cancelTypewriter = useRef(null);

  const sendMessage = useCallback(
    async (question) => {
      const text = question.trim();
      if (!text || !resumeId || !isResumeReady) return;

      setError("");
      setMessages((prev) => [
        ...prev,
        { id: nextId(), role: "user", content: text },
      ]);
      setIsLoading(true);

      const assistantId = nextId();

      try {
        const data = await chatWithResume(resumeId, text, 4);

        setIsLoading(false);

        setMessages((prev) => [
          ...prev,
          {
            id: assistantId,
            role: "assistant",
            content: "",
            isAnimating: true,
            sources: data.sources,
            model: data.model,
          },
        ]);

        if (cancelTypewriter.current) cancelTypewriter.current();

        cancelTypewriter.current = animateTypewriter(
          data.answer,
          (partial) => {
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantId ? { ...m, content: partial } : m
              )
            );
          },
          10,
          () => {
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantId ? { ...m, isAnimating: false } : m
              )
            );
          }
        );
      } catch (err) {
        setIsLoading(false);
        const msg = err instanceof Error ? err.message : "Chat failed";
        setError(msg);
        setMessages((prev) => [
          ...prev,
          {
            id: assistantId,
            role: "assistant",
            content: `Sorry, something went wrong.\n\n${msg}`,
            isError: true,
          },
        ]);
      }
    },
    [resumeId, isResumeReady]
  );

  const clearChat = useCallback(() => {
    if (cancelTypewriter.current) cancelTypewriter.current();
    setMessages([]);
    setError("");
  }, []);

  return { messages, isLoading, error, sendMessage, clearChat };
}
