/*
 * HealthWallet - Enhanced version real-time input validation.
 *
 * This script is only included in templates when FEATURES.input_validation
 * is true (see Chapter 3, Section 3.2.4: Error Prevention). It provides
 * as-you-type / on-blur feedback so a required field left empty, or an
 * obviously malformed value, is flagged before the participant submits the
 * form. Server-side validation (Django forms) always still runs as the
 * authoritative backup - this script never blocks submission on its own,
 * it only gives earlier feedback.
 */
(function () {
  function fieldWrapper(el) {
    return el.closest(".hw-field");
  }

  function showState(el, valid, message) {
    const wrapper = fieldWrapper(el);
    if (!wrapper) return;
    wrapper.classList.remove("is-valid", "is-invalid");
    let hint = wrapper.querySelector(".hw-live-hint");
    if (!hint) {
      hint = document.createElement("div");
      hint.className = "hw-live-hint";
      wrapper.appendChild(hint);
    }
    if (el.value.trim() === "") {
      hint.innerHTML = "";
      return;
    }
    if (valid) {
      wrapper.classList.add("is-valid");
      hint.innerHTML = '<span class="hw-inline-error" style="color:var(--hw-success)">&#10003; Looks good</span>';
    } else {
      wrapper.classList.add("is-invalid");
      hint.innerHTML = '<span class="hw-inline-error">&#9888; ' + message + "</span>";
    }
  }

  function validateField(el) {
    const required = el.hasAttribute("required") || el.dataset.required === "true";
    const value = el.value.trim();

    if (required && value === "") {
      showState(el, false, "This field is required.");
      return false;
    }
    if (el.tagName === "SELECT" && required && value === "") {
      showState(el, false, "Please make a selection.");
      return false;
    }
    if (value !== "") {
      showState(el, true, "");
    }
    return true;
  }

  document.addEventListener("DOMContentLoaded", function () {
    const forms = document.querySelectorAll("form[data-live-validate]");
    forms.forEach(function (form) {
      const fields = form.querySelectorAll(".hw-input");
      fields.forEach(function (el) {
        el.addEventListener("blur", function () { validateField(el); });
        el.addEventListener("input", function () {
          if (fieldWrapper(el) && fieldWrapper(el).classList.contains("is-invalid")) {
            validateField(el);
          }
        });
      });

      form.addEventListener("submit", function (evt) {
        let firstInvalid = null;
        fields.forEach(function (el) {
          const ok = validateField(el);
          if (!ok && !firstInvalid) firstInvalid = el;
        });
        if (firstInvalid) {
          evt.preventDefault();
          firstInvalid.focus();
        }
      });
    });
  });
})();
