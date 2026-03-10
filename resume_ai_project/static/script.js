// ============================================================
// script.js — Frontend JavaScript
// Handles: Drag & Drop, File Selection, Loading Animation
// ============================================================

document.addEventListener('DOMContentLoaded', function () {

  const dropZone    = document.getElementById('dropZone');
  const resumeInput = document.getElementById('resumeInput');
  const fileSelected = document.getElementById('fileSelected');
  const fileNameSpan = document.getElementById('fileName');
  const removeFileBtn = document.getElementById('removeFile');
  const uploadForm  = document.getElementById('uploadForm');
  const analyzeBtn  = document.getElementById('analyzeBtn');
  const loadingOverlay = document.getElementById('loadingOverlay');

  if (!dropZone) return; // Only run on index page

  // ── Click to open file dialog ─────────────────────────────
  dropZone.addEventListener('click', () => resumeInput.click());

  // ── Drag over effect ──────────────────────────────────────
  dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('active');
  });

  dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('active');
  });

  // ── Drop file ─────────────────────────────────────────────
  dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('active');

    const file = e.dataTransfer.files[0];
    if (file && file.type === 'application/pdf') {
      setFile(file);
    } else {
      showError('Please drop a PDF file only.');
    }
  });

  // ── File input change ─────────────────────────────────────
  resumeInput.addEventListener('change', () => {
    if (resumeInput.files[0]) {
      setFile(resumeInput.files[0]);
    }
  });

  // ── Set selected file display ─────────────────────────────
  function setFile(file) {
    fileNameSpan.textContent = file.name;
    fileSelected.style.display = 'flex';
    dropZone.style.display = 'none';

    // Create a DataTransfer to assign file to input
    const dt = new DataTransfer();
    dt.items.add(file);
    resumeInput.files = dt.files;
  }

  // ── Remove file ───────────────────────────────────────────
  if (removeFileBtn) {
    removeFileBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      resumeInput.value = '';
      fileSelected.style.display = 'none';
      dropZone.style.display = 'block';
    });
  }

  // ── Form submission with loading animation ────────────────
  if (uploadForm) {
    uploadForm.addEventListener('submit', (e) => {
      // Validate file selected
      if (!resumeInput.files[0]) {
        e.preventDefault();
        showError('Please select a PDF resume first.');
        return;
      }

      // Show loading overlay
      loadingOverlay.style.display = 'flex';
      analyzeBtn.disabled = true;

      // Animate loading steps
      animateLoadingSteps();
    });
  }

  // ── Animate loading steps sequentially ────────────────────
  function animateLoadingSteps() {
    const steps = ['step1', 'step2', 'step3', 'step4'];
    let current = 0;

    // Mark step1 as active initially
    document.getElementById('step1').classList.add('active');

    const interval = setInterval(() => {
      if (current < steps.length - 1) {
        // Mark current as done
        const currentEl = document.getElementById(steps[current]);
        currentEl.classList.remove('active');
        currentEl.classList.add('done');
        currentEl.innerHTML = currentEl.innerHTML.replace('fa-', 'fa-check ✓ ');

        // Mark next as active
        current++;
        document.getElementById(steps[current]).classList.add('active');
      } else {
        clearInterval(interval);
      }
    }, 800);
  }

  // ── Show inline error message ─────────────────────────────
  function showError(message) {
    // Remove existing errors
    const existing = document.querySelector('.inline-error');
    if (existing) existing.remove();

    const err = document.createElement('div');
    err.className = 'alert alert-error inline-error';
    err.innerHTML = `<i class="fas fa-exclamation-triangle"></i> ${message}`;

    uploadForm.insertBefore(err, uploadForm.firstChild);

    // Auto-remove after 4 seconds
    setTimeout(() => err.remove(), 4000);
  }

});
