import { useState } from "react";
import { analyzeResume } from "../api/client";

function ScoreRing({ score }) {
  const color =
    score >= 75 ? "text-emerald-400" : score >= 50 ? "text-amber-400" : "text-red-400";
  const stroke =
    score >= 75 ? "#34d399" : score >= 50 ? "#fbbf24" : "#f87171";

  const radius = 52;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="relative mx-auto flex h-36 w-36 items-center justify-center">
      <svg className="-rotate-90" width="144" height="144">
        <circle
          cx="72"
          cy="72"
          r={radius}
          fill="none"
          stroke="#1e293b"
          strokeWidth="10"
        />
        <circle
          cx="72"
          cy="72"
          r={radius}
          fill="none"
          stroke={stroke}
          strokeWidth="10"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          className="transition-all duration-700"
        />
      </svg>
      <div className={`absolute text-center ${color}`}>
        <span className="text-4xl font-bold">{score}</span>
        <p className="text-xs text-slate-500">ATS score</p>
      </div>
    </div>
  );
}

export default function AnalysisPanel({ resumeId, isReady, llmConfigured }) {
  const [status, setStatus] = useState("idle");
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  async function runAnalysis(refresh = false) {
    if (!resumeId) return;
    setStatus("loading");
    setError("");
    try {
      const result = await analyzeResume(resumeId, refresh);
      setData(result);
      setStatus("success");
    } catch (err) {
      setStatus("error");
      setError(err instanceof Error ? err.message : "Analysis failed");
    }
  }

  const disabled = !isReady || !llmConfigured || status === "loading";

  return (
    <div className="flex h-full min-h-0 flex-1 flex-col bg-slate-950">
      <header className="shrink-0 border-b border-slate-800 px-4 py-3">
        <h2 className="text-sm font-semibold text-slate-200">Resume Analysis</h2>
        <p className="text-xs text-slate-500">ATS score · skills · projects · experience</p>
      </header>

      <div className="min-h-0 flex-1 overflow-y-auto p-4">
        {!data && status !== "loading" && (
          <div className="flex min-h-[40vh] flex-col items-center justify-center text-center">
            <p className="max-w-sm text-sm text-slate-500">
              {isReady
                ? "Run AI analysis on your resume. Uses Gemini to extract structured insights."
                : "Upload and prepare your resume first."}
            </p>
            <button
              type="button"
              disabled={disabled}
              onClick={() => runAnalysis(false)}
              className="mt-6 rounded-xl bg-violet-600 px-6 py-3 text-sm font-semibold text-white hover:bg-violet-500 disabled:opacity-50"
            >
              Analyze resume
            </button>
          </div>
        )}

        {status === "loading" && (
          <div className="flex min-h-[40vh] flex-col items-center justify-center gap-3">
            <span className="h-10 w-10 animate-spin rounded-full border-2 border-violet-500 border-t-transparent" />
            <p className="text-sm text-slate-400">Analyzing with Gemini…</p>
          </div>
        )}

        {error && (
          <p className="rounded-lg border border-red-900/50 bg-red-950/40 p-3 text-sm text-red-300">
            {error}
          </p>
        )}

        {data && status === "success" && (
          <div className="mx-auto max-w-3xl space-y-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <p className="text-xs text-slate-500">
                {data.cached ? "Loaded from cache" : "Fresh analysis"} · {data.model}
              </p>
              <button
                type="button"
                onClick={() => runAnalysis(true)}
                disabled={status === "loading"}
                className="text-xs text-violet-400 hover:text-violet-300"
              >
                Re-run analysis
              </button>
            </div>

            <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
              <ScoreRing score={data.ats_score} />
              {data.ats_feedback?.length > 0 && (
                <div className="mt-6">
                  <h3 className="text-sm font-medium text-slate-300">ATS tips</h3>
                  <ul className="mt-2 list-inside list-disc space-y-1 text-sm text-slate-400">
                    {data.ats_feedback.map((tip, i) => (
                      <li key={i}>{tip}</li>
                    ))}
                  </ul>
                </div>
              )}
            </section>

            <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
              <h3 className="text-sm font-medium text-slate-300">Skills</h3>
              <div className="mt-3 flex flex-wrap gap-2">
                {data.skills?.length ? (
                  data.skills.map((skill) => (
                    <span
                      key={skill}
                      className="rounded-full bg-violet-600/20 px-3 py-1 text-xs text-violet-300"
                    >
                      {skill}
                    </span>
                  ))
                ) : (
                  <p className="text-sm text-slate-500">No skills extracted.</p>
                )}
              </div>
            </section>

            <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
              <h3 className="text-sm font-medium text-slate-300">Projects</h3>
              <div className="mt-3 space-y-3">
                {data.projects?.length ? (
                  data.projects.map((p, i) => (
                    <div
                      key={i}
                      className="rounded-xl border border-slate-800 bg-slate-950/80 p-4"
                    >
                      <p className="font-medium text-slate-200">{p.name}</p>
                      {p.description && (
                        <p className="mt-1 text-sm text-slate-400">{p.description}</p>
                      )}
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-slate-500">No projects found.</p>
                )}
              </div>
            </section>

            <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
              <h3 className="text-sm font-medium text-slate-300">Experience summary</h3>
              <p className="mt-3 text-sm leading-relaxed text-slate-400 whitespace-pre-wrap">
                {data.experience_summary}
              </p>
            </section>
          </div>
        )}
      </div>

      {data && (
        <div className="shrink-0 border-t border-slate-800 p-4">
          <button
            type="button"
            disabled={disabled}
            onClick={() => runAnalysis(true)}
            className="w-full rounded-xl border border-slate-700 py-2.5 text-sm text-slate-300 hover:bg-slate-900 disabled:opacity-50"
          >
            Refresh analysis
          </button>
        </div>
      )}
    </div>
  );
}
