import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import api, { getApiError } from "../api/client";

const tabs = ["vaccination", "breeding", "health"];

export default function Records() {
  const location = useLocation();
  const [tab, setTab] = useState("vaccination");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (location.pathname.includes("breeding")) setTab("breeding");
    if (location.pathname.includes("health")) setTab("health");
    if (location.pathname.includes("vaccination")) setTab("vaccination");
  }, [location.pathname]);

  async function submit(event) {
    event.preventDefault();
    setMessage("");
    setError("");
    const data = Object.fromEntries(new FormData(event.currentTarget));
    setSaving(true);
    try {
      console.log("Saving record...", tab, data);
      await api.post(`/${tab}`, data);
      setMessage(`${tab} record saved`);
      event.currentTarget.reset();
    } catch (err) {
      console.error(err);
      setError(getApiError(err));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="panel">
      <div className="flex flex-wrap gap-2">
        {tabs.map((item) => (
          <button key={item} type="button" onClick={() => setTab(item)} className={tab === item ? "btn" : "btn-secondary"}>
            {item[0].toUpperCase() + item.slice(1)}
          </button>
        ))}
      </div>
      <form onSubmit={submit} className="mt-4 grid gap-3 md:grid-cols-2">
        {tab === "vaccination" && <VaccinationFields />}
        {tab === "breeding" && <BreedingFields />}
        {tab === "health" && <HealthFields />}
        <div className="md:col-span-2">
          <button className="btn" disabled={saving}>{saving ? "Saving..." : "Save Record"}</button>
          {message && <span className="ml-3 text-sm font-semibold text-green-700">{message}</span>}
          {error && <div className="mt-3 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>}
        </div>
      </form>
    </div>
  );
}

function VaccinationFields() {
  return (
    <>
      <Field name="animal_id" label="Animal ID" required />
      <Field name="vaccine_name" label="Vaccine Name" required />
      <Field name="vaccine_type" label="Vaccine Type" required />
      <Field name="date_administered" label="Date Administered" type="date" required />
      <Field name="batch_number" label="Batch Number" />
      <Field name="veterinarian" label="Veterinarian" />
      <Field name="next_due_date" label="Next Due Date" type="date" />
      <Area name="notes" label="Notes" />
    </>
  );
}

function BreedingFields() {
  return (
    <>
      <Field name="female_animal_id" label="Female Animal ID" required />
      <Field name="male_animal_id" label="Male Animal ID" />
      <Field name="breeding_date" label="Breeding Date" type="date" required />
      <label><span className="label">Method</span><select className="input" name="method"><option>Natural</option><option>Artificial Insemination</option></select></label>
      <Field name="technician_name" label="Technician Name" />
      <Field name="expected_delivery_date" label="Expected Delivery Date" type="date" />
      <Field name="ai_details" label="AI Details" />
      <Area name="notes" label="Notes" />
    </>
  );
}

function HealthFields() {
  return (
    <>
      <Field name="animal_id" label="Animal ID" required />
      <Field name="issue_type" label="Health Issue Type" required />
      <Field name="date_reported" label="Date Reported" type="date" required />
      <Field name="veterinarian" label="Veterinarian" />
      <Area name="symptoms" label="Symptoms" required />
      <Area name="treatment_given" label="Treatment Given" />
      <Area name="notes" label="Notes" />
    </>
  );
}

function Field({ label, name, ...props }) {
  return <label><span className="label">{label}</span><input className="input" name={name} {...props} /></label>;
}

function Area({ label, name, ...props }) {
  return <label><span className="label">{label}</span><textarea className="input" name={name} {...props} /></label>;
}
