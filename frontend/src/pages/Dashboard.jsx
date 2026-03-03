import React, { useState, useEffect, useRef } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../api";
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement, Title as ChartTitle } from 'chart.js';
import { Pie, Bar } from 'react-chartjs-2';

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement, ChartTitle);

// Scan presets configuration
const SCAN_PRESETS = {
  quick: {
    name: "⚡ Quick Scan",
    description: "Fast discovery scan for basic reconnaissance",
    scan_keys: ["ssl_enum", "aggressive"],
    time: "~5 min"
  },
  standard: {
    name: "🔍 Standard Assessment",
    description: "Balanced security assessment with vulnerability checks",
    scan_keys: ["ssl_enum", "brute", "vuln_exploit", "aggressive"],
    time: "~15 min"
  },
  deep: {
    name: "🔬 Deep Penetration Test",
    description: "Comprehensive security audit with all scan types",
    scan_keys: ["ssl_enum", "brute", "slowloris", "dos", "vuln_exploit", "aggressive"],
    time: "~45 min"
  }
};

// Scan categories
const SCAN_CATEGORIES = {
  discovery: {
    name: "🔎 Discovery",
    scans: [
      { key: "aggressive", name: "Aggressive Scan", desc: "OS detection, version detection, script scanning" }
    ]
  },
  vulnerability: {
    name: "🛡️ Vulnerability",
    scans: [
      { key: "ssl_enum", name: "SSL/TLS Cipher Enumeration", desc: "Check for weak SSL/TLS configurations" },
      { key: "vuln_exploit", name: "Vulnerability & Exploit Scan", desc: "Detect known CVEs and exploitable conditions" }
    ]
  },
  authentication: {
    name: "🔐 Authentication",
    scans: [
      { key: "brute", name: "Brute Force Test", desc: "Test for weak credentials on services" }
    ]
  },
  dos: {
    name: "⚠️ DoS Testing",
    scans: [
      { key: "slowloris", name: "HTTP Slowloris Check", desc: "Test for Slowloris DoS vulnerability" },
      { key: "dos", name: "DoS Vulnerability Scan", desc: "General DoS vulnerability assessment" }
    ]
  }
};

