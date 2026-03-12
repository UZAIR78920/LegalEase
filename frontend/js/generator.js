/**
 * generator.js – Document Generator page logic
 * Loads document types, builds dynamic forms, calls API, handles output
 */

// ── State ──────────────────────────────────────────────────────────────────────
let selectedDocType = null;
let allDocTypes = [];
let generatedContent = null;
let logoDataUrl = null;
let partnerCount = 0;

const DOC_TYPE_ICONS = {
  employment_contract:   "💼",
  nda:                   "🔒",
  lease_agreement:       "🏠",
  service_agreement:     "📋",
  partnership_agreement: "🤝",
};

// ── Init ───────────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", async () => {
  await loadDocumentTypes();
  setupLogoUpload();
  setupSidebarDocTypeNav();

  // Check if we should auto-select a type (e.g. from sidebar click on index)
  const savedType = sessionStorage.getItem("selected_doc_type");
  if (savedType) {
    selectDocType(savedType);
    sessionStorage.removeItem("selected_doc_type");
  }
});

// ── Fetch & render document types ─────────────────────────────────────────────
async function loadDocumentTypes() {
  const grid = document.getElementById("doc-type-grid");
  try {
    allDocTypes = await fetchDocumentTypes();
    grid.innerHTML = "";
    allDocTypes.forEach((dt) => {
      const card = document.createElement("div");
      card.className = "doc-type-card";
      card.dataset.type = dt.id;
      card.innerHTML = `
        <div class="doc-type-icon">${DOC_TYPE_ICONS[dt.id] || "📄"}</div>
        <div class="doc-type-label">${dt.label}</div>
      `;
      card.addEventListener("click", () => selectDocType(dt.id));
      grid.appendChild(card);
    });
  } catch (err) {
    showToast("Could not load document types – is the API running?", "error");
    grid.innerHTML = `<div style="color:var(--gray-600); font-size:0.8rem; padding:10px; grid-column:1/-1;">Failed to load document types. Make sure the backend is running.</div>`;
  }
}

// ── Select document type ───────────────────────────────────────────────────────
function selectDocType(typeId) {
  selectedDocType = typeId;

  // Update card selection
  document.querySelectorAll(".doc-type-card").forEach((c) => {
    c.classList.toggle("selected", c.dataset.type === typeId);
  });

  // Update sidebar nav
  document.querySelectorAll(".doc-type-nav").forEach((a) => {
    a.classList.toggle("active", a.dataset.type === typeId);
  });

  // Find doc type metadata
  const docType = allDocTypes.find((d) => d.id === typeId);
  if (!docType) return;

  // Render form
  renderForm(docType);
}

// ── Sidebar nav click handlers ─────────────────────────────────────────────────
function setupSidebarDocTypeNav() {
  document.querySelectorAll(".doc-type-nav").forEach((a) => {
    a.addEventListener("click", (e) => {
      e.preventDefault();
      selectDocType(a.dataset.type);
    });
  });
}

// ── Render dynamic form ────────────────────────────────────────────────────────
function renderForm(docType) {
  document.getElementById("form-placeholder").style.display = "none";
  const formContainer = document.getElementById("dynamic-form");
  formContainer.style.display = "block";

  // Update header
  document.getElementById("form-doc-icon").textContent = DOC_TYPE_ICONS[docType.id] || "📄";
  document.getElementById("form-doc-title").textContent = docType.label;
  document.getElementById("form-doc-desc").textContent = docType.description;

  const grid = document.getElementById("form-fields-grid");
  grid.innerHTML = "";
  partnerCount = 0;

  docType.fields.forEach((field) => {
    if (field.type === "partners_dynamic") {
      // Render partners block separately spanning full width
      const wrapper = document.createElement("div");
      wrapper.className = "form-group full";
      wrapper.innerHTML = `
        <label class="form-label">Partners <span class="required">*</span></label>
        <div class="partners-block" id="partners-block">
          <div id="partner-rows"></div>
          <button class="btn btn-secondary btn-sm" onclick="addPartnerRow()" type="button" style="margin-top:8px;">
            ＋ Add Partner
          </button>
          <p class="form-hint">Minimum 2 partners required. Share percentages must total 100%.</p>
        </div>
      `;
      grid.appendChild(wrapper);
      addPartnerRow();
      addPartnerRow();
      return;
    }

    const isWide = field.type === "textarea" || field.id === "employer_address" || field.id === "employee_address" || field.id.includes("address") || field.id.includes("description") || field.id.includes("scope") || field.id.includes("deliverables") || field.id.includes("terms") || field.id.includes("information") || field.id.includes("benefits") || field.id.includes("exclusions");

    const group = document.createElement("div");
    group.className = `form-group ${isWide ? "full" : ""}`;

    const required = field.required ? '<span class="required">*</span>' : "";
    const defaultVal = field.default !== undefined ? field.default : "";

    let inputHtml = "";
    if (field.type === "textarea") {
      inputHtml = `<textarea id="field-${field.id}" class="form-control" ${field.required ? "required" : ""} placeholder="${field.label}">${defaultVal}</textarea>`;
    } else if (field.type === "number") {
      inputHtml = `<input type="number" id="field-${field.id}" class="form-control" ${field.required ? "required" : ""} value="${defaultVal}" placeholder="${defaultVal || "0"}" min="0" />`;
    } else {
      inputHtml = `<input type="text" id="field-${field.id}" class="form-control" ${field.required ? "required" : ""} value="${defaultVal}" placeholder="${field.label}" />`;
    }

    group.innerHTML = `
      <label class="form-label" for="field-${field.id}">${field.label} ${required}</label>
      ${inputHtml}
    `;
    grid.appendChild(group);
  });
}

