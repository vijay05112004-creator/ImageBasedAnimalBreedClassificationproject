import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { getApiError } from "../api/client.js";
import { useAuth } from "../state/AuthContext.jsx";

export default function AuthPage() {
  const [mode, setMode] = useState("login");
  const [error, setError] = useState("");
  const { login, register } = useAuth();
  const navigate = useNavigate();

  async function submit(event) {
    event.preventDefault();
    setError("");
    const form = Object.fromEntries(new FormData(event.currentTarget));
    try {
      if (mode === "login") {
        await login(form);
      } else {
        await register(form);
      }
      navigate("/");
    } catch (err) {
      setError(getApiError(err));
    }
  }

  return (
    <div className="grid min-h-screen place-items-center px-4 py-8">
      <form onSubmit={submit} className="panel w-full max-w-md">
        <h1 className="text-2xl font-bold">Animal Breed Classifier</h1>
        <p className="mt-1 text-sm text-stone-600">Admins, FLWs, and animal owners access one secure livestock platform.</p>
        <div className="mt-4 grid grid-cols-2 gap-2">
          <button type="button" onClick={() => setMode("login")} className={mode === "login" ? "btn" : "btn-secondary"}>Login</button>
          <button type="button" onClick={() => setMode("signup")} className={mode === "signup" ? "btn" : "btn-secondary"}>Signup</button>
        </div>
        <div className="mt-4 grid gap-3">
          {mode === "signup" && (
            <>
              <label><span className="label">Name</span><input className="input" name="name" required /></label>
              <label><span className="label">Role</span><select className="input" name="role"><option value="owner">Animal Owner</option><option value="flw">FLW</option><option value="admin">Admin</option></select></label>
            </>
          )}
          <label><span className="label">Email</span><input className="input" name="email" type="email" autoComplete="email" required={mode === "signup"} /></label>
          <label><span className="label">Aadhaar Login</span><input className="input" name="aadhaar_number" inputMode="numeric" pattern="[0-9]{12}" maxLength="12" autoComplete="username" /></label>
          {mode === "signup" && (
            <>
              <label><span className="label">Mobile Number</span><input className="input" name="mobile_number" autoComplete="tel" /></label>
              <label><span className="label">Address</span><textarea className="input" name="address" /></label>
            </>
          )}
          <label><span className="label">Password</span><input className="input" name="password" type="password" required autoComplete={mode === "login" ? "current-password" : "new-password"} /></label>
        </div>
        {error && <p className="mt-3 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
        <button className="btn mt-4 w-full">{mode === "login" ? "Login" : "Create Account"}</button>
      </form>
    </div>
  );
}
