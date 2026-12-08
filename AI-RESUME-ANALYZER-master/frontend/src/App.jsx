import { useState } from "react";
import UploadForm from "./components/UploadForm";
import ResultCard from "./components/ResultCard";

const feedbackSections = {
  strengths: "Strengths",
  improvements: "Areas to improve",
  suggested_skills: "Skills to consider",
  ats_suggestions: "ATS recommendations",
  project_suggestions: "Project recommendations",
};

const questionSections = {
  technical: "Technical",
  behavioral: "Behavioral",
  project_based: "Project-based",
  scenario_based: "Scenario-based",
};

export default function App() {
  const [result, setResult] = useState(null);

  return (
    <main className="mx-auto max-w-4xl px-5 py-12 sm:px-8 sm:py-20">
      <header className="mb-10 text-center">
        <h1 className="text-4xl font-bold tracking-tight text-white sm:text-6xl">
          AI Resume Analyzer
        </h1>
        <p className="mx-auto mt-5 max-w-xl text-lg text-slate-300">
          Get resume feedback, recommendations for applicant tracking systems, and interview questions based on your experience.
        </p>
      </header>

      <UploadForm setResult={setResult} />

      <div aria-live="polite">
        {result && (
          <div className="mt-10 space-y-6">
            <ResultCard title="Resume feedback" sections={feedbackSections} content={result.analysis}>
              <label htmlFor="resume-score" className="font-medium text-white">
                Estimated resume score · {result.analysis.score}/100
              </label>
              <meter id="resume-score" className="mt-2 block w-full" min="0" max="100" value={result.analysis.score} />
            </ResultCard>
            <ResultCard title="Interview questions" sections={questionSections} content={result.interview_questions} />
          </div>
        )}
      </div>
    </main>
  );
}
