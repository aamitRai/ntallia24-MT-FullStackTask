import React, { useEffect, useMemo, useRef, useState } from "react";
import { useAuth } from "../AuthContext.jsx";
import { authHeader } from "../api.js";

export default function Dashboard() {
  const { token, logout, API } = useAuth();
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState("");
  const [due, setDue] = useState("");
  const [priority, setPriority] = useState("medium");
  const [status, setStatus] = useState("todo");
  const [summary, setSummary] = useState({ day: "", week: "" });
  const [live, setLive] = useState({ open: 0, due_today: 0, overdue: 0, clients: 0 });
  const wsRef = useRef(null);

  // load tasks
  async function load() {
    const r = await fetch(`${API}/api/tasks`, { headers: { ...authHeader(token) } });
    const j = await r.json();
    setTasks(j);
  }

  async function addTask(e) {
    e.preventDefault();
    const r = await fetch(`${API}/api/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeader(token) },
      body: JSON.stringify({ title, due_date: due || null, priority, status, tags: [] })
    });
    if (r.ok) {
      setTitle(""); setDue(""); setPriority("medium"); setStatus("todo");
      await load();
    }
  }

  async function delTask(id) {
    await fetch(`${API}/api/tasks/${id}`, { method: "DELETE", headers: { ...authHeader(token) } });
    await load();
  }

  async function daySummary() {
    const today = new Date().toISOString().slice(0,10);
    const r = await fetch(`${API}/api/ai/summary/day?date=${today}`, {
      method: "POST",
      headers: { ...authHeader(token) }
    });
    const j = await r.json();
    setSummary(s => ({ ...s, day: j.text }));
  }

  async function weekSummary() {
    const today = new Date();
    const monday = new Date(today);
    const day = monday.getDay();
    const diff = monday.getDate() - day + (day === 0 ? -6 : 1);
    monday.setDate(diff);
    const iso = monday.toISOString().slice(0,10);
    const r = await fetch(`${API}/api/ai/summary/week?start=${iso}`, {
      method: "POST",
      headers: { ...authHeader(token) }
    });
    const j = await r.json();
    setSummary(s => ({ ...s, week: j.text }));
  }

  useEffect(() => { load(); }, []);

  // websocket: send a ping each 5s, expect server to reply
  useEffect(() => {
    const u = new URL(`${API.replace("http", "ws")}/ws/activity`);
    u.searchParams.set("token", token);
    const sock = new WebSocket(u);
    wsRef.current = sock;
    let t = null;

    sock.onmessage = (ev) => {
      try { setLive(JSON.parse(ev.data)); } catch {}
    };
    sock.onopen = () => {
      t = setInterval(() => { try { sock.send("ping"); } catch {} }, 5000);
    };
    sock.onclose = () => { if (t) clearInterval(t); };
    return () => { if (t) clearInterval(t); try { sock.close(); } catch {} };
  }, [token]);

  return (
    <div className="wrap">
      <div className="bar">
        <h2>Dashboard</h2>
        <button onClick={logout}>Logout</button>
      </div>

      <div className="grid">
        <div className="card">
          <h3>New Task</h3>
          <form onSubmit={addTask} className="grid2">
            <input placeholder="Title" value={title} onChange={e=>setTitle(e.target.value)} required />
            <input type="date" value={due} onChange={e=>setDue(e.target.value)} />
            <select value={priority} onChange={e=>setPriority(e.target.value)}>
              <option>low</option><option>medium</option><option>high</option>
            </select>
            <select value={status} onChange={e=>setStatus(e.target.value)}>
              <option>todo</option><option>in_progress</option><option>done</option>
            </select>
            <button type="submit">Add</button>
          </form>
        </div>

        <div className="card">
          <h3>Live Activity</h3>
          <p>Open: {live.open}</p>
          <p>Due today: {live.due_today}</p>
          <p>Overdue: {live.overdue}</p>
          <p>Clients: {live.clients}</p>
        </div>

        <div className="card span2">
          <h3>Tasks</h3>
          <ul className="list">
            {tasks.map(t => (
              <li key={t.id}>
                <b>{t.title}</b> &nbsp;
                <small>prio {t.priority} · {t.status} · {t.due_date || "-"}</small>
                <button onClick={()=>delTask(t.id)} className="danger">Delete</button>
              </li>
            ))}
          </ul>
        </div>

        <div className="card">
          <h3>Summary (Day)</h3>
          <button onClick={daySummary}>Generate</button>
          <pre className="mono">{summary.day}</pre>
        </div>

        <div className="card">
          <h3>Summary (Week)</h3>
          <button onClick={weekSummary}>Generate</button>
          <pre className="mono">{summary.week}</pre>
        </div>
      </div>
    </div>
  );
}
