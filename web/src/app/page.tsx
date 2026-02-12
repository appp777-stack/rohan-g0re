"use client";

import { useState, useCallback, useRef, useEffect } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type PlateResult = {
  text: string;
  confidence: number;
};

type ImageResult = {
  filename: string;
  plates: PlateResult[];
  imageBase64: string;
  image_base64?: string;
};

export default function Home() {
  const [files, setFiles] = useState<File[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [results, setResults] = useState<ImageResult[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const resultsRef = useRef<HTMLElement>(null);

  useEffect(() => {
    if (results?.length) {
      resultsRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [results]);

  const handleFileChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files;
    if (!selected?.length) return;
    setFiles(Array.from(selected));
    setResults(null);
    setError(null);
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!files.length) {
      setError("Please select at least one image.");
      return;
    }
    setIsProcessing(true);
    setError(null);
    try {
      const formData = new FormData();
      files.forEach((f) => formData.append("files", f));
      const res = await fetch(`${API_URL}/api/upload-and-process`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        const detail = Array.isArray(err.detail) ? err.detail[0]?.msg : err.detail;
        throw new Error(detail || `Request failed: ${res.status}`);
      }
      const data = await res.json();
      const resultsList = data?.results ?? data;
      if (Array.isArray(resultsList)) {
        setResults(resultsList);
      } else {
        setError("Unexpected response format from server.");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Processing failed.");
    } finally {
      setIsProcessing(false);
    }
  };

  const reset = useCallback(() => {
    setFiles([]);
    setResults(null);
    setError(null);
  }, []);

  return (
    <main className="min-h-screen">
      {/* Hero */}
      <header className="relative overflow-hidden border-b border-smoke">
        <div className="absolute inset-0 bg-gradient-to-b from-white via-paper to-smoke/30" />
        <div className="relative max-w-5xl mx-auto px-6 py-16 md:py-24 text-center">
          <h1 className="font-editorial text-6xl md:text-8xl font-semibold tracking-tight text-ink">
            PLATE-E-FIED
          </h1>
          <p className="font-editorial mt-6 text-2xl md:text-3xl text-charcoal font-light tracking-wide max-w-2xl mx-auto italic">
            AI-powered license plate detection
          </p>
          <p className="mt-4 text-slate text-sm tracking-[0.2em] uppercase font-lemon font-medium">
            Upload · Detect · Report
          </p>
        </div>
      </header>

      {/* Upload section */}
      <section className="max-w-2xl mx-auto px-6 -mt-4 relative z-10">
        <form
          onSubmit={handleSubmit}
          className="bg-white border border-smoke rounded-sm shadow-[0_4px_24px_-4px_rgba(0,0,0,0.08)] p-8"
        >
          <div className="border-2 border-dashed border-mist rounded-sm p-8 text-center transition-all hover:border-slate hover:bg-paper/50">
            <input
              type="file"
              accept="image/jpeg,image/jpg,image/png,image/webp,image/bmp"
              multiple
              onChange={handleFileChange}
              disabled={isProcessing}
              className="hidden"
              id="file-upload"
            />
            <label
              htmlFor="file-upload"
              className="cursor-pointer block"
            >
              <span className="text-5xl font-editorial text-charcoal block font-light">＋</span>
              <p className="mt-6 font-lemon text-lg font-medium text-charcoal uppercase tracking-wider">
                {files.length
                  ? `${files.length} file(s) selected`
                  : "Choose images or drag here"}
              </p>
              <p className="mt-2 text-xs text-pewter font-lemon tracking-[0.15em] uppercase">
                JPG · PNG · WebP · BMP
              </p>
            </label>
          </div>

          {error && (
            <p className="mt-4 text-charcoal/90 text-sm text-center font-lemon">{error}</p>
          )}

          <div className="mt-6 pt-6 border-t border-smoke flex gap-4 justify-center flex-wrap shrink-0">
            <button
              type="submit"
              disabled={isProcessing || !files.length}
              className="px-10 py-4 rounded-sm font-lemon font-medium text-sm tracking-widest uppercase shrink-0 transition-all disabled:cursor-not-allowed bg-ink text-white hover:bg-charcoal disabled:bg-mist disabled:text-graphite disabled:hover:bg-silver"
            >
              {isProcessing ? "Processing…" : "Detect Plates"}
            </button>
            {results && (
              <button
                type="button"
                onClick={reset}
                className="px-8 py-4 rounded-sm border border-charcoal text-charcoal font-lemon font-medium text-sm tracking-widest uppercase hover:bg-charcoal hover:text-white transition-all shrink-0"
              >
                Upload New
              </button>
            )}
          </div>
        </form>
      </section>

      {/* Results */}
      {results && results.length > 0 && (
        <section ref={resultsRef} className="max-w-4xl mx-auto px-6 py-20">
          <h2 className="font-editorial text-3xl font-semibold text-ink mb-12 text-center tracking-tight">
            Results
          </h2>
          <div className="space-y-16">
            {results.map((r) => (
              <article
                key={r.filename}
                className="bg-white border border-smoke rounded-sm shadow-[0_4px_24px_-4px_rgba(0,0,0,0.08)] overflow-hidden"
              >
                <div className="aspect-video relative bg-smoke/30">
                  <img
                    src={r.imageBase64 ?? r.image_base64}
                    alt={r.filename}
                    className="w-full h-full object-contain"
                  />
                </div>
                <div className="p-8 border-t border-smoke">
                  <p className="text-xs text-pewter font-lemon tracking-[0.2em] uppercase mb-6">
                    {r.filename}
                  </p>
                  {r.plates.length > 0 ? (
                    <div className="flex flex-wrap gap-4">
                      {r.plates.map((p, i) => (
                        <div
                          key={i}
                          className="flex items-center gap-6 border border-charcoal rounded-sm px-8 py-5"
                        >
                          <span className="font-editorial text-3xl font-semibold text-ink tracking-wider">
                            {p.text || "—"}
                          </span>
                          <span className="text-xs text-pewter font-lemon tracking-[0.15em] uppercase">
                            {(p.confidence * 100).toFixed(0)}% confidence
                          </span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-pewter font-editorial italic">
                      No license plates detected
                    </p>
                  )}
                </div>
              </article>
            ))}
          </div>
        </section>
      )}
    </main>
  );
}
