// main.jsx
import React from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App";
import "./styles.css";

const tokenCheck = () => {
  const token = localStorage.getItem("token");
  if (!token && window.location.pathname !== "/login" && window.location.pathname !== "/register") {
    window.location.href = "/login"; // force reload to login
  }
};

// Initial check
tokenCheck();

// Listen to back/forward button
window.addEventListener("popstate", tokenCheck);

createRoot(document.getElementById("root")).render(
  <BrowserRouter>
    <App />
  </BrowserRouter>
);

