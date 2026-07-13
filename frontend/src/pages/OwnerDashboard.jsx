import { FaCalendarCheck, FaCow, FaHeartPulse, FaIdCard, FaLocationDot } from "react-icons/fa6";
import { allDemoAnimals } from "../data/demoLivestock";

export default function OwnerDashboard() {
  return (
    <div className="grid gap-4">
      <section className="panel">
        <p className="text-sm font-bold uppercase tracking-wide text-leaf">Owner dashboard</p>
        <h2 className="mt-1 text-3xl font-bold text-ink">Registered Livestock Overview</h2>
        <p className="mt-2 max-w-3xl text-sm leading-6 text-stone-600">
          Demo owner workspace for animal IDs, breed profiles, vaccination state, health status, and milk productivity.
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Summary icon={FaCow} label="Linked Animals" value="20" />
        <Summary icon={FaCalendarCheck} label="Vaccination Complete" value="15" />
        <Summary icon={FaHeartPulse} label="Healthy" value="18" />
        <Summary icon={FaIdCard} label="Digital Records" value="20" />
      </section>

      <section className="panel">
        <h3 className="text-xl font-bold text-ink">Sample Animal Records</h3>
        <div className="mt-4 overflow-x-auto">
          <table className="min-w-[860px] w-full border-separate border-spacing-y-2 text-left text-sm">
            <thead className="text-xs uppercase tracking-wide text-stone-500">
              <tr>
                <th className="px-3 py-2">Animal ID</th>
                <th className="px-3 py-2">Breed</th>
                <th className="px-3 py-2">Age</th>
                <th className="px-3 py-2">Gender</th>
                <th className="px-3 py-2">Milk Yield</th>
                <th className="px-3 py-2">Location</th>
                <th className="px-3 py-2">Status</th>
              </tr>
            </thead>
            <tbody>
              {allDemoAnimals.map((animal) => (
                <tr key={animal.id} className="bg-white/90 shadow-sm">
                  <td className="rounded-l-xl px-3 py-3 font-bold text-ink">{animal.id}</td>
                  <td className="px-3 py-3 font-semibold">{animal.breed}</td>
                  <td className="px-3 py-3 text-stone-600">{animal.age}</td>
                  <td className="px-3 py-3 text-stone-600">{animal.gender}</td>
                  <td className="px-3 py-3 font-semibold text-leaf">{animal.milkYield}</td>
                  <td className="px-3 py-3 text-stone-600"><span className="inline-flex items-center gap-1"><FaLocationDot className="text-leaf" /> {animal.location}</span></td>
                  <td className="rounded-r-xl px-3 py-3">
                    <span className="rounded-full bg-[#e8f5e9] px-3 py-1 text-xs font-bold text-leaf">{animal.health}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

function Summary({ icon: Icon, label, value }) {
  return (
    <div className="farm-card">
      <div className="flex items-center justify-between gap-3">
        <div>
          <div className="text-sm font-semibold text-stone-600">{label}</div>
          <div className="mt-2 text-3xl font-bold text-ink">{value}</div>
        </div>
        <div className="grid h-11 w-11 place-items-center rounded-xl bg-leaf/10 text-leaf">
          <Icon className="h-5 w-5" />
        </div>
      </div>
    </div>
  );
}
