import React, { createContext, useContext, useState, useEffect } from "react";

const AuthCtx = createContext(null);
const API = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export function AuthProvider({ children }) {
  const [token, setToken] = useState(localStorage.getItem("token") || "");

  useEffect(() => {
    if (token) localStorage.setItem("token", token);
    else localStorage.removeItem("token");
  }, [token]);

  async function login(email, password) {
    const r = await fetch(`${API}/api/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password })
    });
    if (!r.ok) {
      const errorData = await r.json().catch(() => ({}));
      throw new Error(errorData.detail || "Login failed");
    }
    const j = await r.json();
    setToken(j.access_token);
  }

  async function register(email, password) {
    const r = await fetch(`${API}/api/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password })
    });
    if (!r.ok) {
      const errorData = await r.json().catch(() => ({}));
      throw new Error(errorData.detail || "Register failed");
    }
  }

  function logout() { setToken(""); }

  async function me() {
    const r = await fetch(`${API}/api/auth/me`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (!r.ok) throw new Error("Not authorized");
    return r.json();
  }

  return (
    <AuthCtx.Provider value={{ token, login, register, logout, me, API }}>
      {children}
    </AuthCtx.Provider>
  );
}

export function useAuth() {
  return useContext(AuthCtx);
}
