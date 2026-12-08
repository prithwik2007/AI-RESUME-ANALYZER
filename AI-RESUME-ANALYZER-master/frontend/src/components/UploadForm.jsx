import { useRef, useState } from "react";
import axios from "axios";

const MAX_FILE_BYTES = 10 * 1024 * 1024;

export default function UploadForm({ setResult }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState("");
  const input = useRef(null);

  function chooseFile(candidate) {
    if (loading || !candidate) return;
    setResult(null);
    if (!/\.(pdf|docx)$/i.test(candidate.name)) {
      setFile(null);
      setError("Choose a PDF or DOCX resume.");
      return;
    }
    if (candidate.size > MAX_FILE_BYTES || candidate.size === 0) {
      setFile(null);
      setError("Choose a nonempty resume up to 10 MB.");
      return;
    }
    setFile(candidate);
    setError("");
  }

  async function submit(event) {
    event.preventDefault();
    if (!file || loading) return;

    setLoading(true);
    setError("");
    setResult(null);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const { data } = await axios.post("/api/analyze", formData, { timeout: 120_000 });
      setResult(data);
    } catch (requestError) {
      const detail = requestError.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Could not analyze the resume. Check that the server is running and try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={submit} className="space-y-5 text-center" aria-busy={loading}>
      <div
        className={`rounded-3xl border-2 border-dashed p-8 sm:p-12 ${dragActive ? "border-blue-400 bg-blue-950" : "border-slate-600 bg-slate-900/80"}`}
        onDragOver={(event) => {
          event.preventDefault();
          if (!loading) setDragActive(true);
        }}
        onDragLeave={(event) => {
          if (!event.currentTarget.contains(event.relatedTarget)) setDragActive(false);
        }}
        onDrop={(event) => {
          event.preventDefault();
          setDragActive(false);
          chooseFile(event.dataTransfer.files[0]);
        }}
      >
        <p className="text-xl font-medium text-white">Drop your resume here</p>
        <p className="mt-2 text-sm text-slate-300">PDF (including scans) or DOCX, up to 10 MB</p>
        <input
          ref={input}
          type="file"
          accept=".pdf,.docx"
          hidden
          disabled={loading}
          onChange={(event) => {
            chooseFile(event.target.files[0]);
            event.target.value = "";
          }}
        />
        <button type="button" onClick={() => input.current.click()} disabled={loading}
          className="mt-5 rounded-full border border-slate-600 px-5 py-2 text-white hover:bg-slate-800 disabled:opacity-50">
          {file ? "Change file" : "Browse files"}
        </button>
        {file && <p className="mt-4 text-sm text-blue-200 wrap-anywhere">{file.name}</p>}
      </div>

      <p className="text-sm text-slate-400">Analysis sends extracted resume text or a scanned PDF to Google Gemini.</p>
      {error && <p role="alert" className="text-sm text-red-300">{error}</p>}
      <button type="submit" disabled={loading || !file}
        className="rounded-full bg-blue-600 px-7 py-3 font-semibold text-white hover:bg-blue-500 disabled:cursor-not-allowed disabled:bg-slate-700">
        {loading ? "Analyzing resume…" : "Analyze resume"}
      </button>
    </form>
  );
}
