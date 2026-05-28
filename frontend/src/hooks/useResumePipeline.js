import { useCallback, useState } from "react";
import {
  chunkResume,
  embedResume,
  extractResumeText,
  indexResume,
  uploadResume,
} from "../api/client";

const STEPS = ["upload", "extract", "chunk", "embed", "index"];

/**
 * Manages resume upload + RAG indexing pipeline (Phases 2–6).
 */
export function useResumePipeline() {
  const [resumeId, setResumeId] = useState(null);
  const [filename, setFilename] = useState(null);
  const [stepStatus, setStepStatus] = useState({});
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState("");

  const setStep = (step, status) => {
    setStepStatus((prev) => ({ ...prev, [step]: status }));
  };

  const isReady = stepStatus.index === "success";

  const runFullPipeline = useCallback(async (file) => {
    if (!file) return;
    setIsRunning(true);
    setError("");
    setStepStatus({});

    try {
      setStep("upload", "loading");
      const upload = await uploadResume(file);
      setResumeId(upload.resume_id);
      setFilename(upload.filename);
      setStep("upload", "success");

      setStep("extract", "loading");
      await extractResumeText(upload.resume_id);
      setStep("extract", "success");

      setStep("chunk", "loading");
      await chunkResume(upload.resume_id);
      setStep("chunk", "success");

      setStep("embed", "loading");
      await embedResume(upload.resume_id);
      setStep("embed", "success");

      setStep("index", "loading");
      await indexResume(upload.resume_id);
      setStep("index", "success");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Pipeline failed";
      setError(msg);
      setStepStatus((prev) => {
        const next = { ...prev };
        for (const s of STEPS) {
          if (next[s] === "loading") next[s] = "error";
        }
        return next;
      });
    } finally {
      setIsRunning(false);
    }
  }, []);

  return {
    resumeId,
    filename,
    stepStatus,
    isRunning,
    isReady,
    error,
    runFullPipeline,
    STEPS,
  };
}