// ── Add partner row ────────────────────────────────────────────────────────────
function addPartnerRow() {
  partnerCount++;
  const container = document.getElementById("partner-rows");
  const row = document.createElement("div");
  row.className = "partner-row";
  row.id = `partner-${partnerCount}`;
  row.innerHTML = `
    <div class="form-group" style="margin-bottom:0;">
      <label class="form-label">Name</label>
      <input class="form-control partner-name" type="text" placeholder="Partner ${partnerCount} Full Name" />
    </div>
    <div class="form-group" style="margin-bottom:0;">
      <label class="form-label">Address</label>
      <input class="form-control partner-address" type="text" placeholder="Address" />
    </div>
    <div class="form-group" style="margin-bottom:0;">
      <label class="form-label">Share %</label>
      <input class="form-control partner-share" type="number" placeholder="%" min="0" max="100" />
    </div>
    <div class="form-group" style="margin-bottom:0;">
      <label class="form-label">Capital Contribution (₹)</label>
      <input class="form-control partner-contribution" type="text" placeholder="Amount or description" />
    </div>
    <button class="remove-btn" onclick="removePartnerRow(${partnerCount})" title="Remove Partner">✕</button>
  `;
  container.appendChild(row);
}

function removePartnerRow(id) {
  const rows = document.querySelectorAll(".partner-row");
  if (rows.length <= 2) {
    showToast("Minimum 2 partners required.", "warning");
    return;
  }
  const row = document.getElementById(`partner-${id}`);
  if (row) row.remove();
}

// ── Collect form data ──────────────────────────────────────────────────────────
function collectFormData() {
  const docType = allDocTypes.find((d) => d.id === selectedDocType);
  if (!docType) return null;

  const data = {};
  let valid = true;
  const errors = [];

  docType.fields.forEach((field) => {
    if (field.type === "partners_dynamic") {
      const partners = [];
      document.querySelectorAll(".partner-row").forEach((row) => {
        partners.push({
          name:             row.querySelector(".partner-name")?.value.trim() || "",
          address:          row.querySelector(".partner-address")?.value.trim() || "",
          share_percentage: parseFloat(row.querySelector(".partner-share")?.value || "0"),
          contribution:     row.querySelector(".partner-contribution")?.value.trim() || "",
        });
      });
      if (partners.length < 2) {
        errors.push("At least 2 partners required");
        valid = false;
      }
      const totalShare = partners.reduce((s, p) => s + p.share_percentage, 0);
      if (Math.abs(totalShare - 100) > 0.01) {
        errors.push(`Partner shares total ${totalShare.toFixed(1)}% – must be 100%`);
        valid = false;
      }
      data.partners = partners;
      return;
    }

    const el = document.getElementById(`field-${field.id}`);
    if (!el) return;

    const raw = el.value.trim();

    if (field.required && !raw) {
      errors.push(`"${field.label}" is required`);
      valid = false;
      el.style.borderColor = "var(--error)";
      return;
    } else {
      el.style.borderColor = "";
    }

    if (field.type === "number") {
      data[field.id] = parseFloat(raw) || 0;
    } else {
      data[field.id] = raw || (field.default !== undefined ? field.default : "");
    }
  });

  if (!valid) {
    showToast(errors.slice(0, 3).join(" · "), "error", 6000);
    return null;
  }

  return data;
}

