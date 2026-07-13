import { FaClipboardList, FaCow, FaHeartPulse, FaMapLocationDot, FaSyringe, FaWandMagicSparkles } from "react-icons/fa6";

const featureCards = [
  ["Breed Classification", "AI-assisted identification for supported Indian cattle and buffalo breeds.", FaCow],
  ["Animal Registration", "Digital livestock profiles with owner, location, health, and productivity details.", FaClipboardList],
  ["Health Monitoring", "Clinical observations, treatment status, and lifecycle history in one place.", FaHeartPulse],
  ["Vaccination Tracking", "Immunization events, due dates, and field-level animal care records.", FaSyringe],
  ["Subsidy Guidance", "Scheme information for breed improvement, insurance, dairy, and credit support.", FaWandMagicSparkles],
  ["GIS Support", "Location-linked livestock records for breed and service planning.", FaMapLocationDot]
];

const benefits = [
  "Better breed identification",
  "Improved animal healthcare",
  "Better government scheme access",
  "Digital livestock records"
];

const stack = [
  ["Frontend", "React"],
  ["Backend", "Flask"],
  ["Machine Learning", "TensorFlow"],
  ["Computer Vision", "OpenCV"],
  ["Database", "SQLite/MySQL"]
];

export default function About() {
  return (
    <div className="grid gap-4">
      <section className="relative overflow-hidden rounded-2xl border border-white/70 bg-[linear-gradient(135deg,rgba(23,33,27,0.86),rgba(47,111,78,0.74)),url('https://images.unsplash.com/photo-1527153857715-3908f2bae5e8?auto=format&fit=crop&w=1400&q=80')] bg-cover bg-center p-6 text-white shadow-[0_20px_55px_rgba(31,85,58,0.22)]">
        <p className="text-sm font-semibold uppercase tracking-wide text-green-100">Project Name: Animal Breed Classifier</p>
        <h2 className="mt-2 max-w-4xl text-3xl font-bold sm:text-4xl">AI-powered livestock breed identification and management platform.</h2>
        <p className="mt-4 max-w-3xl text-green-50">
          A professional Smart India Hackathon demonstration platform focused on breed classification, animal records, health management, subsidy guidance, and GIS support.
        </p>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <InfoCard title="Description" text="AI-powered livestock breed identification and management platform." />
        <InfoCard title="Project Focus" text="Primary focus on breed classification, animal records, health management, and subsidy recommendations." />
        <InfoCard title="Impact Area" text="Breed traceability, animal healthcare, subsidy access, and data-driven livestock planning." />
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {featureCards.map(([title, text, Icon]) => (
          <div key={title} className="farm-card transition hover:-translate-y-1 hover:shadow-[0_18px_45px_rgba(47,111,78,0.18)]">
            <div className="grid h-11 w-11 place-items-center rounded-xl bg-leaf/10 text-leaf">
              <Icon className="h-5 w-5" />
            </div>
            <h3 className="mt-4 font-bold text-ink">{title}</h3>
            <p className="mt-2 text-sm leading-6 text-stone-600">{text}</p>
          </div>
        ))}
      </section>

      <section className="panel">
        <h3 className="text-xl font-bold text-ink">Technology Stack</h3>
        <div className="mt-4 grid gap-3 md:grid-cols-2">
          {stack.map(([label, value]) => (
            <div key={label} className="rounded-md border border-stone-200 bg-stone-50 p-4 transition hover:border-leaf/50">
              <div className="text-sm font-semibold text-leaf">{label}</div>
              <div className="mt-1 font-bold text-ink">{value}</div>
            </div>
          ))}
        </div>
      </section>

      <ListCard title="Benefits" items={benefits} />
    </div>
  );
}

function InfoCard({ title, text }) {
  return (
    <div className="panel transition hover:-translate-y-0.5 hover:shadow-md">
      <h3 className="font-bold text-ink">{title}</h3>
      <p className="mt-2 text-sm leading-6 text-stone-600">{text}</p>
    </div>
  );
}

function ListCard({ title, items }) {
  return (
    <section className="panel">
      <h3 className="text-xl font-bold text-ink">{title}</h3>
      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {items.map((item) => (
          <div key={item} className="rounded-md border border-stone-200 bg-white p-3 text-sm font-semibold text-stone-700 transition hover:border-leaf hover:text-leaf">
            {item}
          </div>
        ))}
      </div>
    </section>
  );
}