function Dashboard() {
  const navigate = useNavigate();
  const [projectConfigs, setProjectConfigs] = useState({});
  const [configsLoading, setConfigsLoading] = useState(true);
  const [scanForm, setScanForm] = useState({ projectType: "MANUAL", ips: "", scan_keys: [] });
  const [showDropdown, setShowDropdown] = useState(false);
  const [scanResult, setScanResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [scanCode, setScanCode] = useState(null);
  const [progress, setProgress] = useState({ total: 0, completed: 0, progress_percent: 0 });
  const [downloadCode, setDownloadCode] = useState("");
  const [scanHistory, setScanHistory] = useState([]);
  const [activePreset, setActivePreset] = useState(null);
  const [activeTab, setActiveTab] = useState("preset"); // "preset" or "custom"
  const dropdownRef = useRef(null);

  // New states for results viewer and custom nmap
  const [showResultsModal, setShowResultsModal] = useState(false);
  const [resultsData, setResultsData] = useState(null);
  const [resultsLoading, setResultsLoading] = useState(false);
  const [selectedResult, setSelectedResult] = useState(null);
  const [scanDetails, setScanDetails] = useState(null);
  const [customNmap, setCustomNmap] = useState({ target: "", args: "-sV -sC" });
  const [customNmapResult, setCustomNmapResult] = useState(null);
  const [customNmapLoading, setCustomNmapLoading] = useState(false);

  // Summary states
  const [summary, setSummary] = useState(null);
  const [summaryLoading, setSummaryLoading] = useState(false);

  const fetchSummary = async (code) => {
    if (!code) return;
    try {
      setSummaryLoading(true);
      const res = await api.get(`/scan-summary/${code}`);
      setSummary(res.data);
      setSummaryLoading(false);
    } catch (err) {
      console.error("Failed to fetch summary:", err);
      setSummaryLoading(false);
    }
  };

  // Notification system
  const [notification, setNotification] = useState(null); // { type: 'success'|'error'|'warning', message: string }

  const showNotification = (type, message, duration = 5000) => {
    setNotification({ type, message });
    setTimeout(() => setNotification(null), duration);
  };

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) navigate("/login", { replace: true });
  }, [navigate]);

  useEffect(() => {
    setConfigsLoading(true);
    api.get("/project-configs")
      .then(r => {
        setProjectConfigs(r.data.projects || {});
        setConfigsLoading(false);
      })
      .catch(err => {
        console.error("Failed to load project configs:", err);
        showNotification("error", "Failed to load project configurations. Please refresh the page.");
        setConfigsLoading(false);
      });
  }, []);

  // Load scan history from database
  useEffect(() => {
    api.get("/scan-history?limit=20")
      .then(r => {
        const history = (r.data.history || []).map(h => ({
          scan_code: h.scan_code,
          project_type: h.project_type,
          ip_count: h.ip_count,
          scan_count: h.scan_count,
          started_at: h.created_at ? new Date(h.created_at).toLocaleString() : "Unknown",
          status: h.status
        }));
        setScanHistory(history);
      })
      .catch(err => {
        console.error("Failed to load scan history:", err);
      });
  }, []);

  useEffect(() => {
    if (scanForm.projectType !== "MANUAL" && Array.isArray(projectConfigs[scanForm.projectType]?.ips)) {
      setScanForm(f => ({ ...f, ips: projectConfigs[scanForm.projectType].ips.map(item => item.ip) }));
    }
    setShowDropdown(false);
  }, [scanForm.projectType, projectConfigs]);

  useEffect(() => {
    if (!showDropdown) return;
    function handleClickOutside(event) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target) && event.target.id !== "toggle-ip-dropdown-btn") {
        setShowDropdown(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, [showDropdown]);

  useEffect(() => {
    if (!scanCode) return;
    const iv = setInterval(() => {
      api.get(`/progress/scan-code/${scanCode}`).then(r => setProgress(r.data));
    }, 2000);
    return () => clearInterval(iv);
  }, [scanCode]);

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/login", { replace: true });
  };

  const applyPreset = (presetKey) => {
    setActivePreset(presetKey);
    setScanForm(f => ({ ...f, scan_keys: SCAN_PRESETS[presetKey].scan_keys }));
  };

  const handleScanStart = async e => {
    e.preventDefault();

    // Validation
    if (scanForm.scan_keys.length === 0) {
      showNotification("warning", "Please select at least one scan type.");
      return;
    }

    let ipsToScan = [];
    if (scanForm.projectType === "MANUAL") {
      ipsToScan = scanForm.ips.split(",").map(i => i.trim()).filter(Boolean);
      if (ipsToScan.length === 0) {
        showNotification("warning", "Please enter at least one IP address.");
        return;
      }
      // Basic IP validation
      const ipRegex = /^(\d{1,3}\.){3}\d{1,3}$|^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z]{2,})+$/;
      const invalidIps = ipsToScan.filter(ip => !ipRegex.test(ip));
      if (invalidIps.length > 0) {
        showNotification("warning", `Invalid IP/hostname format: ${invalidIps.slice(0, 3).join(", ")}${invalidIps.length > 3 ? "..." : ""}`);
        return;
      }
    } else if (Array.isArray(scanForm.ips)) {
      ipsToScan = scanForm.ips;
    } else if (scanForm.ips) {
      ipsToScan = [scanForm.ips];
    }

    if (ipsToScan.length === 0) {
      showNotification("warning", "Please select at least one target IP.");
      return;
    }

    setLoading(true);
    setProgress({ total: 0, completed: 0, progress_percent: 0 });

    try {
      const payload = { project_type: scanForm.projectType, scan_keys: scanForm.scan_keys, ips: ipsToScan };
      const res = await api.post("/start_scan", payload);
      setScanResult(res.data);
      setScanCode(res.data.scan_code);

      // Add to history
      setScanHistory(prev => [{
        scan_code: res.data.scan_code,
        project_type: scanForm.projectType,
        ip_count: ipsToScan.length,
        scan_count: scanForm.scan_keys.length,
        started_at: new Date().toLocaleString(),
        status: "running"
      }, ...prev.slice(0, 9)]);

      showNotification("success", `Scan started successfully! Code: ${res.data.scan_code}`);
    } catch (err) {
      console.error("Scan start failed:", err);
      showNotification("error", err.response?.data?.detail || "Failed to start scan. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const downloadZip = async code => {
    if (!code) {
      showNotification("warning", "Please enter a scan code.");
      return;
    }
    try {
      showNotification("info", "Preparing download...");
      const token = localStorage.getItem("token");
      const resp = await fetch(`/api/download/scan-code/${code}`, { headers: { Authorization: `Bearer ${token}` } });
      if (!resp.ok) {
        const errorData = await resp.json().catch(() => ({}));
        throw new Error(errorData.detail || "Failed to download");
      }
      const blob = await resp.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a"); a.href = url; a.download = `${code}.zip`;
      document.body.appendChild(a); a.click(); a.remove();
      window.URL.revokeObjectURL(url);
      showNotification("success", "Download started!");
    } catch (err) {
      showNotification("error", "Download failed: " + err.message);
    }
  };

  const downloadDocxReport = async code => {
    if (!code) {
      showNotification("warning", "Please enter a scan code.");
      return;
    }
    try {
      showNotification("info", "Generating DOCX report...");
      const token = localStorage.getItem("token");
      const resp = await fetch(`/api/generate-report/${code}`, { headers: { Authorization: `Bearer ${token}` } });
      if (!resp.ok) {
        const errorData = await resp.json().catch(() => ({ detail: "Failed to generate report" }));
        throw new Error(errorData.detail || "Failed to generate report");
      }
      const blob = await resp.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a"); a.href = url; a.download = `penetration_test_report_${code}.docx`;
      document.body.appendChild(a); a.click(); a.remove();
      window.URL.revokeObjectURL(url);
      showNotification("success", "DOCX report downloaded!");
    } catch (err) {
      showNotification("error", "Report generation failed: " + err.message);
    }
  };

  // View scan results in modal
  const viewResults = async code => {
    if (!code) {
      showNotification("warning", "Please enter a scan code.");
      return;
    }
    fetchSummary(code);
    try {
      setResultsLoading(true);
      const res = await api.get(`/scan-results/${code}`);
      setResultsData(res.data);
      setSelectedResult(res.data.results[0] || null);
      setShowResultsModal(true);
      setResultsLoading(false);
    } catch (err) {
      setResultsLoading(false);
      showNotification("error", "Failed to load results: " + (err.response?.data?.detail || err.message));
    }
  };

  // Fetch scan details (per-scan status)
  const fetchScanDetails = async code => {
    try {
      const res = await api.get(`/scan-details/${code}`);
      setScanDetails(res.data);
    } catch (err) {
      console.error("Failed to fetch scan details:", err);
    }
  };

  // Run custom nmap command
  const runCustomNmap = async e => {
    e.preventDefault();
    if (!customNmap.target.trim()) {
      showNotification("warning", "Please enter a target IP or hostname.");
      return;
    }

    // Basic validation for target
    const targetRegex = /^(\d{1,3}\.){3}\d{1,3}$|^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z]{2,})*$/;
    if (!targetRegex.test(customNmap.target.trim())) {
      showNotification("warning", "Invalid target format. Please enter a valid IP or hostname.");
      return;
    }

    setCustomNmapLoading(true);
    setCustomNmapResult(null);
    showNotification("info", `Running: nmap ${customNmap.args} ${customNmap.target}`);

    try {
      const res = await api.post("/run-custom-scan", {
        target: customNmap.target.trim(),
        command_args: customNmap.args.trim()
      });
      setCustomNmapResult(res.data);
      // Add to history
      setScanHistory(prev => [{
        scan_code: res.data.scan_code,
        project_type: "CUSTOM",
        ip_count: 1,
        scan_count: 1,
        started_at: new Date().toLocaleString(),
        status: res.data.status
      }, ...prev.slice(0, 9)]);
      showNotification("success", "Custom scan completed!");
    } catch (err) {
      showNotification("error", "Custom scan failed: " + (err.response?.data?.detail || err.message));
    } finally {
      setCustomNmapLoading(false);
    }
  };

  const selectedIpObjs = (scanForm.projectType !== "MANUAL" && Array.isArray(scanForm.ips) && Array.isArray(projectConfigs[scanForm.projectType]?.ips))
    ? scanForm.ips.map(ip => projectConfigs[scanForm.projectType].ips.find(i => i.ip === ip)).filter(Boolean)
    : [];

  // Styles
  const styles = {
    page: {
      minHeight: "100vh",
      background: "linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #0a0a0a 100%)",
      padding: "24px",
      fontFamily: "'Inter', 'Segoe UI', sans-serif",
      color: "#e0e0e0"
    },
    header: {
      display: "flex",
      justifyContent: "space-between",
      alignItems: "center",
      marginBottom: "32px",
      padding: "20px 24px",
      background: "rgba(255,255,255,0.03)",
      backdropFilter: "blur(10px)",
      borderRadius: "16px",
      border: "1px solid rgba(255,255,255,0.08)"
    },
    logo: {
      display: "flex",
      alignItems: "center",
      gap: "12px"
    },
    logoIcon: {
      width: "48px",
      height: "48px",
      background: "linear-gradient(135deg, #00ff88 0%, #00aa55 100%)",
      borderRadius: "12px",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      fontSize: "24px"
    },
    title: {
      fontSize: "1.5rem",
      fontWeight: "700",
      background: "linear-gradient(90deg, #00ff88, #00ccff)",
      WebkitBackgroundClip: "text",
      WebkitTextFillColor: "transparent"
    },
    card: {
      background: "rgba(255,255,255,0.03)",
      backdropFilter: "blur(20px)",
      borderRadius: "16px",
      border: "1px solid rgba(255,255,255,0.08)",
      padding: "24px",
      marginBottom: "24px"
    },
    cardTitle: {
      fontSize: "1.25rem",
      fontWeight: "600",
      color: "#fff",
      marginBottom: "20px",
      display: "flex",
      alignItems: "center",
      gap: "10px"
    },
    presetCard: {
      padding: "16px 20px",
      borderRadius: "12px",
      border: "2px solid transparent",
      cursor: "pointer",
      transition: "all 0.2s ease",
      background: "rgba(255,255,255,0.02)"
    },
    presetCardActive: {
      borderColor: "#00ff88",
      background: "rgba(0,255,136,0.1)"
    },
    tabButton: {
      padding: "10px 20px",
      border: "none",
      borderRadius: "8px",
      cursor: "pointer",
      fontWeight: "500",
      fontSize: "0.9rem",
      transition: "all 0.2s ease"
    },
    input: {
      width: "100%",
      padding: "12px 16px",
      borderRadius: "10px",
      border: "1px solid rgba(255,255,255,0.15)",
      background: "rgba(0,0,0,0.3)",
      color: "#fff",
      fontSize: "0.95rem",
      outline: "none",
      transition: "border-color 0.2s ease"
    },
    select: {
      width: "100%",
      padding: "12px 16px",
      borderRadius: "10px",
      border: "1px solid rgba(255,255,255,0.15)",
      background: "rgba(0,0,0,0.5)",
      color: "#fff",
      fontSize: "0.95rem",
      outline: "none"
    },
    primaryButton: {
      padding: "14px 28px",
      background: "linear-gradient(135deg, #00ff88 0%, #00cc6a 100%)",
      color: "#000",
      border: "none",
      borderRadius: "10px",
      fontWeight: "600",
      fontSize: "1rem",
      cursor: "pointer",
      transition: "transform 0.2s ease, box-shadow 0.2s ease",
      boxShadow: "0 4px 20px rgba(0,255,136,0.3)"
    },
    secondaryButton: {
      padding: "12px 20px",
      background: "rgba(0,136,255,0.2)",
      color: "#00aaff",
      border: "1px solid rgba(0,136,255,0.4)",
      borderRadius: "10px",
      fontWeight: "500",
      fontSize: "0.9rem",
      cursor: "pointer",
      transition: "all 0.2s ease"
    },
    progressBar: {
      width: "100%",
      height: "8px",
      background: "rgba(255,255,255,0.1)",
      borderRadius: "10px",
      overflow: "hidden"
    },
    progressFill: {
      height: "100%",
      background: "linear-gradient(90deg, #00ff88, #00ccff)",
      borderRadius: "10px",
      transition: "width 0.5s ease"
    },
    statsGrid: {
      display: "grid",
      gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
      gap: "16px",
      marginBottom: "24px"
    },
    statCard: {
      background: "rgba(255,255,255,0.03)",
      borderRadius: "12px",
      padding: "20px",
      border: "1px solid rgba(255,255,255,0.08)",
      textAlign: "center"
    },
    table: {
      width: "100%",
      borderCollapse: "collapse"
    },
    th: {
      padding: "12px 16px",
      textAlign: "left",
      borderBottom: "1px solid rgba(255,255,255,0.1)",
      color: "#888",
      fontSize: "0.85rem",
      fontWeight: "500",
      textTransform: "uppercase",
      letterSpacing: "0.5px"
    },
    td: {
      padding: "14px 16px",
      borderBottom: "1px solid rgba(255,255,255,0.05)",
      fontSize: "0.9rem"
    },
    badge: {
      padding: "4px 12px",
      borderRadius: "20px",
      fontSize: "0.75rem",
      fontWeight: "500"
    },
    notification: {
      position: "fixed",
      top: "20px",
      right: "20px",
      padding: "16px 24px",
      borderRadius: "12px",
      zIndex: 9999,
      display: "flex",
      alignItems: "center",
      gap: "12px",
      boxShadow: "0 8px 32px rgba(0,0,0,0.3)",
      animation: "slideIn 0.3s ease",
      maxWidth: "400px"
    }
  };

  const notificationStyles = {
    success: { background: "rgba(0,180,100,0.95)", color: "#fff", borderLeft: "4px solid #00ff88" },
    error: { background: "rgba(220,60,60,0.95)", color: "#fff", borderLeft: "4px solid #ff4444" },
    warning: { background: "rgba(200,150,0,0.95)", color: "#fff", borderLeft: "4px solid #ffaa00" },
    info: { background: "rgba(0,120,200,0.95)", color: "#fff", borderLeft: "4px solid #00aaff" }
  };

  return (
    <div style={styles.page}>
      {/* Notification Toast */}
      {notification && (
        <div style={{ ...styles.notification, ...notificationStyles[notification.type] }}>
          <span style={{ fontSize: "1.2rem" }}>
            {notification.type === "success" ? "✅" : notification.type === "error" ? "❌" : notification.type === "warning" ? "⚠️" : "ℹ️"}
          </span>
          <span>{notification.message}</span>
          <button
            onClick={() => setNotification(null)}
            aria-label="Dismiss notification"
            style={{ background: "transparent", border: "none", color: "inherit", cursor: "pointer", padding: "4px", fontSize: "1rem", opacity: 0.7 }}
          >
            ✕
          </button>
        </div>
      )}

      {/* Header */}
      <header style={styles.header}>
        <div style={styles.logo}>
          <div style={styles.logoIcon}>🛡️</div>
          <div>
            <div style={styles.title}>IRI Security Scanner</div>
            <div style={{ color: "#666", fontSize: "0.85rem" }}>Penetration Testing Suite</div>
          </div>
        </div>
        <div style={{ display: "flex", gap: "12px" }}>
          <Link to="/projects" style={{ ...styles.secondaryButton, textDecoration: "none", display: "flex", alignItems: "center", background: "rgba(0,255,136,0.1)", color: "#00ff88", borderColor: "rgba(0,255,136,0.3)" }}>
            ⚙️ Manage Projects
          </Link>
          <button onClick={handleLogout} style={{ ...styles.secondaryButton, background: "rgba(255,80,80,0.15)", color: "#ff6b6b", borderColor: "rgba(255,80,80,0.3)" }}>
            Logout
          </button>
        </div>
      </header>

      {/* Stats Cards */}
      <div style={styles.statsGrid}>
        <div style={styles.statCard}>
          <div style={{ fontSize: "2rem", fontWeight: "700", color: "#00ff88" }}>{scanHistory.length}</div>
          <div style={{ color: "#888", fontSize: "0.85rem" }}>Total Scans</div>
        </div>
        <div style={styles.statCard}>
          <div style={{ fontSize: "2rem", fontWeight: "700", color: "#00aaff" }}>
            {scanHistory.filter(s => s.status === "running").length}
          </div>
          <div style={{ color: "#888", fontSize: "0.85rem" }}>Active Scans</div>
        </div>
        <div style={styles.statCard}>
          <div style={{ fontSize: "2rem", fontWeight: "700", color: "#ffaa00" }}>
            {Object.keys(projectConfigs).filter(k => k !== "MANUAL").length}
          </div>
          <div style={{ color: "#888", fontSize: "0.85rem" }}>Configured Projects</div>
        </div>
        <div style={styles.statCard}>
          <div style={{ fontSize: "2rem", fontWeight: "700", color: "#aa88ff" }}>6</div>
          <div style={{ color: "#888", fontSize: "0.85rem" }}>Scan Types</div>
        </div>
      </div>

      {/* Summary Dashboard */}
      {summary && (
        <div style={styles.card}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "20px" }}>
            <h2 style={{ ...styles.cardTitle, marginBottom: 0 }}>
              <span>📈</span> Vulnerability Summary: {summary.scan_code}
            </h2>
            <button onClick={() => setSummary(null)} style={{ background: "transparent", border: "none", color: "#888", cursor: "pointer" }}>✕ Close Summary</button>
          </div>
          
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "24px" }}>
            <div style={{ background: "rgba(0,0,0,0.2)", borderRadius: "12px", padding: "20px", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <div style={{ width: "220px" }}>
                <Pie 
                  data={{
                    labels: ['Positive (Vulnerable)', 'Negative (Secure)', 'Mixed'],
                    datasets: [{
                      data: [summary.positive, summary.negative, summary.mixed],
                      backgroundColor: ['#ff4444', '#00ff88', '#ffaa00'],
                      borderColor: 'rgba(0,0,0,0.1)',
                      borderWidth: 1,
                    }]
                  }}
                  options={{
                    plugins: {
                      legend: { position: 'bottom', labels: { color: '#888', font: { size: 10 } } }
                    },
                    maintainAspectRatio: true,
                  }}
                />
              </div>
            </div>
            
            <div style={{ overflow: "auto" }}>
              <h3 style={{ fontSize: "1rem", marginBottom: "12px", color: "#fff" }}>Key Findings</h3>
              {summary.findings.length > 0 ? (
                <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                  {summary.findings.slice(0, 5).map((finding, idx) => (
                    <div key={idx} style={{ background: "rgba(255,68,68,0.1)", borderLeft: "4px solid #ff4444", padding: "10px", borderRadius: "4px" }}>
                      <div style={{ display: "flex", justifyContent: "space-between" }}>
                        <span style={{ fontWeight: "600", fontSize: "0.85rem", color: "#fff" }}>{finding.scan_name}</span>
                        <span style={{ fontSize: "0.7rem", background: "#ff4444", color: "#fff", padding: "1px 6px", borderRadius: "4px" }}>{finding.severity}</span>
                      </div>
                      <div style={{ fontSize: "0.75rem", color: "#aaa" }}>Target: {finding.ip}</div>
                    </div>
                  ))}
                  {summary.findings.length > 5 && <div style={{ textAlign: "center", fontSize: "0.8rem", color: "#666", marginTop: "8px" }}>+ {summary.findings.length - 5} more findings</div>}
                </div>
              ) : (
                <div style={{ textAlign: "center", padding: "40px", color: "#00ff88", background: "rgba(0,255,136,0.05)", borderRadius: "8px", border: "1px dashed rgba(0,255,136,0.2)" }}>
                  <div style={{ fontSize: "2rem", marginBottom: "10px" }}>🛡️</div>
                  <div style={{ fontWeight: "600" }}>All Clear</div>
                  <div style={{ fontSize: "0.8rem", opacity: 0.7 }}>No significant vulnerabilities detected.</div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* New Scan Card */}
      <div style={styles.card}>
        <h2 style={styles.cardTitle}>
          <span>🚀</span> New Security Scan
        </h2>

        <form onSubmit={handleScanStart}>
          {/* Project Selection */}
          <div style={{ marginBottom: "20px" }}>
            <label style={{ display: "block", marginBottom: "8px", color: "#aaa", fontSize: "0.9rem" }}>Target Project</label>
            <select
              value={scanForm.projectType}
              onChange={e => setScanForm(f => ({ ...f, projectType: e.target.value }))}
              style={styles.select}
            >
              <option value="MANUAL">📝 Manual IP Entry</option>
              <option value="IRI">🏢 IRI Infrastructure</option>
              <option value="INSW">🌐 INSW Infrastructure</option>
            </select>
          </div>

          {/* IP Input */}
          <div style={{ marginBottom: "20px" }}>
            <label style={{ display: "block", marginBottom: "8px", color: "#aaa", fontSize: "0.9rem" }}>Target IPs</label>
            {scanForm.projectType === "MANUAL" ? (
              <textarea
                rows="3"
                value={scanForm.ips}
                onChange={e => setScanForm(f => ({ ...f, ips: e.target.value }))}
                placeholder="Enter IP addresses (comma-separated) e.g., 192.168.1.1, 10.0.0.1"
                style={{ ...styles.input, resize: "vertical", minHeight: "80px" }}
              />
            ) : (
              <div>
                <button type="button" id="toggle-ip-dropdown-btn" onClick={() => setShowDropdown(s => !s)} style={{ ...styles.secondaryButton, marginBottom: "12px" }}>
                  {showDropdown ? "Hide IPs" : `Select IPs (${selectedIpObjs.length} selected)`}
                </button>
                {showDropdown && (
                  <div ref={dropdownRef} style={{ background: "rgba(0,0,0,0.5)", borderRadius: "10px", padding: "12px", marginBottom: "12px" }}>
                    <select
                      multiple
                      value={Array.isArray(scanForm.ips) ? scanForm.ips : [scanForm.ips].filter(Boolean)}
                      onChange={e => {
                        const options = Array.from(e.target.selectedOptions, o => o.value);
                        const ipObjs = projectConfigs[scanForm.projectType]?.ips || [];
                        if (options.includes("ALL")) {
                          setScanForm(f => ({ ...f, ips: ipObjs.map(item => item.ip) }));
                        } else {
                          setScanForm(f => ({ ...f, ips: options }));
                        }
                      }}
                      style={{ ...styles.select, minHeight: "150px" }}
                    >
                      <option value="ALL">✅ Select All</option>
                      {(projectConfigs[scanForm.projectType]?.ips || []).map(item => (
                        <option key={item.ip} value={item.ip}>
                          {item.ip} - {item.desc}{item.host ? ` [${item.host}]` : ""}
                        </option>
                      ))}
                    </select>
                  </div>
                )}
                {selectedIpObjs.length > 0 && (
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
                    {selectedIpObjs.map(obj => (
                      <span key={obj.ip} style={{ ...styles.badge, background: "rgba(0,255,136,0.15)", color: "#00ff88" }}>
                        {obj.ip} ({obj.desc})
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Scan Type Selection */}
          <div style={{ marginBottom: "24px" }}>
            <label style={{ display: "block", marginBottom: "12px", color: "#aaa", fontSize: "0.9rem" }}>Scan Configuration</label>

            {/* Tabs */}
            <div style={{ display: "flex", gap: "8px", marginBottom: "16px" }}>
              <button type="button" onClick={() => setActiveTab("preset")} style={{ ...styles.tabButton, background: activeTab === "preset" ? "#00ff88" : "rgba(255,255,255,0.05)", color: activeTab === "preset" ? "#000" : "#888" }}>
                ⚡ Presets
              </button>
              <button type="button" onClick={() => setActiveTab("custom")} style={{ ...styles.tabButton, background: activeTab === "custom" ? "#00ff88" : "rgba(255,255,255,0.05)", color: activeTab === "custom" ? "#000" : "#888" }}>
                🔧 Custom
              </button>
            </div>

            {activeTab === "preset" ? (
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: "12px" }}>
                {Object.entries(SCAN_PRESETS).map(([key, preset]) => (
                  <div
                    key={key}
                    onClick={() => applyPreset(key)}
                    style={{ ...styles.presetCard, ...(activePreset === key ? styles.presetCardActive : {}) }}
                  >
                    <div style={{ fontWeight: "600", fontSize: "1rem", marginBottom: "6px" }}>{preset.name}</div>
                    <div style={{ color: "#888", fontSize: "0.85rem", marginBottom: "8px" }}>{preset.description}</div>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <span style={{ color: "#666", fontSize: "0.8rem" }}>⏱️ {preset.time}</span>
                      <span style={{ color: "#00ff88", fontSize: "0.8rem" }}>{preset.scan_keys.length} scans</span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "16px" }}>
                {Object.entries(SCAN_CATEGORIES).map(([catKey, category]) => (
                  <div key={catKey} style={{ background: "rgba(0,0,0,0.2)", borderRadius: "12px", padding: "16px" }}>
                    <div style={{ fontWeight: "600", marginBottom: "12px", color: "#fff" }}>{category.name}</div>
                    {category.scans.map(scan => (
                      <label key={scan.key} style={{ display: "flex", alignItems: "flex-start", gap: "10px", marginBottom: "10px", cursor: "pointer" }}>
                        <input
                          type="checkbox"
                          checked={scanForm.scan_keys.includes(scan.key)}
                          onChange={e => {
                            setActivePreset(null);
                            setScanForm(f => ({
                              ...f,
                              scan_keys: e.target.checked ? [...f.scan_keys, scan.key] : f.scan_keys.filter(k => k !== scan.key)
                            }));
                          }}
                          style={{ width: "18px", height: "18px", accentColor: "#00ff88", marginTop: "2px" }}
                        />
                        <div>
                          <div style={{ color: "#ddd", fontSize: "0.9rem" }}>{scan.name}</div>
                          <div style={{ color: "#666", fontSize: "0.75rem" }}>{scan.desc}</div>
                        </div>
                      </label>
                    ))}
                  </div>
                ))}
              </div>
            )}
          </div>

          <button type="submit" disabled={!scanForm.scan_keys.length || loading} style={{ ...styles.primaryButton, opacity: (!scanForm.scan_keys.length || loading) ? 0.5 : 1, cursor: (!scanForm.scan_keys.length || loading) ? "not-allowed" : "pointer" }}>
            {loading ? "🔄 Starting Scan..." : "🚀 Start Security Scan"}
          </button>
        </form>
      </div>

      {/* Active Scan Progress */}
      {scanResult && (
        <div style={styles.card}>
          <h2 style={styles.cardTitle}>
            <span>📊</span> Scan Progress
          </h2>

          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "16px" }}>
            <div>
              <span style={{ color: "#888", fontSize: "0.85rem" }}>Scan Code: </span>
              <span style={{ color: "#00ff88", fontFamily: "monospace", fontSize: "1rem" }}>{scanResult.scan_code}</span>
            </div>
            <div style={{ ...styles.badge, background: progress.progress_percent === 100 ? "rgba(0,255,136,0.2)" : "rgba(255,170,0,0.2)", color: progress.progress_percent === 100 ? "#00ff88" : "#ffaa00" }}>
              {progress.progress_percent === 100 ? "✅ Complete" : "🔄 In Progress"}
            </div>
          </div>

          <div style={styles.progressBar}>
            <div style={{ ...styles.progressFill, width: `${progress.progress_percent}%` }} />
          </div>

          <div style={{ display: "flex", justifyContent: "space-between", marginTop: "12px", color: "#888", fontSize: "0.85rem" }}>
            <span>{progress.completed} / {progress.total} scans complete</span>
            <span>{progress.progress_percent}%</span>
          </div>

          <div style={{ display: "flex", gap: "12px", marginTop: "20px", flexWrap: "wrap" }}>
            <button onClick={() => viewResults(scanResult.scan_code)} style={{ ...styles.secondaryButton, background: "rgba(136,0,255,0.2)", color: "#aa88ff", borderColor: "rgba(136,0,255,0.4)" }}>
              👁️ View Results
            </button>
            <button onClick={() => downloadZip(scanResult.scan_code)} style={styles.secondaryButton}>
              📦 Download Raw Files (ZIP)
            </button>
            <button
              onClick={() => downloadDocxReport(scanResult.scan_code)}
              disabled={progress.total > 0 && progress.completed < progress.total}
              style={{ ...styles.primaryButton, opacity: (progress.total > 0 && progress.completed < progress.total) ? 0.5 : 1 }}
            >
              📄 Generate DOCX Report
            </button>
          </div>
        </div>
      )}

      {/* Scan History */}
      {scanHistory.length > 0 && (
        <div style={styles.card}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "20px" }}>
            <h2 style={{ ...styles.cardTitle, marginBottom: 0 }}>
              <span>📜</span> Scan History
            </h2>
            <button
              onClick={() => {
                api.get("/scan-history?limit=20")
                  .then(r => {
                    const history = (r.data.history || []).map(h => ({
                      scan_code: h.scan_code,
                      project_type: h.project_type,
                      ip_count: h.ip_count,
                      scan_count: h.scan_count,
                      started_at: h.created_at ? new Date(h.created_at).toLocaleString() : "Unknown",
                      status: h.status
                    }));
                    setScanHistory(history);
                    showNotification("success", "History refreshed!");
                  })
                  .catch(() => showNotification("error", "Failed to refresh history"));
              }}
              style={{ ...styles.secondaryButton, padding: "8px 16px", fontSize: "0.85rem" }}
            >
              🔄 Refresh
            </button>
          </div>

          <div style={{ overflowX: "auto" }}>
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Scan Code</th>
                  <th style={styles.th}>Type</th>
                  <th style={styles.th}>Targets</th>
                  <th style={styles.th}>Scans</th>
                  <th style={styles.th}>Status</th>
                  <th style={styles.th}>Date</th>
                  <th style={styles.th}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {scanHistory.map((scan, idx) => (
                  <tr key={idx}>
                    <td style={styles.td}>
                      <span style={{ fontFamily: "monospace", color: "#00ff88", fontSize: "0.85rem" }}>{scan.scan_code}</span>
                    </td>
                    <td style={styles.td}>
                      <span style={{
                        ...styles.badge,
                        background: scan.project_type === "CUSTOM" ? "rgba(170,136,255,0.2)" : "rgba(0,170,255,0.2)",
                        color: scan.project_type === "CUSTOM" ? "#aa88ff" : "#00aaff"
                      }}>
                        {scan.project_type}
                      </span>
                    </td>
                    <td style={styles.td}>{scan.ip_count} IP{scan.ip_count !== 1 ? "s" : ""}</td>
                    <td style={styles.td}>{scan.scan_count} type{scan.scan_count !== 1 ? "s" : ""}</td>
                    <td style={styles.td}>
                      <span style={{
                        ...styles.badge,
                        background: scan.status === "completed" ? "rgba(0,255,136,0.2)" :
                          scan.status === "running" ? "rgba(255,170,0,0.2)" :
                            scan.status === "failed" ? "rgba(255,80,80,0.2)" : "rgba(128,128,128,0.2)",
                        color: scan.status === "completed" ? "#00ff88" :
                          scan.status === "running" ? "#ffaa00" :
                            scan.status === "failed" ? "#ff6b6b" : "#888"
                      }}>
                        {scan.status === "completed" ? "✅" : scan.status === "running" ? "🔄" : scan.status === "failed" ? "❌" : "⏸️"} {scan.status}
                      </span>
                    </td>
                    <td style={styles.td}>
                      <span style={{ color: "#888", fontSize: "0.85rem" }}>{scan.started_at}</span>
                    </td>
                    <td style={styles.td}>
                      <div style={{ display: "flex", gap: "6px" }}>
                        <button onClick={() => viewResults(scan.scan_code)} style={{ ...styles.secondaryButton, padding: "5px 10px", fontSize: "0.75rem", background: "rgba(136,0,255,0.2)", color: "#aa88ff", borderColor: "rgba(136,0,255,0.3)" }} title="View Results">👁️</button>
                        <button onClick={() => downloadZip(scan.scan_code)} style={{ ...styles.secondaryButton, padding: "5px 10px", fontSize: "0.75rem" }} title="Download ZIP">📦</button>
                        <button onClick={() => downloadDocxReport(scan.scan_code)} style={{ ...styles.secondaryButton, padding: "5px 10px", fontSize: "0.75rem", background: "rgba(0,136,255,0.2)", color: "#00aaff", borderColor: "rgba(0,136,255,0.3)" }} title="Download DOCX">📄</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Quick Download */}
      <div style={styles.card}>
        <h2 style={styles.cardTitle}>
          <span>⬇️</span> Download / View by Scan Code
        </h2>

        <div style={{ display: "flex", gap: "12px", alignItems: "center", flexWrap: "wrap" }}>
          <input
            type="text"
            value={downloadCode}
            onChange={e => setDownloadCode(e.target.value)}
            placeholder="Enter scan code..."
            style={{ ...styles.input, flex: 1, minWidth: "200px" }}
          />
          <button onClick={() => viewResults(downloadCode)} style={{ ...styles.secondaryButton, background: "rgba(136,0,255,0.2)", color: "#aa88ff", borderColor: "rgba(136,0,255,0.4)" }}>👁️ View</button>
          <button onClick={() => downloadZip(downloadCode)} style={styles.secondaryButton}>📦 ZIP</button>
          <button onClick={() => downloadDocxReport(downloadCode)} style={{ ...styles.primaryButton, padding: "12px 20px" }}>📄 DOCX</button>
        </div>
        <p style={{ color: "#666", fontSize: "0.8rem", marginTop: "10px" }}>
          👁️ View = See results in browser | 📦 ZIP = Raw files | 📄 DOCX = Professional report
        </p>
      </div>

      {/* Custom Nmap Command */}
      <div style={styles.card}>
        <h2 style={styles.cardTitle}>
          <span>💻</span> Custom Nmap Command
        </h2>
        <p style={{ color: "#888", fontSize: "0.85rem", marginBottom: "16px" }}>
          Run any nmap command directly from the dashboard. Results are saved and can be downloaded.
        </p>

        <form onSubmit={runCustomNmap}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr", gap: "12px", marginBottom: "16px" }}>
            <div>
              <label style={{ display: "block", marginBottom: "6px", color: "#aaa", fontSize: "0.85rem" }}>Target IP/Host</label>
              <input
                type="text"
                value={customNmap.target}
                onChange={e => setCustomNmap(prev => ({ ...prev, target: e.target.value }))}
                placeholder="e.g., 192.168.1.1 or example.com"
                style={styles.input}
              />
            </div>
            <div>
              <label style={{ display: "block", marginBottom: "6px", color: "#aaa", fontSize: "0.85rem" }}>Nmap Arguments</label>
              <input
                type="text"
                value={customNmap.args}
                onChange={e => setCustomNmap(prev => ({ ...prev, args: e.target.value }))}
                placeholder="e.g., -sV -sC -p 1-1000"
                style={styles.input}
              />
            </div>
          </div>
          <div style={{ display: "flex", gap: "12px", alignItems: "center" }}>
            <button type="submit" disabled={customNmapLoading} style={{ ...styles.primaryButton, opacity: customNmapLoading ? 0.6 : 1 }}>
              {customNmapLoading ? "🔄 Running..." : "▶️ Run Scan"}
            </button>
            <span style={{ color: "#666", fontSize: "0.85rem" }}>
              Command: <code style={{ color: "#00ff88" }}>nmap {customNmap.args} {customNmap.target || "<target>"}</code>
            </span>
          </div>
        </form>

        {/* Custom Nmap Result */}
        {customNmapResult && (
          <div style={{ marginTop: "20px", background: "rgba(0,0,0,0.4)", borderRadius: "10px", padding: "16px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "12px" }}>
              <span style={{ color: "#00ff88", fontFamily: "monospace" }}>{customNmapResult.command}</span>
              <span style={{ ...styles.badge, background: customNmapResult.status === "completed" ? "rgba(0,255,136,0.2)" : "rgba(255,170,0,0.2)", color: customNmapResult.status === "completed" ? "#00ff88" : "#ffaa00" }}>
                {customNmapResult.status}
              </span>
            </div>
            <pre style={{
              background: "#000",
              padding: "16px",
              borderRadius: "8px",
              maxHeight: "400px",
              overflow: "auto",
              fontSize: "0.85rem",
              color: "#0f0",
              fontFamily: "'Fira Code', 'Consolas', monospace",
              whiteSpace: "pre-wrap",
              wordBreak: "break-all"
            }}>
              {customNmapResult.output}
            </pre>
          </div>
        )}
      </div>

      {/* Results Viewer Modal */}
      {showResultsModal && resultsData && (
        <div style={{
          position: "fixed",
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: "rgba(0,0,0,0.9)",
          zIndex: 1000,
          display: "flex",
          padding: "20px"
        }}>
          <div style={{
            width: "100%",
            maxWidth: "1400px",
            margin: "0 auto",
            display: "flex",
            flexDirection: "column",
            background: "rgba(20,20,30,0.98)",
            borderRadius: "16px",
            border: "1px solid rgba(255,255,255,0.1)",
            overflow: "hidden"
          }}>
            {/* Modal Header */}
            <div style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              padding: "16px 24px",
              borderBottom: "1px solid rgba(255,255,255,0.1)",
              background: "rgba(0,0,0,0.3)"
            }}>
              <div>
                <h2 style={{ margin: 0, color: "#fff", fontSize: "1.25rem" }}>📊 Scan Results</h2>
                <span style={{ color: "#888", fontSize: "0.85rem" }}>Scan Code: <span style={{ color: "#00ff88", fontFamily: "monospace" }}>{resultsData.scan_code}</span></span>
              </div>
              <button
                onClick={() => setShowResultsModal(false)}
                style={{
                  background: "rgba(255,80,80,0.2)",
                  color: "#ff6b6b",
                  border: "1px solid rgba(255,80,80,0.3)",
                  borderRadius: "8px",
                  padding: "8px 16px",
                  cursor: "pointer",
                  fontSize: "0.9rem"
                }}
              >
                ✕ Close
              </button>
            </div>

            {/* Modal Body */}
            <div style={{ display: "flex", flex: 1, overflow: "hidden" }}>
              {/* Left Panel - Scan List */}
              <div style={{
                width: "300px",
                borderRight: "1px solid rgba(255,255,255,0.1)",
                overflow: "auto",
                background: "rgba(0,0,0,0.2)"
              }}>
                {resultsData.results.map((result, idx) => (
                  <div
                    key={idx}
                    onClick={() => setSelectedResult(result)}
                    style={{
                      padding: "12px 16px",
                      cursor: "pointer",
                      borderBottom: "1px solid rgba(255,255,255,0.05)",
                      background: selectedResult?.id === result.id ? "rgba(0,255,136,0.1)" : "transparent",
                      borderLeft: selectedResult?.id === result.id ? "3px solid #00ff88" : "3px solid transparent"
                    }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "4px" }}>
                      <span style={{ color: "#fff", fontSize: "0.9rem", fontWeight: "500" }}>{result.scan_name}</span>
                      <span style={{
                        fontSize: "0.7rem",
                        padding: "2px 6px",
                        borderRadius: "4px",
                        background: result.status === "completed" ? "rgba(0,255,136,0.2)" : result.status === "running" ? "rgba(255,170,0,0.2)" : "rgba(255,80,80,0.2)",
                        color: result.status === "completed" ? "#00ff88" : result.status === "running" ? "#ffaa00" : "#ff6b6b"
                      }}>
                        {result.status}
                      </span>
                    </div>
                    <div style={{ color: "#888", fontSize: "0.8rem" }}>{result.ip}</div>
                    {result.ip_desc && <div style={{ color: "#666", fontSize: "0.75rem" }}>{result.ip_desc}</div>}
                  </div>
                ))}
              </div>

              {/* Right Panel - Content Viewer */}
              <div style={{ flex: 1, overflow: "auto", padding: "20px" }}>
                {selectedResult ? (
                  <div>
                    <div style={{ marginBottom: "16px" }}>
                      <h3 style={{ margin: 0, color: "#fff", fontSize: "1.1rem" }}>{selectedResult.scan_name}</h3>
                      <div style={{ color: "#888", fontSize: "0.85rem" }}>
                        Target: <span style={{ color: "#00ff88" }}>{selectedResult.ip}</span>
                        {selectedResult.ip_desc && <span> ({selectedResult.ip_desc})</span>}
                      </div>
                    </div>
                    <pre style={{
                      background: "#000",
                      padding: "20px",
                      borderRadius: "10px",
                      overflow: "auto",
                      fontSize: "0.85rem",
                      color: "#0f0",
                      fontFamily: "'Fira Code', 'Consolas', monospace",
                      whiteSpace: "pre-wrap",
                      wordBreak: "break-all",
                      maxHeight: "calc(100vh - 300px)"
                    }}>
                      {selectedResult.content || "No output available"}
                    </pre>
                  </div>
                ) : (
                  <div style={{ color: "#666", textAlign: "center", paddingTop: "100px" }}>
                    Select a scan from the left panel to view results
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
