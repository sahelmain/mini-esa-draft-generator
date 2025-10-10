import { useState } from "react";
import axios from "axios";
import { Download, MapPin, Loader2, FileText } from "lucide-react";

const API_BASE_URL = "http://localhost:8000";
const DEFAULT_ADDRESS = "5810 W Flagler St, Miami, FL 33144, USA";

function App() {
  const [address, setAddress] = useState(DEFAULT_ADDRESS);
  const [radius, setRadius] = useState("0.5");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [pdfUrl, setPdfUrl] = useState<string | null>(null);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setIsLoading(true);
    setError("");
    setPdfUrl(null);

    try {
      const response = await axios.post(
        `${API_BASE_URL}/generate-report`,
        {
          address,
          radiusMiles: radius ? parseFloat(radius) : undefined,
        },
        { responseType: "blob" }
      );

      const url = window.URL.createObjectURL(new Blob([response.data]));
      setPdfUrl(url);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to generate report. Please try again."
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-100">
      <header className="bg-slate-900 text-white shadow-md">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-5">
          <div className="flex items-center gap-3">
            <FileText className="h-7 w-7 text-cyan-400" />
            <div>
              <h1 className="text-xl font-semibold">Mini ESA Draft Generator</h1>
              <p className="text-sm text-slate-300">
                AI-assisted Phase I ESA executive summary reports
              </p>
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-6 py-8">
        <section className="mb-8 rounded-2xl bg-white p-6 shadow">
          <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-slate-900">
            <MapPin className="h-5 w-5 text-cyan-500" />
            Generate a report
          </h2>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Site address
              </label>
              <input
                type="text"
                value={address}
                onChange={(event) => setAddress(event.target.value)}
                className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm shadow-sm focus:border-cyan-500 focus:outline-none focus:ring focus:ring-cyan-200"
                placeholder="Enter an address"
                required
              />
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-sm font-medium text-slate-700">
                  Radius (miles)
                </label>
                <input
                  type="number"
                  step="0.1"
                  min="0.1"
                  value={radius}
                  onChange={(event) => setRadius(event.target.value)}
                  className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm shadow-sm focus:border-cyan-500 focus:outline-none focus:ring focus:ring-cyan-200"
                />
                <p className="mt-1 text-xs text-slate-500">
                  Default is 0.5 miles. Increase to capture a wider screening area.
                </p>
              </div>
            </div>

            {error && (
              <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                {error}
              </div>
            )}

            <div className="flex items-center gap-3">
              <button
                type="submit"
                disabled={isLoading}
                className="inline-flex items-center gap-2 rounded-lg bg-cyan-600 px-4 py-2 text-sm font-medium text-white shadow hover:bg-cyan-700 focus:outline-none focus:ring focus:ring-cyan-200 disabled:cursor-not-allowed disabled:opacity-70"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" /> Generating…
                  </>
                ) : (
                  <>
                    <FileText className="h-4 w-4" /> Generate report
                  </>
                )}
              </button>

              {pdfUrl && (
                <a
                  href={pdfUrl}
                  download="mini-esa-report.pdf"
                  className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-100 focus:outline-none focus:ring focus:ring-slate-200"
                >
                  <Download className="h-4 w-4" /> Download latest PDF
                </a>
              )}
            </div>
          </form>
        </section>

        <section className="rounded-2xl border border-dashed border-slate-300 bg-white p-6 text-sm text-slate-600 shadow-sm">
          <h3 className="mb-2 font-semibold text-slate-900">How it works</h3>
          <p className="mb-4">
            This interface sends your input to the FastAPI backend, which geocodes the address,
            fetches EPA Facility Registry Service records, optionally enriches the narrative with OpenAI,
            and returns a 1–2 page PDF executive summary.
          </p>
          <ul className="list-disc space-y-1 pl-5 text-xs text-slate-500">
            <li>Backend must be running locally on <code>http://localhost:8000</code>.</li>
            <li>Set <code>OPENAI_API_KEY</code> before starting the backend to enable AI-generated copy.</li>
            <li>The download link always reflects the most recent successful generation.</li>
          </ul>
        </section>
      </main>
    </div>
  );
}

export default App;