// ── Handle generate ────────────────────────────────────────────────────────────
async function handleGenerate() {
  if (!selectedDocType) {
    showToast("Please select a document type first.", "warning");
    return;
  }

  const formData = collectFormData();
  if (!formData) return;

  // Branding
  const branding = {
    logo: logoDataUrl,
    font: document.getElementById("brand-font")?.value || "Inter",
  };

  const btn = document.getElementById("btn-generate");
  const btnText = document.getElementById("btn-generate-text");
  const btnIcon = document.getElementById("btn-generate-icon");

  btn.disabled = true;
  btnText.textContent = "Generating…";
  btnIcon.textContent = "⏳";
  btnIcon.className = "spin";

  showLoader("AI is drafting your legal document…");

  try {
    const result = await apiGenerateDocument({
      document_type: selectedDocType,
      form_data: formData,
      branding,
    });

    generatedContent = result.data;

    // Save to localStorage for preview page
    saveDocumentToStorage(generatedContent);

    // Show output
    showOutput(generatedContent);

    showToast("Document generated successfully! ✅", "success");

    // Show "Go to Preview" button
    document.getElementById("btn-go-preview").style.display = "inline-flex";

  } catch (err) {
    showToast(`Generation failed: ${err.message}`, "error", 8000);
  } finally {
    hideLoader();
    btn.disabled = false;
    btnText.textContent = "Generate Document with AI";
    btnIcon.textContent = "⚡";
    btnIcon.className = "";
  }
}

// ── Show generated output ──────────────────────────────────────────────────────
function showOutput(data) {
  document.getElementById("output-placeholder").style.display = "none";
  const outputContent = document.getElementById("output-content");
  outputContent.style.display = "block";

  document.getElementById("output-title").textContent = data.document_title;
  document.getElementById("output-meta").textContent = `${formatDocTypeLabel(data.document_type)} · Indian Law`;
  document.getElementById("stat-words").textContent = (data.word_count || 0).toLocaleString();
  document.getElementById("stat-chars").textContent = (data.char_count || 0).toLocaleString();

  const snippet = document.getElementById("output-snippet");
  snippet.textContent = data.content.slice(0, 2000) + (data.content.length > 2000 ? "\n\n[…preview truncated — click Open Full Preview to see complete document]" : "");

  // Scroll to output
  document.getElementById("output-card").scrollIntoView({ behavior: "smooth" });
}

// ── Navigate to preview ────────────────────────────────────────────────────────
function goToPreview() {
  window.location.href = "preview.html";
}

// ── Copy content ───────────────────────────────────────────────────────────────
async function copyContent() {
  if (!generatedContent?.content) return;
  try {
    await navigator.clipboard.writeText(generatedContent.content);
    showToast("Document text copied to clipboard!", "success", 2500);
  } catch {
    showToast("Copy failed – please select and copy manually.", "warning");
  }
}

// ── Reset form ─────────────────────────────────────────────────────────────────
function resetForm() {
  generatedContent = null;
  clearDocumentStorage();
  document.getElementById("output-placeholder").style.display = "flex";
  document.getElementById("output-content").style.display = "none";
  document.getElementById("btn-go-preview").style.display = "none";
  document.querySelectorAll(".doc-type-card").forEach((c) => c.classList.remove("selected"));
  document.querySelectorAll(".doc-type-nav").forEach((a) => a.classList.remove("active"));
  document.getElementById("form-placeholder").style.display = "block";
  document.getElementById("dynamic-form").style.display = "none";
  selectedDocType = null;
}

// ── Logo upload ────────────────────────────────────────────────────────────────
function setupLogoUpload() {
  const fileInput  = document.getElementById("logo-file");
  const previewImg = document.getElementById("logo-preview-img");
  const placeholder = document.getElementById("logo-placeholder");

  fileInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      showToast("Please upload an image file.", "warning");
      return;
    }
    const reader = new FileReader();
    reader.onload = (ev) => {
      logoDataUrl = ev.target.result;
      previewImg.src = logoDataUrl;
      previewImg.style.display = "block";
      placeholder.style.display = "none";
    };
    reader.readAsDataURL(file);
  });
}
