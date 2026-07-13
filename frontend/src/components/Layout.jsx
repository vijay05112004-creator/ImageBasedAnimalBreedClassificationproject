import { NavLink, Outlet } from "react-router-dom";
import { FaCircleInfo, FaCow, FaHeartPulse, FaHouseChimney, FaLandmark, FaMap, FaRightFromBracket, FaShieldHeart, FaSyringe, FaUserTie } from "react-icons/fa6";
import { useAuth } from "../state/AuthContext.jsx";

const links = [
  ["Breed Classification", "/breed-classification", FaCow],
  ["Animal Registration", "/animals/new", FaCow],
  ["Health Records", "/health-records", FaHeartPulse],
  ["Vaccination", "/vaccination", FaSyringe],
  ["Breeding", "/breeding", FaShieldHeart],
  ["Owner Dashboard", "/owner-dashboard", FaUserTie],
  ["GIS Map", "/map", FaMap],
  ["Subsidy Recommendations", "/subsidy-recommendations", FaLandmark],
  ["About", "/about", FaCircleInfo]
];

export default function Layout() {
  const { user, logout } = useAuth();
  return (
    <div className="min-h-screen">
      <header className="border-b border-white/70 bg-white/80 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-3">
            <div className="grid h-11 w-11 place-items-center rounded-xl bg-leaf text-white shadow-md">
              <FaCow className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-ink">Animal Breed Classifier</h1>
              <p className="text-xs text-stone-600">AI breed recognition and livestock management platform</p>
            </div>
          </div>
          <div className="flex items-center gap-3 text-sm">
            <NavLink to="/" className="hidden items-center gap-2 rounded-lg border border-green-100 bg-white px-3 py-2 font-semibold text-ink shadow-sm transition hover:border-leaf hover:text-leaf sm:inline-flex">
              <FaHouseChimney /> Dashboard
            </NavLink>
            <span className="rounded-md bg-milk px-3 py-1 font-semibold capitalize">{user?.role}</span>
            <button className="btn-secondary" onClick={logout}><FaRightFromBracket /> Logout</button>
          </div>
        </div>
      </header>
      <div className="mx-auto grid max-w-7xl gap-4 px-4 py-4 lg:grid-cols-[260px_1fr]">
        <nav className="panel h-fit lg:sticky lg:top-4">
          <div className="grid gap-1">
            {links.map(([label, to, Icon]) => (
              <NavLink
                key={to}
                to={to}
                end={to === "/"}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold transition ${isActive ? "bg-leaf text-white shadow-sm" : "text-stone-700 hover:bg-[#eef7df] hover:text-leaf"}`
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                {label}
              </NavLink>
            ))}
          </div>
        </nav>
        <main>
          <Outlet />
        </main>
      </div>
      <footer className="mx-auto max-w-7xl px-4 pb-6 text-center text-xs font-semibold text-stone-500">
        Animal Breed Classifier - AI-powered livestock breed identification and management platform.
      </footer>
    </div>
  );
}
