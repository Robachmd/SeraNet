document.addEventListener("DOMContentLoaded", function () {
  // Init Bootstrap tooltips
  var ttList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
  ttList.forEach(function (el) {
    new bootstrap.Tooltip(el);
  });

  // ─── Element references ───
  var salaryToggle = document.getElementById("id_salary_visible");
  var salaryFields = document.getElementById("salaryFields");
  var salaryMin = document.getElementById("id_salary_min");
  var salaryMax = document.getElementById("id_salary_max");
  var salaryType = document.getElementById("id_salary_type");
  var salaryPreview = document.getElementById("salaryPreview");
  var salaryPreviewText = document.getElementById("salaryPreviewText");

  var featuredToggle = document.getElementById("id_is_featured");
  var paymentSection = document.getElementById("paymentSection");
  var featuredCard = document.getElementById("featuredCard");
  var payMethod = document.getElementById("id_featured_payment_method");
  var payRef = document.getElementById("id_featured_payment_ref");
  var payInstructions = document.getElementById("payInstructions");

  var submitBtn = document.getElementById("submitBtn");

  // ─── Salary toggle ───
  function handleSalaryToggle() {
    var visible = salaryToggle && salaryToggle.checked;
    if (salaryFields) {
      salaryFields.style.display = visible ? "block" : "none";
    }
    if (!visible && salaryMin) salaryMin.removeAttribute("required");
    if (visible && salaryMin) salaryMin.setAttribute("required", "required");
    updateSalaryPreview();
    validateForm();
  }

  function updateSalaryPreview() {
    if (!salaryPreview) return;
    var minVal = salaryMin ? salaryMin.value : "";
    var maxVal = salaryMax ? salaryMax.value : "";
    if (!minVal && !maxVal) {
      salaryPreview.classList.add("d-none");
      return;
    }
    salaryPreview.classList.remove("d-none");
    var typeLabel = salaryType ? salaryType.options[salaryType.selectedIndex].text : "";
    var text = "";
    if (minVal && maxVal) {
      text = formatNum(minVal) + " – " + formatNum(maxVal) + " ETB / " + typeLabel;
    } else if (minVal) {
      text = "From " + formatNum(minVal) + " ETB / " + typeLabel;
    } else {
      text = "Up to " + formatNum(maxVal) + " ETB / " + typeLabel;
    }
    salaryPreviewText.textContent = text;
  }

  function formatNum(n) {
    return Number(n).toLocaleString("en-US");
  }

  if (salaryToggle) {
    salaryToggle.addEventListener("change", handleSalaryToggle);
    handleSalaryToggle();
  }
  if (salaryMin) salaryMin.addEventListener("input", function () { updateSalaryPreview(); validateForm(); });
  if (salaryMax) salaryMax.addEventListener("input", function () { updateSalaryPreview(); validateForm(); });
  if (salaryType) salaryType.addEventListener("change", updateSalaryPreview);

  // ─── Featured toggle ───
  function handleFeaturedToggle() {
    var on = featuredToggle && featuredToggle.checked;
    if (paymentSection) {
      paymentSection.style.display = on ? "block" : "none";
    }
    if (featuredCard) {
      featuredCard.classList.toggle("jf-card-featured-active", on);
    }
    if (!on) {
      if (payMethod) payMethod.value = "";
      if (payRef) payRef.value = "";
      hideAllInstructions();
    }
    validateForm();
  }

  function handlePayMethod() {
    hideAllInstructions();
    if (!payMethod) return;
    var method = payMethod.value;
    if (!method) return;
    var instructionEl = document.querySelector('.jf-pay-instruction[data-method="' + method + '"]');
    if (instructionEl) {
      payInstructions.classList.remove("d-none");
      instructionEl.classList.add("active");
    }
    validateForm();
  }

  function hideAllInstructions() {
    if (payInstructions) payInstructions.classList.add("d-none");
    document.querySelectorAll(".jf-pay-instruction").forEach(function (el) {
      el.classList.remove("active");
    });
  }

  if (featuredToggle) {
    featuredToggle.addEventListener("change", handleFeaturedToggle);
    handleFeaturedToggle();
  }
  if (payMethod) {
    payMethod.addEventListener("change", handlePayMethod);
    handlePayMethod();
  }
  if (payRef) {
    payRef.addEventListener("input", validateForm);
  }

  // ─── Form validation (disable submit until valid) ───
  function validateForm() {
    if (!submitBtn) return;
    var blocked = false;

    if (salaryToggle && salaryToggle.checked) {
      var hasMin = salaryMin && salaryMin.value.trim();
      var hasMax = salaryMax && salaryMax.value.trim();
      if (!hasMin && !hasMax) blocked = true;
    }

    if (featuredToggle && featuredToggle.checked) {
      if (!payMethod || !payMethod.value) blocked = true;
      if (!payRef || !payRef.value.trim()) blocked = true;
    }

    submitBtn.disabled = blocked;
    if (blocked) {
      submitBtn.classList.add("jf-btn-disabled");
    } else {
      submitBtn.classList.remove("jf-btn-disabled");
    }
  }

  validateForm();
});
