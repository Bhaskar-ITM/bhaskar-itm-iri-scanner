import React, { useState } from "react";
import api from "../api";
import { useNavigate } from "react-router-dom";

export default function Register(){
  const [u, setU] = useState("");
  const [p, setP] = useState("");
  const [msg, setMsg] = useState("");
  const nav = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    try {
      await api.post("/register", { username: u, password: p });
      setMsg("Registered. You can login.");
      setTimeout(()=>nav("/login"), 1000);
    } catch (err) {
      setMsg("Failed to register");
    }
  };

  return (
    <div style={{height:"100vh", display:"flex", alignItems:"center", justifyContent:"center"}}>
      <div className="card" style={{width:360}}>
        <h2>Register</h2>
        <form onSubmit={submit}>
          <div style={{marginBottom: "12px"}}>
            <label htmlFor="register-username" style={{display:"block", marginBottom:"4px", fontSize:"0.85rem"}}>
              Username
            </label>
            <input id="register-username" placeholder="Choose a username" value={u} onChange={e=>setU(e.target.value)} autoComplete="username" />
          </div>
          <div style={{marginBottom: "12px"}}>
            <label htmlFor="register-password" style={{display:"block", marginBottom:"4px", fontSize:"0.85rem"}}>
              Password
            </label>
            <input id="register-password" placeholder="Create a password" type="password" value={p} onChange={e=>setP(e.target.value)} autoComplete="new-password" />
          </div>
          <button type="submit">Register</button>
        </form>
        {msg && <p role={msg.includes("Failed") ? "alert" : "status"}>{msg}</p>}
      </div>
    </div>
  );
}
