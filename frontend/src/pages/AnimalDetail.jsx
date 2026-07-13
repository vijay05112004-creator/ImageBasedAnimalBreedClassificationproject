import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api, { getApiError } from "../api/client";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000/api";

export default function AnimalDetail() {
  const { animalId } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function fetchAnimal() {
    setLoading(true);
    setError("");
    try {
      console.log("Fetching animal...", animalId);
      const res = await api.get(`/animals/${animalId}`);
      setData(res.data);
    } catch (err) {
      console.error(err);
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchAnimal();
  }, [animalId]);

  if (loading) return <div className="panel">Loading animal...</div>;
  if (error) {
    return (
      <section className="panel">
        <h2 className="text-lg font-bold text-ink">Unable to load animal</h2>
        <div className="mt-3 rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-800">
          <div className="font-semibold">Reason:</div>
          <div className="mt-1">{error}</div>
        </div>
        <button type="button" onClick={fetchAnimal} className="btn mt-4">Retry</button>
      </section>
    );
  }
  const { animal, timeline = [], schemes = [] } = data;
  return (
    <div className="grid gap-4 lg:grid-cols-[1fr_360px]">
      <section className="panel">
        <h2 className="text-xl font-bold">{animal.animal_id}</h2>
        <div className="mt-3 grid gap-3 sm:grid-cols-3">
          <Info label="Breed" value={animal.breed} />
          <Info label="Species" value={animal.species} />
          <Info label="Gender" value={animal.gender} />
          <Info label="Owner" value={animal.owner?.name} />
          <Info label="District" value={animal.district} />
          <Info label="AI Confidence" value={`${animal.confidence_score || 0}%`} />
        </div>
        <a className="btn mt-4" href={`${API_BASE_URL}/reports/passport/${animal.animal_id}`}>Export Digital Passport PDF</a>
      </section>
      <section className="panel">
        <h2 className="font-bold">Subsidy Recommendations</h2>
        <div className="mt-3 grid gap-2">
          {schemes.map((scheme) => (
            <div key={scheme.id} className="rounded-md border border-stone-200 p-3">
              <div className="font-semibold">{scheme.name}</div>
              <div className="text-sm text-stone-600">{scheme.amount}</div>
              <span className={`mt-2 inline-block rounded-md px-2 py-1 text-xs font-bold ${scheme.eligible ? "bg-green-100 text-green-700" : "bg-amber-100 text-amber-700"}`}>
                {scheme.eligible ? "Eligible" : "Check Criteria"}
              </span>
            </div>
          ))}
        </div>
      </section>
      <section className="panel lg:col-span-2">
        <h2 className="font-bold">Lifecycle Timeline</h2>
        <div className="mt-4 grid gap-3">
          {timeline.map((event) => (
            <div key={event.id} className="border-l-4 border-leaf bg-milk px-4 py-3">
              <div className="font-semibold">{event.title}</div>
              <div className="text-xs uppercase text-stone-500">{event.event_type} · {new Date(event.event_date).toLocaleDateString()}</div>
              <div className="mt-1 text-sm text-stone-700">{event.description}</div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function Info({ label, value }) {
  return <div><div className="text-xs uppercase text-stone-500">{label}</div><div className="font-semibold">{value || "N/A"}</div></div>;
}
