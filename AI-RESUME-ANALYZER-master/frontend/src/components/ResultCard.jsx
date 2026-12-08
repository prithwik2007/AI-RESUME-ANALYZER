export default function ResultCard({ title, sections, content, children }) {
  const hasItems = Object.keys(sections).some((key) => content[key].length > 0);

  return (
    <section className="rounded-3xl border border-slate-700 bg-slate-900/80 p-6 sm:p-8">
      <h2 className="mb-5 text-2xl font-semibold text-white">{title}</h2>
      {children}
      {!hasItems && <p className="mt-4 text-slate-300">No items were suggested.</p>}
      <div className="space-y-5">
        {Object.entries(sections).map(([key, label]) => (
          content[key].length > 0 && (
            <div key={key} className="mt-5">
              <h3 className="font-semibold text-blue-300">{label}</h3>
              <ul className="mt-2 list-disc space-y-2 pl-5 text-slate-300 wrap-anywhere">
                {content[key].map((item, index) => <li key={index}>{item}</li>)}
              </ul>
            </div>
          )
        ))}
      </div>
    </section>
  );
}
