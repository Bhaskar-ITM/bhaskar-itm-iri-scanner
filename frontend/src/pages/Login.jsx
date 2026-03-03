// frontend/src/pages/Login.jsx
import React, { useState, useRef } from "react";
import { useNavigate, Link } from "react-router-dom";
import html2canvas from "html2canvas";
import api from "../api";

export default function Login() {
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const [breaking, setBreaking] = useState(false);
  const containerRef = useRef(null);
  const navigate = useNavigate();

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
    setError("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    try {
      const params = new URLSearchParams();
      params.append("username", form.username);
      params.append("password", form.password);

      const resp = await api.post("/token", params, {
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
      });

      localStorage.setItem("token", resp.data.access_token);

      // Trigger glass break animation
      triggerGlassBreak();
    } catch (err) {
      const data = err.response?.data;
      if (Array.isArray(data?.detail)) {
        setError(data.detail.map((d) => d.msg).join(", "));
      } else {
        setError(data?.detail || "Login failed");
      }
    }
  };

  const triggerGlassBreak = async () => {
    if (!containerRef.current) return;
    setBreaking(true); // hide original content underneath

    // Capture screenshot of the page
    const canvas = await html2canvas(containerRef.current);
    const image = canvas.toDataURL("image/png");

    const breakContainer = document.createElement("div");
    breakContainer.style.position = "fixed";
    breakContainer.style.top = "0";
    breakContainer.style.left = "0";
    breakContainer.style.width = "100%";
    breakContainer.style.height = "100%";
    breakContainer.style.pointerEvents = "none";
    breakContainer.style.overflow = "hidden";
    breakContainer.style.zIndex = "9999";
    document.body.appendChild(breakContainer);

    const rows = 6;
    const cols = 8;
    const pieceWidth = window.innerWidth / cols;
    const pieceHeight = window.innerHeight / rows;

    for (let y = 0; y < rows; y++) {
      for (let x = 0; x < cols; x++) {
        const piece = document.createElement("div");
        piece.style.position = "absolute";
        piece.style.width = `${pieceWidth}px`;
        piece.style.height = `${pieceHeight}px`;
        piece.style.left = `${x * pieceWidth}px`;
        piece.style.top = `${y * pieceHeight}px`;
        piece.style.backgroundImage = `url(${image})`;
        piece.style.backgroundPosition = `-${x * pieceWidth}px -${y * pieceHeight}px`;
        piece.style.backgroundSize = `${window.innerWidth}px ${window.innerHeight}px`;
        piece.style.transition = "transform 1.5s ease-out, opacity 1.5s ease-out";
        breakContainer.appendChild(piece);

        // Random explosion
        const angle = Math.random() * Math.PI * 2;
        const radius = 300 + Math.random() * 300;
        const tx = Math.cos(angle) * radius;
        const ty = Math.sin(angle) * radius;
        const rotate = Math.random() * 720 - 360;

        setTimeout(() => {
          piece.style.transform = `translate(${tx}px, ${ty}px) rotate(${rotate}deg) scale(1.5)`;
          piece.style.opacity = "0";
        }, 50);
      }
    }

    // Delay navigation to next page to let effect complete
    setTimeout(() => {
      navigate("/", { replace: true });
    }, 1600); // match transition duration
  };

  return (
    <div
      ref={containerRef}
      style={{
        minHeight: "100vh",
        display: breaking ? "none" : "flex", // hide page during breaking
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        backgroundColor: "#000",
        color: "#00ff99",
        fontFamily: "monospace",
        overflow: "hidden",
        position: "relative",
      }}
    >
      <style>
        {`
          @keyframes blink {
            0%, 90%, 100% { transform: scaleY(1); }
            95% { transform: scaleY(0.1); }
          }
          @keyframes moveECG {
            0% { transform: translateX(0); }
            100% { transform: translateX(-50%); }
          }
        `}
      </style>

      {/* Page Title */}
      <h1
        style={{
          position: "absolute",
          top: "20px",
          textAlign: "center",
          fontSize: "2rem",
          color: "#00ff99",
          textShadow: "0 0 10px #00ff99, 0 0 20px #00ff99",
        }}
      >
        BSOL Cyber Security Scanner
      </h1>

      {/* Blinking Eyes */}
      <div
        style={{
          display: "flex",
          gap: "50px",
          marginTop: "70px",
          marginBottom: "30px",
        }}
      >
        <div
          style={{
            width: "20px",
            height: "20px",
            backgroundColor: "#00ff99",
            borderRadius: "50%",
            boxShadow: "0 0 15px #00ff99, 0 0 30px #00ff99",
            animation: "blink 5s infinite ease-in-out",
          }}
        ></div>
        <div
          style={{
            width: "20px",
            height: "20px",
            backgroundColor: "#00ff99",
            borderRadius: "50%",
            boxShadow: "0 0 15px #00ff99, 0 0 30px #00ff99",
            animation: "blink 5s infinite ease-in-out",
          }}
        ></div>
      </div>

      {/* Login Card */}
      <div
        style={{
          padding: "2rem",
          borderRadius: "10px",
          border: "1px solid #00ff99",
          width: "100%",
          maxWidth: "400px",
          textAlign: "center",
          boxShadow: "0 0 20px rgba(0, 255, 153, 0.4)",
          background: "rgba(0,0,0,0.6)",
        }}
      >
        <h2 style={{ marginBottom: "1.5rem", textShadow: "0 0 8px #00ff99" }}>
          Please Login
        </h2>

        {error && <p style={{ color: "#ff5555", marginBottom: "1rem" }}>{error}</p>}

        <form
          onSubmit={handleSubmit}
          style={{ display: "flex", flexDirection: "column", gap: "1rem" }}
        >
          <div style={{ display: "flex", flexDirection: "column", gap: "0.25rem" }}>
            <label htmlFor="login-username" style={{ fontSize: "0.85rem", color: "#aaa" }}>
              Username
            </label>
            <input
              id="login-username"
              name="username"
              placeholder="Enter your username"
              value={form.username}
              onChange={handleChange}
              required
              autoComplete="username"
              style={{
                padding: "0.75rem",
                border: "1px solid #00ff99",
                borderRadius: "5px",
                background: "transparent",
                color: "#00ff99",
                outline: "none",
                textAlign: "center",
                boxShadow: "0 0 5px #00ff99",
              }}
            />
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: "0.25rem" }}>
            <label htmlFor="login-password" style={{ fontSize: "0.85rem", color: "#aaa" }}>
              Password
            </label>
            <input
              id="login-password"
              name="password"
              type="password"
              placeholder="Enter your password"
              value={form.password}
              onChange={handleChange}
              required
              autoComplete="current-password"
              style={{
                padding: "0.75rem",
                border: "1px solid #00ff99",
                borderRadius: "5px",
                background: "transparent",
                color: "#00ff99",
                outline: "none",
                textAlign: "center",
                boxShadow: "0 0 5px #00ff99",
              }}
            />
          </div>

          {/* ECG Animated Button */}
          <button
            type="submit"
            style={{
              position: "relative",
              padding: "0.75rem",
              background: "transparent",
              color: "#00ff99",
              border: "1px solid #00ff99",
              borderRadius: "5px",
              cursor: "pointer",
              overflow: "hidden",
              fontWeight: "bold",
              boxShadow: "0 0 10px #00ff99",
            }}
          >
            <svg
              style={{
                position: "absolute",
                top: 0,
                left: 0,
                width: "200%",
                height: "100%",
                animation: "moveECG 2s linear infinite",
                opacity: 0.8,
              }}
              viewBox="0 0 200 50"
              preserveAspectRatio="none"
            >
              <polyline
                fill="none"
                stroke="#00ff99"
                strokeWidth="2"
                points="0,25 10,25 15,15 20,35 25,25 35,25 40,5 45,45 50,25 60,25 65,15 70,35 75,25 85,25 90,10 95,40 100,25 110,25 115,15 120,35 125,25 135,25 140,5 145,45 150,25 160,25 165,15 170,35 175,25 185,25 190,10 195,40 200,25"
              />
            </svg>
            <span style={{ position: "relative", zIndex: 2 }}>Log In</span>
          </button>
        </form>

        <p style={{ marginTop: "1rem" }}>
          Don’t have an account?{" "}
          <Link style={{ color: "#00ff99", textDecoration: "underline" }} to="/register">
            Register here
          </Link>.
        </p>
      </div>
    </div>
  );
}

