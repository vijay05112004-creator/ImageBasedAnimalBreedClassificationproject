import { Link } from "react-router-dom";
import { FaArrowRight, FaChartLine, FaCow, FaHeartPulse, FaPeopleGroup, FaShieldHeart, FaSyringe } from "react-icons/fa6";
import { allDemoAnimals, dashboardStats } from "../data/demoLivestock";

const iconMap = {
  "Total Animals": FaCow,
  "Total Cattle": FaCow,
  "Total Buffaloes": FaShieldHeart,
  "Vaccinated Animals": FaSyringe,
  "Pending Vaccinations": FaSyringe,
  "Active Breeding Records": FaChartLine,
  "Registered Owners": FaPeopleGroup,
  "Healthy Animals": FaHeartPulse
};

const toneMap = {
  green: "bg-[#e8f5e9] text-leaf",
  blue: "bg-sky-50 text-sky-700",
  amber: "bg-amber-50 text-amber-700",
  red: "bg-red-50 text-red-700",
  violet: "bg-violet-50 text-violet-700"
};

export default function Dashboard() {
  const featuredAnimals = allDemoAnimals.slice(0, 8);

  return (
    <div className="grid gap-4">
      <section className="relative overflow-hidden rounded-2xl border border-white/70 bg-[linear-gradient(135deg,rgba(31,85,58,0.92),rgba(109,154,80,0.72)),url('https://images.unsplash.com/photo-1500595046743-cd271d694d30?auto=format&fit=crop&w=1600&q=85')] bg-cover bg-center p-6 text-white shadow-[0_20px_55px_rgba(31,85,58,0.22)]">
        <div className="max-w-3xl py-6">
          <p className="text-sm font-bold uppercase tracking-wide text-green-100">Animal Breed Classifier</p>
          <h2 className="mt-3 text-3xl font-bold sm:text-4xl">Government-grade livestock intelligence for breed classification and animal records</h2>
          <p className="mt-3 max-w-2xl text-sm leading-6 text-green-50">
            Demonstration dashboard with realistic cattle and buffalo data, vaccination readiness, breeding activity, owner coverage, and health indicators.
          </p>
          <Link to="/breed-classification" className="mt-5 inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2 text-sm font-bold text-leaf shadow-md transition hover:bg-[#f5faf5]">
            Start Breed Classification <FaArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {dashboardStats.map((item) => {
          const Icon = iconMap[item.label] || FaCow;
          return (
            <article key={item.label} className="farm-card transition hover:-translate-y-1 hover:shadow-[0_18px_45px_rgba(47,111,78,0.18)]">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="text-sm font-semibold text-stone-600">{item.label}</div>
                  <div className="mt-2 text-3xl font-bold text-ink">{item.value}</div>
                </div>
                <div className="grid h-11 w-11 place-items-center rounded-xl bg-leaf/10 text-leaf">
                  <Icon className="h-5 w-5" />
                </div>
              </div>
              <div className="mt-4 flex items-center justify-between gap-3">
                <span className={`rounded-full px-3 py-1 text-xs font-bold ${toneMap[item.tone]}`}>{item.indicator}</span>
                <span className="text-xs font-semibold text-stone-500">Demo metric</span>
              </div>
            </article>
          );
        })}
      </section>

      <section className="grid gap-4 lg:grid-cols-[1fr_360px]">
        <div className="panel">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="text-xl font-bold text-ink">Featured Livestock Records</h3>
              <p className="mt-1 text-sm text-stone-600">Sample cattle and buffalo entries prepared for demonstration workflows.</p>
            </div>
            <Link to="/owner-dashboard" className="btn-secondary">View All <FaArrowRight /></Link>
          </div>
          <div className="mt-4 grid gap-3 md:grid-cols-2">
            {featuredAnimals.map((animal) => (
              <article key={animal.id} className="rounded-xl border border-green-100 bg-white/86 p-4 shadow-sm">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h4 className="font-bold text-ink">{animal.breed}</h4>
                    <p className="mt-1 text-xs font-semibold text-stone-500">{animal.id} - {animal.location}</p>
                  </div>
                  <span className="rounded-full bg-[#e8f5e9] px-3 py-1 text-xs font-bold text-leaf">{animal.vaccination}</span>
                </div>
                <div className="mt-4 grid grid-cols-3 gap-2 text-sm">
                  <Mini label="Age" value={animal.age} />
                  <Mini label="Gender" value={animal.gender} />
                  <Mini label="Milk" value={animal.milkYield} />
                </div>
              </article>
            ))}
          </div>
        </div>

        <aside className="panel h-fit">
          <h3 className="text-xl font-bold text-ink">Priority Workflows</h3>
          <div className="mt-4 grid gap-3">
            <QuickLink to="/breed-classification" label="Breed Classification" text="Upload animal image and review prediction confidence." />
            <QuickLink to="/animals/new" label="Animal Registration" text="Create digital animal record with owner and location details." />
            <QuickLink to="/health-records" label="Health Management" text="Record health observations, treatment and field updates." />
            <QuickLink to="/subsidy-recommendations" label="Subsidy Recommendations" text="Guide farmers toward relevant support schemes." />
          </div>
        </aside>
      </section>
    </div>
  );
}

function Mini({ label, value }) {
  return (
    <div className="rounded-lg bg-[#f5faf5] p-2">
      <div className="text-[11px] font-bold uppercase text-stone-500">{label}</div>
      <div className="mt-1 font-semibold text-ink">{value}</div>
    </div>
  );
}

function QuickLink({ to, label, text }) {
  return (
    <Link to={to} className="rounded-xl border border-green-100 bg-white/80 p-4 transition hover:border-leaf hover:shadow-md">
      <div className="flex items-center justify-between gap-3">
        <span className="font-bold text-ink">{label}</span>
        <FaArrowRight className="h-4 w-4 text-leaf" />
      </div>
      <p className="mt-2 text-sm leading-5 text-stone-600">{text}</p>
    </Link>
  );
}
