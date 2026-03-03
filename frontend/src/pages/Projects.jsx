import React, { useState, useEffect } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../api";

function Projects() {
  const navigate = useNavigate();
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [newProject, setNewProject] = useState({ name: "", description: "", ips: [{ ip: "", desc: "", host: "" }] });
  const [notification, setNotification] = useState(null);

  const showNotification = (type, message) => {
    setNotification({ type, message });
    setTimeout(() => setNotification(null), 5000);
  };

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) navigate("/login", { replace: true });
    fetchProjects();
  }, [navigate]);

  const fetchProjects = async () => {
    setLoading(true);
    try {
      const res = await api.get("/projects");
      setProjects(res.data);
    } catch (err) {
      showNotification("error", "Failed to load projects");
    } finally {
      setLoading(false);
    }
  };

  const handleAddIP = () => {
    setNewProject({ ...newProject, ips: [...newProject.ips, { ip: "", desc: "", host: "" }] });
  };

  const handleRemoveIP = (index) => {
    const updatedIps = [...newProject.ips];
    updatedIps.splice(index, 1);
    setNewProject({ ...newProject, ips: updatedIps });
  };

  const handleIPChange = (index, field, value) => {
    const updatedIps = [...newProject.ips];
    updatedIps[index][field] = value;
    setNewProject({ ...newProject, ips: updatedIps });
  };

  const handleCreateProject = async (e) => {
    e.preventDefault();
    if (!newProject.name.trim()) {
      showNotification("warning", "Project name is required");
      return;
    }
    const validIps = newProject.ips.filter(i => i.ip.trim());
    if (validIps.length === 0) {
      showNotification("warning", "At least one IP is required");
      return;
    }

    try {
      await api.post("/projects", { ...newProject, ips: validIps });
      showNotification("success", "Project created successfully");
      setShowAddModal(false);
      setNewProject({ name: "", description: "", ips: [{ ip: "", desc: "", host: "" }] });
      fetchProjects();
    } catch (err) {
      showNotification("error", err.response?.data?.detail || "Failed to create project");
    }
  };

  const handleDeleteProject = async (id) => {
    if (!window.confirm("Are you sure you want to delete this project?")) return;
    try {
      await api.delete(`/projects/${id}`);
      showNotification("success", "Project deleted");
      fetchProjects();
    } catch (err) {
      showNotification("error", "Failed to delete project");
    }
  };

  const styles = {
    page: { minHeight: "100vh", background: "#0a0a0a", color: "#e0e0e0", padding: "24px", fontFamily: "'Inter', sans-serif" },
    header: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "32px" },
    title: { fontSize: "1.5rem", fontWeight: "700", color: "#fff" },
    card: { background: "rgba(255,255,255,0.03)", borderRadius: "16px", padding: "24px", border: "1px solid rgba(255,255,255,0.08)", marginBottom: "20px" },
    button: { padding: "10px 20px", borderRadius: "8px", border: "none", fontWeight: "600", cursor: "pointer", transition: "all 0.2s" },
    primary: { background: "#00ff88", color: "#000" },
    secondary: { background: "rgba(255,255,255,0.05)", color: "#fff", border: "1px solid rgba(255,255,255,0.1)" },
    danger: { background: "rgba(255,80,80,0.2)", color: "#ff6b6b", border: "1px solid rgba(255,80,80,0.3)" },
    table: { width: "100%", borderCollapse: "collapse" },
    th: { padding: "12px", textAlign: "left", color: "#888", borderBottom: "1px solid rgba(255,255,255,0.1)", fontSize: "0.8rem", textTransform: "uppercase" },
    td: { padding: "16px 12px", borderBottom: "1px solid rgba(255,255,255,0.05)" },
    modal: { position: "fixed", top: 0, left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.8)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 1000, padding: "20px" },
    modalContent: { background: "#1a1a1a", borderRadius: "16px", padding: "32px", width: "100%", maxWidth: "800px", maxHeight: "90vh", overflowY: "auto", border: "1px solid rgba(255,255,255,0.1)" },
    input: { width: "100%", padding: "12px", background: "rgba(0,0,0,0.3)", border: "1px solid rgba(255,255,255,0.1)", borderRadius: "8px", color: "#fff", marginBottom: "16px" },
    notification: { position: "fixed", top: "20px", right: "20px", padding: "16px 24px", borderRadius: "12px", zIndex: 9999, color: "#fff" }
  };

  return (
    <div style={styles.page}>
      {notification && (
        <div style={{ ...styles.notification, background: notification.type === "error" ? "#ff4444" : "#00c851" }}>
          {notification.message}
        </div>
      )}

      <header style={styles.header}>
        <div style={{ display: "flex", alignItems: "center", gap: "16px" }}>
          <Link to="/" style={{ color: "#00ff88", textDecoration: "none", fontSize: "1.2rem" }}>← Dashboard</Link>
          <h1 style={styles.title}>Project Management</h1>
        </div>
        <button onClick={() => setShowAddModal(true)} style={{ ...styles.button, ...styles.primary }}>
          + Add Project
        </button>
      </header>

      {loading ? (
        <div style={{ textAlign: "center", padding: "50px" }}>Loading projects...</div>
      ) : (
        <div style={styles.card}>
          <table style={styles.table}>
            <thead>
              <tr>
                <th style={styles.th}>Project Name</th>
                <th style={styles.th}>Type / Code</th>
                <th style={styles.th}>IP Count</th>
                <th style={styles.th}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {projects.length === 0 ? (
                <tr><td colSpan="4" style={{ textAlign: "center", padding: "30px", color: "#666" }}>No projects found. Add one to get started.</td></tr>
              ) : (
                projects.map(p => (
                  <tr key={p.id}>
                    <td style={styles.td}>
                      <div style={{ fontWeight: "600" }}>{p.name}</div>
                      <div style={{ fontSize: "0.8rem", color: "#888" }}>{p.description}</div>
                    </td>
                    <td style={styles.td}>
                      <span style={{ fontSize: "0.8rem", color: "#00aaff", background: "rgba(0,170,255,0.1)", padding: "2px 8px", borderRadius: "4px" }}>
                        {p.project_type || p.project_code}
                      </span>
                    </td>
                    <td style={styles.td}>{p.ips?.length || 0} IPs</td>
                    <td style={styles.td}>
                      <button onClick={() => handleDeleteProject(p.id)} style={{ ...styles.button, ...styles.danger, padding: "6px 12px", fontSize: "0.8rem" }}>Delete</button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}

      {showAddModal && (
        <div style={styles.modal}>
          <div style={styles.modalContent}>
            <h2 style={{ marginBottom: "24px" }}>Add New Project</h2>
            <form onSubmit={handleCreateProject}>
              <label style={{ display: "block", marginBottom: "8px", color: "#888" }}>Project Name</label>
              <input
                style={styles.input}
                value={newProject.name}
                onChange={e => setNewProject({ ...newProject, name: e.target.value })}
                placeholder="e.g. Finance Production"
              />

              <label style={{ display: "block", marginBottom: "8px", color: "#888" }}>Description (Optional)</label>
              <input
                style={styles.input}
                value={newProject.description}
                onChange={e => setNewProject({ ...newProject, description: e.target.value })}
                placeholder="e.g. Critical infrastructure for finance dept"
              />

              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "16px" }}>
                <h3 style={{ margin: 0 }}>Target IPs</h3>
                <button type="button" onClick={handleAddIP} style={{ ...styles.button, ...styles.secondary, fontSize: "0.8rem" }}>+ Add IP</button>
              </div>

              <div style={{ maxHeight: "300px", overflowY: "auto", marginBottom: "24px" }}>
                {newProject.ips.map((ip, idx) => (
                  <div key={idx} style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr 40px", gap: "10px", marginBottom: "10px" }}>
                    <input
                      style={{ ...styles.input, marginBottom: 0 }}
                      value={ip.ip}
                      onChange={e => handleIPChange(idx, "ip", e.target.value)}
                      placeholder="IP Address"
                    />
                    <input
                      style={{ ...styles.input, marginBottom: 0 }}
                      value={ip.desc}
                      onChange={e => handleIPChange(idx, "desc", e.target.value)}
                      placeholder="Description"
                    />
                    <input
                      style={{ ...styles.input, marginBottom: 0 }}
                      value={ip.host}
                      onChange={e => handleIPChange(idx, "host", e.target.value)}
                      placeholder="Hostname (Optional)"
                    />
                    <button type="button" onClick={() => handleRemoveIP(idx)} style={{ ...styles.button, background: "none", color: "#ff6b6b", fontSize: "1.2rem" }}>✕</button>
                  </div>
                ))}
              </div>

              <div style={{ display: "flex", gap: "12px", justifyContent: "flex-end" }}>
                <button type="button" onClick={() => setShowAddModal(false)} style={styles.button}>Cancel</button>
                <button type="submit" style={{ ...styles.button, ...styles.primary }}>Create Project</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Projects;
