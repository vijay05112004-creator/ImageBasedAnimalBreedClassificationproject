import { useRef, useState } from "react";
import api, { getApiError } from "../api/client";

export default function AnimalRegistration() {
  const formRef = useRef(null);
  const [prediction, setPrediction] = useState(null);
  const [success, setSuccess] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isPredicting, setIsPredicting] = useState(false);

  async function predict(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    setError("");
    setIsPredicting(true);
    const body = new FormData();
    body.append("image", file);
    try {
      const { data } = await api.post("/predict", body);
      setPrediction(data);
    } catch (apiError) {
      console.error("Animal image prediction error:", apiError);
      setError(getApiError(apiError));
    } finally {
      setIsPredicting(false);
    }
  }

  async function submit(event) {
    event.preventDefault();
    setSuccess("");
    setError("");
    const formElement = event.currentTarget;
    const form = new FormData(formElement);
    if (prediction?.canonical_breed) {
      form.set("breed", prediction.canonical_breed);
      form.set("confidence_score", prediction.confidence);
    }

    const requiredFields = {
      animal_id: "Animal ID",
      species: "Species",
      breed: "Breed"
    };
    for (const [field, label] of Object.entries(requiredFields)) {
      if (!String(form.get(field) || "").trim()) {
        setError(`${label} is required`);
        return;
      }
    }

    console.log("Animal registration form data:", Object.fromEntries(
      [...form.entries()].map(([key, value]) => [
        key,
        value instanceof File ? { name: value.name, size: value.size, type: value.type } : value
      ])
    ));

    setIsSubmitting(true);
    try {
      const { data } = await api.post("/animals", form);
      console.log("Animal registration API response:", data);
      setPrediction(null);
      setSuccess(data.message || "Animal registered successfully");
      formRef.current?.reset();
    } catch (apiError) {
      console.error("Animal registration API error:", apiError.response?.data || apiError);
      setError(getApiError(apiError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form ref={formRef} onSubmit={submit} className="grid gap-4">
      <section className="panel">
        <h2 className="font-bold">Animal Registration</h2>
        <div className="mt-4 grid gap-3 md:grid-cols-3">
          <Field name="animal_id" label="Animal ID" required />
          <Field name="owner_user_id" label="Owner User ID" type="number" />
          <Field name="species" label="Species" as="select" options={["Cow", "Buffalo"]} required />
          <Field name="breed" label="Breed" required />
          <Field name="gender" label="Gender" as="select" options={["Female", "Male"]} />
          <Field name="date_of_birth" label="Date of Birth" type="date" />
          <Field name="color" label="Color" />
          <Field name="district" label="District" />
          <Field name="latitude" label="Latitude" type="number" step="any" />
          <Field name="longitude" label="Longitude" type="number" step="any" />
          <label className="md:col-span-3"><span className="label">Physical Marks</span><textarea className="input" name="physical_marks" /></label>
        </div>
      </section>
      <section className="panel">
        <h2 className="font-bold">Image Upload and AI Prediction</h2>
        <input className="input mt-3" name="image" type="file" accept="image/*" onChange={predict} disabled={isSubmitting} />
        {isPredicting && <p className="mt-2 text-sm text-stone-600">Analyzing image...</p>}
        {prediction && (
          <div className="mt-3 grid gap-2 rounded-md bg-milk p-3 sm:grid-cols-2">
            <div><span className="text-sm text-stone-600">Breed</span><div className="font-bold">{prediction.breed}</div></div>
            <div><span className="text-sm text-stone-600">Confidence</span><div className="font-bold">{prediction.confidence}%</div></div>
            <div className="h-2 rounded-full bg-stone-200 sm:col-span-2">
              <div className="h-2 rounded-full bg-clay" style={{ width: `${Math.min(prediction.confidence || 0, 100)}%` }} />
            </div>
          </div>
        )}
      </section>
      {success && <div className="rounded-md bg-green-50 px-3 py-2 text-sm text-green-700">{success}</div>}
      {error && <div className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>}
      <button
        type="submit"
        className="btn flex w-fit items-center gap-2"
        disabled={isSubmitting}
        onClick={() => console.log("Register Animal button clicked")}
      >
        {isSubmitting && <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" aria-hidden="true" />}
        {isSubmitting ? "Registering..." : "Register Animal"}
      </button>
    </form>
  );
}

function Field({ label, name, as, options = [], ...props }) {
  if (as === "select") {
    return <label><span className="label">{label}</span><select className="input" name={name} {...props}>{options.map((item) => <option key={item}>{item}</option>)}</select></label>;
  }
  return <label><span className="label">{label}</span><input className="input" name={name} {...props} /></label>;
}
