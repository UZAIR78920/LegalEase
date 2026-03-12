/**
 * main.js – Shared utilities for LegalEase frontend
 * API client, toast notifications, loader, storage helpers
 */

// ── API base URL ───────────────────────────────────────────────────────────────
const API_BASE = "http://127.0.0.1:8000/api";

// ── Toast notification system ──────────────────────────────────────────────────
function showToast(message, type = "info", duration = 4000) {
  const container = document.getElementById("toast-container");
  if (!container) return;

  const icons = { success: "✅", error: "❌", warning: "⚠️", info: "ℹ️" };
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.innerHTML = `
    <span style="font-size:1.1rem;">${icons[type] || "ℹ️"}</span>
    <span style="flex:1;">${message}</span>
    <button onclick="this.parentElement.remove()" style="background:none;border:none;color:var(--gray-500);cursor:pointer;font-size:1rem;padding:0 0 0 8px;">✕</button>
  `;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), duration);
}

// ── Loader ─────────────────────────────────────────────────────────────────────
function showLoader(text = "Processing…") {
  const overlay = document.getElementById("loader-overlay");
  if (!overlay) return;
  const textEl = overlay.querySelector(".loader-text");
  if (textEl) textEl.textContent = text;
  overlay.classList.add("active");
}

function hideLoader() {
  const overlay = document.getElementById("loader-overlay");
  if (overlay) overlay.classList.remove("active");
}

// ── Local storage helpers ──────────────────────────────────────────────────────
const LS_KEY = "legalease_document";

function saveDocumentToStorage(data) {
  try {
    localStorage.setItem(LS_KEY, JSON.stringify(data));
  } catch (e) {
    console.warn("Could not save to localStorage:", e);
  }
}

function loadDocumentFromStorage() {
  try {
    const raw = localStorage.getItem(LS_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch (e) {
    return null;
  }
}

function clearDocumentStorage() {
  localStorage.removeItem(LS_KEY);
}

// ── API health check ───────────────────────────────────────────────────────────
async function checkApiHealth() {
  const dot  = document.getElementById("api-status-dot");
  const text = document.getElementById("api-status-text");
  if (!dot || !text) return;

  try {
    const response = await fetch(`http://127.0.0.1:8000/health`, {
      signal: AbortSignal.timeout(3000),
    });
    if (response.ok) {
      dot.classList.remove("offline");
      text.textContent = "API Connected";
    } else {
      throw new Error("API returned error");
    }
  } catch {
    dot.classList.add("offline");
    text.textContent = "API Offline";
  }
}

// ── Fetch document types from API ─────────────────────────────────────────────
async function fetchDocumentTypes() {
  const resp = await fetch(`${API_BASE}/document-types`);
  if (!resp.ok) throw new Error("Failed to fetch document types");
  const data = await resp.json();
  return data.document_types;
}

// ── POST generate document ─────────────────────────────────────────────────────
async function apiGenerateDocument(payload) {
  const resp = await fetch(`${API_BASE}/generate-document`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await resp.json();
  if (!resp.ok) throw new Error(data.detail || "Generation failed");
  return data;
}

// ── POST export (returns blob) ─────────────────────────────────────────────────
async function apiExport(format, content, title) {
  const resp = await fetch(`${API_BASE}/export/${format}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ content, document_title: title, format }),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || `Export ${format.toUpperCase()} failed`);
  }
  return resp.blob();
}

// ── Download blob ──────────────────────────────────────────────────────────────
function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a   = document.createElement("a");
  a.href     = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

// ── Format document type label ─────────────────────────────────────────────────
function formatDocTypeLabel(type) {
  const labels = {
    employment_contract:   "Employment Contract",
    nda:                   "NDA",
    lease_agreement:       "Lease Agreement",
    service_agreement:     "Service Agreement",
    partnership_agreement: "Partnership Agreement",
  };
  return labels[type] || type;
}

// ── Run on page load ───────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  checkApiHealth();
  // Re-check every 30 seconds
  setInterval(checkApiHealth, 30000);
});
