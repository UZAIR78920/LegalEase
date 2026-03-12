/**
 * preview.js – Preview and Export page logic
 * Loads document from localStorage, populates editor, handles exports
 */

// ── State ──────────────────────────────────────────────────────────────────────
let currentDocument = null;
let editorFontSize  = 14; // px

// ── Init ───────────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  loadDocument();
});

// ── Load document from storage ─────────────────────────────────────────────────
function loadDocument() {
  const doc = loadDocumentFromStorage();
  const layout  = document.getElementById("preview-layout");
  const warning = document.getElementById("no-doc-warning");

  if (!doc || !doc.content) {
    layout.style.display  = "none";
    warning.style.display = "block";
    return;
  }

  currentDocument = doc;
  layout.style.display  = "grid";
  warning.style.display = "none";

  // Populate editor
  const editor = document.getElementById("editor");
  // Render text with line breaks preserved
  editor.innerText = doc.content;

  // Metadata
  updateMetadata();

  // Update subtitle
  const sub = document.getElementById("preview-subtitle");
  if (sub) sub.textContent = `📄 ${doc.document_title} · Edit and export below`;

  document.title = `${doc.document_title} – LegalEase Preview`;
}

// ── Update word count & metadata displays ──────────────────────────────────────
function updateMetadata() {
  const editor  = document.getElementById("editor");
  const rawText = editor.innerText || "";
  const words   = rawText.trim() ? rawText.trim().split(/\s+/).length : 0;
  const chars   = rawText.length;
  const max     = 5000;

  // Meta panel
  if (currentDocument) {
    document.getElementById("meta-title").textContent = currentDocument.document_title || "—";
    document.getElementById("meta-type").textContent  = formatDocTypeLabel(currentDocument.document_type || "—");
  }
  document.getElementById("meta-words").textContent = words.toLocaleString();
  document.getElementById("meta-chars").textContent = chars.toLocaleString();
  document.getElementById("wc-label").textContent   = `${words.toLocaleString()} / ${max.toLocaleString()} words`;
  document.getElementById("wc-fill").style.width    = `${Math.min((words / max) * 100, 100)}%`;
}

// ── Editor change handler ──────────────────────────────────────────────────────
function onEditorChange() {
  updateMetadata();
  // Auto-save edits back to localStorage
  if (currentDocument) {
    const editor = document.getElementById("editor");
    currentDocument.content = editor.innerText;
    saveDocumentToStorage(currentDocument);
  }
}

// ── Rich text formatting ───────────────────────────────────────────────────────
function formatDoc(command) {
  document.execCommand(command, false, null);
  document.getElementById("editor").focus();
}

function increaseFontSize() {
  editorFontSize = Math.min(editorFontSize + 1, 24);
  document.getElementById("editor").style.fontSize = `${editorFontSize}px`;
}

function decreaseFontSize() {
  editorFontSize = Math.max(editorFontSize - 1, 10);
  document.getElementById("editor").style.fontSize = `${editorFontSize}px`;
}

// ── Copy editor content ────────────────────────────────────────────────────────
async function copyEditorContent() {
  const editor = document.getElementById("editor");
  const text   = editor.innerText;
  try {
    await navigator.clipboard.writeText(text);
    const csEl = document.getElementById("copy-success");
    csEl.classList.add("show");
    setTimeout(() => csEl.classList.remove("show"), 2000);
    showToast("Document text copied to clipboard!", "success", 2500);
  } catch {
    showToast("Could not copy – try Ctrl+A, Ctrl+C.", "warning");
  }
}

// ── Clear editor ───────────────────────────────────────────────────────────────
function clearEditor() {
  if (!confirm("Clear the editor? This cannot be undone.")) return;
  document.getElementById("editor").innerHTML = "";
  updateMetadata();
}

// ── Print ──────────────────────────────────────────────────────────────────────
function printDocument() {
  window.print();
}

// ── Export ─────────────────────────────────────────────────────────────────────
async function exportDocument(format) {
  const editor   = document.getElementById("editor");
  const content  = editor.innerText.trim();
  const title    = currentDocument?.document_title || "Legal Document";

  if (!content) {
    showToast("No document content to export. Generate a document first.", "warning");
    return;
  }

  const loaderText = document.getElementById("loader-text");
  if (loaderText) loaderText.textContent = `Preparing ${format.toUpperCase()} export…`;
  showLoader(`Generating ${format.toUpperCase()}…`);

  try {
    const blob     = await apiExport(format, content, title);
    const ext      = format.toLowerCase();
    const filename = `${title.replace(/[^a-z0-9_\- ]/gi, "_")}.${ext}`;
    downloadBlob(blob, filename);
    showToast(`${format.toUpperCase()} downloaded successfully! ✅`, "success");
  } catch (err) {
    showToast(`Export failed: ${err.message}`, "error", 8000);
  } finally {
    hideLoader();
  }
}
