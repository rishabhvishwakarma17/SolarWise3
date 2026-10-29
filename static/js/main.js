/**
 * SolarWise - Clean Energy Platform Client-Side Interactions
 * Handles bill dropzone scanning, dynamic tabs, interactive quote modal, and sorting.
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Mobile Menu Toggle
  const navToggleBtn = document.getElementById('navToggleBtn');
  const navLinks = document.getElementById('navLinks');
  if (navToggleBtn && navLinks) {
    navToggleBtn.addEventListener('click', function () {
      navLinks.classList.toggle('show');
    });
  }

  // 2. Calculator Tab Switching
  const tabButtons = document.querySelectorAll('.calc-tab');
  const tabContents = document.querySelectorAll('.calc-tab-content');

  tabButtons.forEach(button => {
    button.addEventListener('click', function () {
      const targetTab = this.getAttribute('data-tab');

      // Update button active state
      tabButtons.forEach(btn => btn.classList.remove('active'));
      this.classList.add('active');

      // Update content visibility
      tabContents.forEach(content => {
        content.classList.remove('active');
        if (content.id === targetTab) {
          content.classList.add('active');
        }
      });
    });
  });

  // 3. Bill Upload Drag & Drop and Instant AJAX Parser
  const billDropzone = document.getElementById('billDropzone');
  const quickBillInput = document.getElementById('quick_bill_file');
  const parseStatusDiv = document.getElementById('parseStatus');
  const extractionNotice = document.getElementById('extractionNotice');
  const extractedTextSummary = document.getElementById('extractedTextSummary');

  if (billDropzone && quickBillInput) {
    // Click on dropzone triggers hidden file input
    billDropzone.addEventListener('click', function (e) {
      if (e.target !== quickBillInput) {
        quickBillInput.click();
      }
    });

    // Drag-over styling
    ['dragenter', 'dragover'].forEach(eventName => {
      billDropzone.addEventListener(eventName, function (e) {
        e.preventDefault();
        e.stopPropagation();
        billDropzone.classList.add('dragover');
      });
    });

    ['dragleave', 'drop'].forEach(eventName => {
      billDropzone.addEventListener(eventName, function (e) {
        e.preventDefault();
        e.stopPropagation();
        billDropzone.classList.remove('dragover');
      });
    });

    // Handle dropped file
    billDropzone.addEventListener('drop', function (e) {
      const files = e.dataTransfer.files;
      if (files.length > 0) {
        quickBillInput.files = files;
        handleBillUpload(files[0]);
      }
    });

    // Handle file selected via browser file picker
    quickBillInput.addEventListener('change', function () {
      if (this.files && this.files.length > 0) {
        handleBillUpload(this.files[0]);
      }
    });
  }

  function handleBillUpload(file) {
    if (!file) return;

    // Show status indicator
    if (parseStatusDiv) {
      parseStatusDiv.style.display = 'block';
      parseStatusDiv.innerHTML = `
        <div style="display:flex; align-items:center; justify-content:center; gap:0.75rem; color:#d97706; font-weight:600;">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="spin-icon">
            <circle cx="12" cy="12" r="10" stroke-dasharray="32" stroke-dashoffset="10"></circle>
          </svg>
          Analyzing ${file.name}... extracting consumption units & charges...
        </div>
      `;
    }

    const formData = new FormData();
    formData.append('bill_file', file);

    // Get CSRF token
    const csrfToken = getCookie('csrftoken');

    fetch('/estimate/ajax/parse-bill/', {
      method: 'POST',
      headers: {
        'X-CSRFToken': csrfToken,
        'X-Requested-With': 'XMLHttpRequest'
      },
      body: formData
    })
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          // Pre-populate manual form inputs
          const consumptionField = document.getElementById('id_monthly_consumption_kwh');
          const billField = document.getElementById('id_monthly_bill_amount');
          const connectionField = document.getElementById('id_connection_type');

          if (consumptionField && data.consumption_kwh) {
            consumptionField.value = data.consumption_kwh;
          }
          if (billField && data.bill_amount) {
            billField.value = data.bill_amount;
          }
          if (connectionField && data.connection_type) {
            connectionField.value = data.connection_type;
          }

          // Show extraction message
          if (parseStatusDiv) {
            parseStatusDiv.style.display = 'none';
          }

          if (extractionNotice) {
            extractionNotice.style.display = 'block';
            if (extractedTextSummary) {
              extractedTextSummary.innerHTML = `
                <strong>Detected from ${file.name}:</strong> 
                ${data.consumption_kwh} kWh monthly consumption, ₹${data.bill_amount} estimated bill, (${data.connection_type}). 
                <span style="color:#059669; font-weight:bold;">Values successfully copied to form below!</span>
              `;
            }
          }

          // Switch user to the details tab smoothly so they can inspect and submit
          const manualTabBtn = document.querySelector('[data-tab="tab-manual"]');
          if (manualTabBtn) {
            setTimeout(() => {
              manualTabBtn.click();
              // Scroll slightly to the form
              const calcWrapper = document.querySelector('.calc-wrapper');
              if (calcWrapper) {
                calcWrapper.scrollIntoView({ behavior: 'smooth', block: 'start' });
              }
            }, 600);
          }
        } else {
          if (parseStatusDiv) {
            parseStatusDiv.style.display = 'block';
            parseStatusDiv.innerHTML = `
              <div style="background:#fef2f2; border:1px solid #fecaca; border-radius:8px; padding:0.9rem 1rem; color:#b91c1c; font-size:0.9rem; display:flex; align-items:flex-start; gap:0.75rem; margin-top:1rem; text-align:left;">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#dc2626" stroke-width="2" style="flex-shrink:0; margin-top:0.1rem;">
                  <circle cx="12" cy="12" r="10"></circle>
                  <line x1="12" y1="8" x2="12" y2="12"></line>
                  <line x1="12" y1="16" x2="12.01" y2="16"></line>
                </svg>
                <div>
                  <strong style="display:block; margin-bottom:0.25rem;">Invalid Electricity Bill</strong>
                  <span>${data.message || 'The uploaded file does not appear to be an electricity bill. Please upload a valid electricity bill (PDF or image) or enter details manually.'}</span>
                </div>
              </div>
            `;
          }
          if (extractionNotice) {
            extractionNotice.style.display = 'none';
          }
        }
      })
      .catch(error => {
        console.error('Error parsing bill:', error);
        if (parseStatusDiv) {
          parseStatusDiv.innerHTML = `
            <div style="background:#fef2f2; border:1px solid #fecaca; border-radius:8px; padding:0.85rem; color:#dc2626; font-size:0.9rem;">
              Server error during bill parsing. Please enter values manually.
            </div>
          `;
        }
      });
  }

  // 4. Interactive Quote Request Modal Logic
  const quoteModal = document.getElementById('quoteModal');
  const quoteModalClose = document.getElementById('quoteModalClose');
  const quoteButtons = document.querySelectorAll('.btn-open-quote-modal');
  const modalVendorName = document.getElementById('modalVendorName');
  const modalInputVendor = document.getElementById('id_vendor');
  const modalInputKw = document.getElementById('id_system_size_kw');
  const modalInputCost = document.getElementById('id_estimated_total_cost');

  if (quoteButtons && quoteModal) {
    quoteButtons.forEach(btn => {
      btn.addEventListener('click', function () {
        const vendorId = this.getAttribute('data-vendor-id');
        const vendorName = this.getAttribute('data-vendor-name');
        const systemKw = this.getAttribute('data-system-kw');
        const estCost = this.getAttribute('data-est-cost');

        if (modalVendorName) modalVendorName.textContent = vendorName;
        if (modalInputVendor) modalInputVendor.value = vendorId;
        if (modalInputKw) modalInputKw.value = systemKw;
        if (modalInputCost) modalInputCost.value = estCost;

        quoteModal.classList.add('open');
      });
    });

    if (quoteModalClose) {
      quoteModalClose.addEventListener('click', function () {
        quoteModal.classList.remove('open');
      });
    }

    // Close when clicking outside modal container
    quoteModal.addEventListener('click', function (e) {
      if (e.target === quoteModal) {
        quoteModal.classList.remove('open');
      }
    });
  }

  // Helper: Read CSRF cookie
  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }
});
