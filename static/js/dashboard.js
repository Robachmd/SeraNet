document.addEventListener("DOMContentLoaded", function () {
  const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]")?.value;

  // ─── Toast helper ───
  function showToast(msg, type) {
    const el = document.getElementById("dashToast");
    const body = document.getElementById("dashToastMsg");
    if (!el || !body) return;
    el.className = "toast align-items-center border-0 text-bg-" + (type || "success");
    body.textContent = msg;
    bootstrap.Toast.getOrCreateInstance(el, { delay: 3000 }).show();
  }

  // ─── Update strength ring after AJAX ───
  function updateStrength(pct) {
    if (pct == null) return;
    const circumference = 326.73;
    const offset = circumference - (pct / 100) * circumference;
    const ring = document.getElementById("strengthRing");
    const pctEl = document.getElementById("strengthPct");
    if (ring) ring.style.strokeDashoffset = offset;
    if (pctEl) pctEl.textContent = pct + "%";
    const lvl = document.getElementById("strengthLevel");
    if (lvl) {
      if (pct >= 80) lvl.textContent = "All Star";
      else if (pct >= 60) lvl.textContent = "Rising Talent";
      else if (pct >= 40) lvl.textContent = "Intermediate";
      else lvl.textContent = "Getting Started";
    }
  }

  // ─── Set initial ring offset ───
  (function initRing() {
    const pctEl = document.getElementById("strengthPct");
    if (!pctEl) return;
    const pct = parseInt(pctEl.textContent);
    const circumference = 326.73;
    const offset = circumference - (pct / 100) * circumference;
    const ring = document.getElementById("strengthRing");
    if (ring) ring.style.strokeDashoffset = offset;
  })();

  // ─── Clickable strength suggestions ───
  document.querySelectorAll(".strength-action").forEach(function (item) {
    item.addEventListener("click", function () {
      var action = this.dataset.action;
      switch (action) {
        case "personal":
          var m = document.getElementById("personalModal");
          if (m) bootstrap.Modal.getOrCreateInstance(m).show();
          break;
        case "photo":
          var ph = document.getElementById("photoUpload");
          if (ph) ph.click();
          break;
        case "bio":
          showBioEditor();
          document.getElementById("bioCard")?.scrollIntoView({ behavior: "smooth", block: "center" });
          break;
        case "skills":
          showSkillsEditor();
          document.getElementById("skillsCard")?.scrollIntoView({ behavior: "smooth", block: "center" });
          break;
        case "cv":
          var cvInput = document.querySelector('#strengthCard ~ .dash-card input[type="file"][accept*=".pdf"]');
          if (!cvInput) cvInput = document.querySelector('input[name="cv"]');
          if (cvInput) cvInput.click();
          break;
        case "employment":
          var em = document.getElementById("employmentModal");
          if (em) bootstrap.Modal.getOrCreateInstance(em).show();
          break;
        case "education":
          var ed = document.getElementById("educationModal");
          if (ed) bootstrap.Modal.getOrCreateInstance(ed).show();
          break;
      }
    });
  });

  // ─── Generic AJAX form submission ───
  document.querySelectorAll(".ajax-form").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var btn = form.querySelector('[type="submit"]');
      if (btn) btn.classList.add("btn-loading");

      var fd = new FormData(form);
      fetch(form.action, {
        method: "POST",
        body: fd,
        headers: { "X-Requested-With": "XMLHttpRequest" },
      })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          if (btn) btn.classList.remove("btn-loading");
          if (data.ok) {
            showToast(data.message || "Saved!");
            updateStrength(data.strength_pct);
            // Close any open modal that contains this form
            var modal = form.closest(".modal");
            if (modal) {
              var bsModal = bootstrap.Modal.getInstance(modal);
              if (bsModal) bsModal.hide();
            }
            if (form.dataset.reload) {
              setTimeout(function () { location.reload(); }, 600);
            }
          } else {
            var errs = data.errors || {};
            var msgs = [];
            for (var key in errs) {
              var arr = Array.isArray(errs[key]) ? errs[key] : [errs[key]];
              arr.forEach(function (e) {
                msgs.push(typeof e === "object" && e.message ? e.message : e);
              });
            }
            showToast(msgs.join(" ") || "Please fix the errors.", "danger");
          }
        })
        .catch(function () {
          if (btn) btn.classList.remove("btn-loading");
          showToast("Network error. Please try again.", "danger");
        });
    });
  });

  // ─── Photo upload ───
  var photoInput = document.getElementById("photoUpload");
  if (photoInput) {
    photoInput.addEventListener("change", function () {
      var form = document.getElementById("photoForm");
      var fd = new FormData(form);
      fetch(form.action, {
        method: "POST",
        body: fd,
        headers: { "X-Requested-With": "XMLHttpRequest" },
      })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          if (data.ok && data.photo_url) {
            var img = document.getElementById("avatarImg");
            if (img.tagName === "IMG") {
              img.src = data.photo_url;
            } else {
              var newImg = document.createElement("img");
              newImg.src = data.photo_url;
              newImg.alt = "Photo";
              newImg.className = "dash-avatar";
              newImg.id = "avatarImg";
              img.replaceWith(newImg);
            }
            showToast("Photo updated!");
            updateStrength(data.strength_pct);
          }
        });
    });
  }

  // ─── Bio inline edit ───
  var bioEditBtn = document.getElementById("bioEditBtn");
  var bioAddBtn = document.getElementById("bioAddBtn");
  var bioDisplay = document.getElementById("bioDisplay");
  var bioEmpty = document.getElementById("bioEmpty");
  var bioForm = document.getElementById("bioForm");
  var bioCancelBtn = document.getElementById("bioCancelBtn");
  var bioTextarea = bioForm ? bioForm.querySelector("textarea") : null;
  var bioCharCount = document.getElementById("bioCharCount");

  function showBioEditor() {
    if (bioDisplay) bioDisplay.classList.add("d-none");
    if (bioEmpty) bioEmpty.classList.add("d-none");
    if (bioForm) bioForm.classList.remove("d-none");
    if (bioTextarea) bioTextarea.focus();
  }
  function hideBioEditor() {
    if (bioForm) bioForm.classList.add("d-none");
    var text = bioTextarea ? bioTextarea.value.trim() : "";
    if (text) {
      if (bioDisplay) {
        bioDisplay.querySelector(".dash-bio-text").innerHTML = text.replace(/\n/g, "<br>");
        bioDisplay.classList.remove("d-none");
      }
    } else {
      if (bioEmpty) bioEmpty.classList.remove("d-none");
    }
  }

  // Make showBioEditor accessible to strength actions (declared above in the same scope)
  window._dashShowBio = showBioEditor;
  window._dashShowSkills = function () {};

  if (bioEditBtn) bioEditBtn.addEventListener("click", showBioEditor);
  if (bioAddBtn) bioAddBtn.addEventListener("click", showBioEditor);
  if (bioCancelBtn) bioCancelBtn.addEventListener("click", hideBioEditor);
  if (bioTextarea) {
    bioTextarea.addEventListener("input", function () {
      if (bioCharCount) bioCharCount.textContent = this.value.length;
    });
  }

  // Override the bio form's AJAX to also close the editor on success
  if (bioForm) {
    bioForm.addEventListener("submit", function (e) {
      e.preventDefault();
      e.stopImmediatePropagation();
      var btn = bioForm.querySelector('[type="submit"]');
      if (btn) btn.classList.add("btn-loading");
      var fd = new FormData(bioForm);
      fetch(bioForm.action, {
        method: "POST",
        body: fd,
        headers: { "X-Requested-With": "XMLHttpRequest" },
      })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          if (btn) btn.classList.remove("btn-loading");
          if (data.ok) {
            showToast(data.message || "Bio saved!");
            updateStrength(data.strength_pct);
            hideBioEditor();
          } else {
            showToast("Could not save bio.", "danger");
          }
        })
        .catch(function () {
          if (btn) btn.classList.remove("btn-loading");
          showToast("Network error.", "danger");
        });
    });
  }

  // ─── Skills tag editor ───
  var skillsEditBtn = document.getElementById("skillsEditBtn");
  var skillsCancelBtn = document.getElementById("skillsCancelBtn");
  var skillsDisplay = document.getElementById("skillsDisplay");
  var skillsEditor = document.getElementById("skillsEditor");
  var skillInput = document.getElementById("skillInput");
  var skillsTagsEditor = document.getElementById("skillsTagsEditor");
  var skillsHidden = document.getElementById("skillsHidden");
  var skillsList = [];

  function parseSkills() {
    var val = skillsHidden ? skillsHidden.value : "";
    skillsList = val.split(",").map(function (s) { return s.trim(); }).filter(Boolean);
  }

  function renderSkillTags() {
    if (!skillsTagsEditor) return;
    skillsTagsEditor.innerHTML = "";
    skillsList.forEach(function (skill, idx) {
      var tag = document.createElement("span");
      tag.className = "dash-skill-tag";
      tag.draggable = true;
      tag.dataset.index = idx;
      tag.innerHTML = skill + ' <button class="dash-skill-remove" type="button">&times;</button>';
      tag.querySelector(".dash-skill-remove").addEventListener("click", function () {
        skillsList.splice(idx, 1);
        syncSkills();
        renderSkillTags();
      });
      tag.addEventListener("dragstart", function (e) {
        e.dataTransfer.setData("text/plain", idx);
        tag.classList.add("dragging");
      });
      tag.addEventListener("dragend", function () { tag.classList.remove("dragging"); });
      tag.addEventListener("dragover", function (e) { e.preventDefault(); });
      tag.addEventListener("drop", function (e) {
        e.preventDefault();
        var from = parseInt(e.dataTransfer.getData("text/plain"));
        var to = idx;
        if (from !== to) {
          var moved = skillsList.splice(from, 1)[0];
          skillsList.splice(to, 0, moved);
          syncSkills();
          renderSkillTags();
        }
      });
      skillsTagsEditor.appendChild(tag);
    });
  }

  function syncSkills() {
    if (skillsHidden) skillsHidden.value = skillsList.join(", ");
  }

  function showSkillsEditor() {
    parseSkills();
    renderSkillTags();
    if (skillsDisplay) skillsDisplay.classList.add("d-none");
    if (skillsEditor) skillsEditor.classList.remove("d-none");
    if (skillInput) skillInput.focus();
  }

  function hideSkillsEditor() {
    if (skillsEditor) skillsEditor.classList.add("d-none");
    if (skillsDisplay) skillsDisplay.classList.remove("d-none");
  }

  // Expose for strength actions
  window._dashShowSkills = showSkillsEditor;

  if (skillsEditBtn) skillsEditBtn.addEventListener("click", showSkillsEditor);
  if (skillsCancelBtn) skillsCancelBtn.addEventListener("click", hideSkillsEditor);

  if (skillInput) {
    skillInput.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === ",") {
        e.preventDefault();
        var val = this.value.trim().replace(/,$/g, "");
        if (val && skillsList.indexOf(val) === -1) {
          skillsList.push(val);
          syncSkills();
          renderSkillTags();
        }
        this.value = "";
      }
      if (e.key === "Backspace" && !this.value && skillsList.length) {
        skillsList.pop();
        syncSkills();
        renderSkillTags();
      }
    });
  }

  // ─── Employment edit → populate modal ───
  document.querySelectorAll(".edit-emp-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var pk = this.dataset.pk;
      var modal = document.getElementById("employmentModal");
      var form = document.getElementById("employmentForm");
      form.action = "/accounts/dashboard/employment/" + pk + "/edit/";
      document.getElementById("empModalTitle").textContent = "Edit Experience";
      form.querySelector('[name="company_name"]').value = this.dataset.company;
      form.querySelector('[name="role"]').value = this.dataset.role;
      form.querySelector('[name="start_date"]').value = this.dataset.start;
      form.querySelector('[name="end_date"]').value = this.dataset.end || "";
      form.querySelector('[name="is_current"]').checked = this.dataset.current === "true";
      form.querySelector('[name="description"]').value = this.dataset.desc;
      bootstrap.Modal.getOrCreateInstance(modal).show();
    });
  });

  var empModal = document.getElementById("employmentModal");
  if (empModal) {
    empModal.addEventListener("hidden.bs.modal", function () {
      var form = document.getElementById("employmentForm");
      form.action = form.dataset.originalAction || "/accounts/dashboard/employment/add/";
      document.getElementById("empModalTitle").textContent = "Add Experience";
      form.reset();
    });
    document.getElementById("employmentForm").dataset.originalAction =
      document.getElementById("employmentForm").action;
  }

  // ─── Education edit → populate modal ───
  document.querySelectorAll(".edit-edu-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var pk = this.dataset.pk;
      var modal = document.getElementById("educationModal");
      var form = document.getElementById("educationForm");
      form.action = "/accounts/dashboard/education/" + pk + "/edit/";
      document.getElementById("eduModalTitle").textContent = "Edit Education";
      form.querySelector('[name="institution"]').value = this.dataset.institution;
      form.querySelector('[name="degree"]').value = this.dataset.degree;
      form.querySelector('[name="field_of_study"]').value = this.dataset.field || "";
      form.querySelector('[name="start_year"]').value = this.dataset.startyear || "";
      form.querySelector('[name="graduation_year"]').value = this.dataset.gradyear || "";
      form.querySelector('[name="description"]').value = this.dataset.desc;
      bootstrap.Modal.getOrCreateInstance(modal).show();
    });
  });

  var eduModal = document.getElementById("educationModal");
  if (eduModal) {
    eduModal.addEventListener("hidden.bs.modal", function () {
      var form = document.getElementById("educationForm");
      form.action = form.dataset.originalAction || "/accounts/dashboard/education/add/";
      document.getElementById("eduModalTitle").textContent = "Add Education";
      form.reset();
    });
    document.getElementById("educationForm").dataset.originalAction =
      document.getElementById("educationForm").action;
  }
});
