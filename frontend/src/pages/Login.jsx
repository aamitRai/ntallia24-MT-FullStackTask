import React, { useState } from "react";
import { useAuth } from "../AuthContext.jsx";

export default function Login() {
  const { login, register } = useAuth();
  const [email, setEmail] = useState("");
  const [pw, setPw] = useState("");
  const [mode, setMode] = useState("login");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setErr("");
    setLoading(true);
    try {
      if (mode === "register") {
        await register(email, pw);
      }
      await login(email, pw);
    } catch (e) {
      setErr(e.message || "Error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="wrap">
      <h1>AI ToDo</h1>
      <form onSubmit={submit} className="card">
        <label>Email</label>
        <input value={email} onChange={(e)=>setEmail(e.target.value)} />
        <label>Password</label>
        <input type="password" value={pw} onChange={(e)=>setPw(e.target.value)} />
        {err && <p className="err">{err}</p>}
        <button type="submit" disabled={loading}>
          {loading ? "Loading..." : (mode === "login" ? "Login" : "Register & Login")}
        </button>
        <p className="hint">
          {mode === "login" ? (
            <a onClick={()=>setMode("register")}>Need an account?</a>
          ) : (
            <a onClick={()=>setMode("login")}>Have an account?</a>
          )}
        </p>
      </form>
    </div>
  );
}
