import { useEffect, useMemo, useRef, useState } from "react";
import { FaCircleCheck, FaCloudArrowUp, FaCow, FaGaugeHigh, FaImage, FaLeaf, FaSeedling } from "react-icons/fa6";
import api, { getApiError } from "../api/client";

export default function BreedClassification() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [modelStatus, setModelStatus] = useState(null);
  const inputRef = useRef(null);

  const confidence = useMemo(() => {
    if (!result?.confidence && result?.confidence !== 0) return "";
    return `${Number(result.confidence).toFixed(1)}%`;
  }, [result]);

  const topPredictions = useMemo(() => {
    if (result?.top_predictions?.length) return result.top_predictions;
    return Object.entries(result?.breed_probabilities || {})
      .map(([breed, value]) => ({ breed, confidence: Number(value || 0), animal: result?.species || result?.animal || "Unknown" }))
      .sort((a, b) => b.confidence - a.confidence)
      .slice(0, 5);
  }, [result]);

  useEffect(() => {
    let cancelled = false;
    api.get("/status")
      .then((response) => {
        if (!cancelled) setModelStatus(response.data);
      })
      .catch((err) => {
        console.error("Model status error:", err.response?.data || err);
        if (!cancelled) setModelStatus({ model_loaded: false, error: getApiError(err) });
      });
    return () => {
      cancelled = true;
    };
  }, []);

  function selectFile(nextFile) {
    if (!nextFile) return;
    setFile(nextFile);
    setResult(null);
    setError("");
    setPreview(URL.createObjectURL(nextFile));
  }

  async function predictBreed() {
    if (!file) {
      setError("Please upload an animal image first.");
      return;
    }
    const formData = new FormData();
    formData.append("image", file);
    setLoading(true);
    setError("");
    try {
      const response = await api.post("/predict-breed", formData);
      console.log("Breed prediction:", response.data);
      setResult(response.data);
      setModelStatus(response.data);
    } catch (err) {
      console.error("Breed prediction error:", err.response?.data || err);
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="breed-vision-page grid gap-4 xl:grid-cols-[minmax(0,1fr)_430px]">
      <section className="panel breed-hero overflow-hidden">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-white/80">AI Breed Classification</p>
            <h2 className="mt-1 text-3xl font-bold text-white">Animal Breed Vision</h2>
            <p className="mt-2 max-w-2xl text-sm font-medium text-white/82">Dynamic cow and buffalo breed recognition with confidence, metadata, and ranked alternatives.</p>
          </div>
          <button className="btn-secondary border-white/50 bg-white/92" type="button" onClick={() => inputRef.current?.click()}>
            <FaImage /> Choose Image
          </button>
        </div>
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <span className={`rounded-md px-2.5 py-1 text-xs font-bold ${
            (modelStatus?.model_loaded || result?.model_loaded)
              ? "bg-green-50 text-green-700"
              : "bg-amber-50 text-amber-700"
          }`}>
            {(modelStatus?.model_loaded || result?.model_loaded)
              ? `Model Ready - ${modelStatus?.model_used || result?.model_used || "EfficientNetB3"}`
              : modelStatus?.error || modelStatus?.message || "Loading model..."}
          </span>
          {(modelStatus?.model_loaded || result?.model_loaded) && (
            <span className="text-xs font-semibold text-green-50">
              {modelStatus?.training_date || result?.training_date || "Training date unavailable"} · {(modelStatus?.breeds || result?.breeds || []).length || modelStatus?.class_count || "0"} breeds
            </span>
          )}
          {modelStatus?.message && <span className="text-xs font-semibold text-amber-700">{modelStatus.message}</span>}
        </div>

        <div
          className={`upload-card mt-5 grid min-h-[390px] place-items-center rounded-xl border-2 border-dashed p-4 transition ${
            dragging ? "is-dragging border-white bg-white/28" : "border-white/55 bg-white/20"
          }`}
          onDragOver={(event) => {
            event.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(event) => {
            event.preventDefault();
            setDragging(false);
            selectFile(event.dataTransfer.files?.[0]);
          }}
        >
          {preview ? (
            <img src={preview} alt="Uploaded animal preview" className="max-h-[500px] w-full rounded-xl object-contain shadow-lg ring-1 ring-white/45" />
          ) : (
            <div className="text-center text-white">
              <div className="mx-auto grid h-16 w-16 place-items-center rounded-xl bg-white text-leaf shadow-sm">
                <FaCloudArrowUp className="h-8 w-8" />
              </div>
              <p className="mt-4 font-semibold">Drag and drop an image here</p>
              <p className="mt-1 text-sm text-white/78">JPG, PNG, WebP, BMP, or camera uploads are supported.</p>
            </div>
          )}
        </div>

        <input
          ref={inputRef}
          className="hidden"
          type="file"
          accept="image/*"
          onChange={(event) => selectFile(event.target.files?.[0])}
        />

        {error && <div className="mt-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>}

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <button className="btn min-w-[150px]" type="button" disabled={!file || loading} onClick={predictBreed}>
            {loading ? (
              <span className="inline-flex items-center gap-2">
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />
                Predicting
              </span>
            ) : (
              <><FaGaugeHigh /> Predict Breed</>
            )}
          </button>
          {file && <span className="rounded-md bg-white/82 px-2.5 py-1 text-sm font-semibold text-ink">{file.name}</span>}
        </div>
      </section>

      <aside className="panel h-fit bg-white/88">
        <h3 className="flex items-center gap-2 text-lg font-bold text-ink"><FaCircleCheck className="text-leaf" /> Prediction Results</h3>
        {!result ? (
          <p className="mt-3 text-sm text-stone-600">Results will appear here after prediction.</p>
        ) : (
          <div className="mt-4 grid gap-4">
            <div className="prediction-card overflow-hidden rounded-xl bg-[linear-gradient(135deg,rgba(30,84,58,0.92),rgba(102,143,56,0.78)),url('https://images.unsplash.com/photo-1500595046743-cd271d694d30?auto=format&fit=crop&w=900&q=80')] bg-cover bg-center p-4 text-white shadow-md">
              <img src={result.breed_image || preview} alt="Predicted breed" className="mb-4 h-36 w-full rounded-xl object-cover ring-1 ring-white/40" />
              <div className="mb-8 flex flex-wrap gap-2">
                <Badge icon={<FaCow />} label={result.animal || result.species || "Unknown Animal"} />
                <Badge icon={<FaLeaf />} label={result.breed || "Unknown Breed"} />
              </div>
              <div className="text-sm text-green-50">Predicted Breed</div>
              <div className="mt-1 text-3xl font-bold">{result.breed || "Breed not confidently identified"}</div>
              <div className="mt-2 text-sm font-semibold text-green-50">Confidence: {confidence}</div>
            </div>
            <Progress label="Overall Confidence" value={result.confidence} />
            <TopPredictionGraph predictions={topPredictions} />
            <ResultRow label="Model Status" value={result.model_loaded ? "Model Ready" : (result.error || modelStatus?.error || "Loading model...")} />
            <ResultRow label="Model Used" value={result.model_used || result.source} />
            <ResultRow label="Training Date" value={result.training_date || modelStatus?.training_date} />
            <ResultRow label="Prediction Time" value={result.prediction_time_ms ? `${result.prediction_time_ms} ms` : "Unknown"} />
            <ResultRow label="Animal" value={result.animal || result.species} />
            <ResultRow label="Breed" value={result.breed} />
            <ResultRow label="Scientific Name" value={result.scientific_name} />
            <ResultRow label="Origin State" value={result.origin} />
            <ResultRow label="Native State" value={result.native_state} />
            <ResultRow label="Milk Yield" value={result.milk_yield} />
            <ResultRow label="Average Weight" value={result.average_weight} />
            <ResultRow label="Climate" value={result.climate} />
            <ResultRow label="Purpose" value={result.purpose} />
            {result.message && <p className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm font-semibold text-amber-800">{result.message}</p>}
            <div>
              <div className="flex items-center gap-2 text-sm font-semibold text-stone-700"><FaSeedling className="text-leaf" /> Breed Description</div>
              <p className="mt-1 text-sm text-stone-600">{result.description}</p>
            </div>
            <div>
              <div className="text-sm font-semibold text-stone-700">Breed Characteristics</div>
              <div className="mt-2 flex flex-wrap gap-2">
                {result.characteristics?.map((item) => (
                  <span key={item} className="rounded-md bg-stone-100 px-2.5 py-1 text-xs font-semibold text-stone-700">
                    {item}
                  </span>
                ))}
              </div>
            </div>
            <div>
              <div className="text-sm font-semibold text-stone-700">Interesting Facts</div>
              <div className="mt-2 grid gap-2">
                {(result.facts || result.interesting_facts || []).map((item) => (
                  <div key={item} className="rounded-xl bg-[#eef7df] px-3 py-2 text-sm text-stone-700">{item}</div>
                ))}
                {(!(result.facts || result.interesting_facts) || (result.facts || result.interesting_facts).length === 0) && (
                  <div className="rounded-xl bg-stone-100 px-3 py-2 text-sm text-stone-600">Facts appear when the prediction maps confidently to a known breed.</div>
                )}
              </div>
            </div>
          </div>
        )}
      </aside>
    </div>
  );
}

function Badge({ icon, label }) {
  return (
    <span className="inline-flex max-w-full items-center gap-2 rounded-full bg-white/90 px-3 py-1 text-xs font-bold text-leaf">
      {icon}
      <span className="truncate">{label}</span>
    </span>
  );
}

function ResultRow({ label, value }) {
  return (
    <div className="flex items-center justify-between gap-3 border-b border-stone-100 pb-3">
      <span className="text-sm text-stone-600">{label}</span>
      <span className="text-right text-sm font-semibold text-ink">{value}</span>
    </div>
  );
}

function Progress({ label, value }) {
  const number = Number(value || 0);
  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-sm">
        <span className="font-semibold text-stone-700">{label}</span>
        <span className="font-bold text-leaf">{formatPercent(number)}</span>
      </div>
      <div className="h-2.5 overflow-hidden rounded-full bg-stone-100">
        <div className="h-full rounded-full bg-gradient-to-r from-leaf to-[#86a83e] transition-all" style={{ width: `${Math.max(0, Math.min(100, number))}%` }} />
      </div>
    </div>
  );
}

function TopPredictionGraph({ predictions }) {
  if (!predictions?.length) return null;
  return (
    <div>
      <div className="mb-2 text-sm font-semibold text-stone-700">Top 5 Predictions</div>
      <div className="grid gap-2">
        {predictions.map((item) => (
          <div key={`${item.animal}-${item.breed}`} className="grid gap-1">
            <div className="flex items-center justify-between gap-2 text-xs">
              <span className="font-semibold text-ink">{item.breed}</span>
              <span className="text-stone-600">{formatPercent(item.confidence)}</span>
            </div>
            <div className="h-2.5 overflow-hidden rounded-full bg-stone-100">
              <div className="h-full rounded-full bg-gradient-to-r from-[#246b4a] to-[#d0a340]" style={{ width: `${Math.max(0, Math.min(100, Number(item.confidence || 0)))}%` }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function formatPercent(value) {
  if (value === null || value === undefined || value === "") return "Unknown";
  return `${Number(value).toFixed(1)}%`;
}
