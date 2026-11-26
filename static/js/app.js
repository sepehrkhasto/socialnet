// halqe — small progressive enhancements. Every page works without this file.

document.addEventListener("DOMContentLoaded", () => {
  // Show / hide password
  document.querySelectorAll("[data-reveal]").forEach((button) => {
    const input = document.getElementById(button.dataset.reveal);
    if (!input) return;

    button.addEventListener("click", () => {
      const showing = input.type === "text";
      input.type = showing ? "password" : "text";
      button.textContent = showing ? "Show" : "Hide";
      button.setAttribute("aria-pressed", String(!showing));
      input.focus();
    });
  });

  // Stop double submits: disable the button once the form is on its way
  document.querySelectorAll("form[data-submit-guard]").forEach((form) => {
    form.addEventListener("submit", () => {
      const button = form.querySelector('button[type="submit"]');
      if (!button || button.disabled) return;
      button.dataset.idleLabel = button.textContent;
      button.disabled = true;
      button.setAttribute("aria-busy", "true");
      if (button.dataset.busyLabel) button.textContent = button.dataset.busyLabel;
    });
  });

  // Live character counter for fields with data-counter="<id of the counter>"
  document.querySelectorAll("[data-counter]").forEach((field) => {
    const counter = document.getElementById(field.dataset.counter);
    const max = Number(field.getAttribute("maxlength"));
    if (!counter || !max) return;

    const update = () => {
      const left = max - field.value.length;
      counter.textContent = `${left} left`;
      counter.classList.toggle("field__count--near", left <= 10);
    };
    field.addEventListener("input", update);
    update();
  });

  // Forms that save on change: the photo picker and settings switches.
  // Without JavaScript their submit button stays visible and does the same job.
  document.querySelectorAll("form[data-autosubmit]").forEach((form) => {
    const input = form.querySelector('input[type="file"], input[type="checkbox"]');
    const submit = form.querySelector('button[type="submit"]');
    const label = form.querySelector("label[data-busy-label]");
    if (!input) return;
    if (submit) submit.hidden = true;

    input.addEventListener("change", () => {
      if (input.type === "file" && !input.files.length) return;
      if (label) {
        label.textContent = label.dataset.busyLabel;
        label.setAttribute("aria-busy", "true");
      }
      form.requestSubmit();
    });
  });

  // Appearance: "system" (default), "light" or "dark", remembered in this browser
  document.querySelectorAll("[data-appearance]").forEach((section) => {
    const KEY = "halqe-theme";
    let saved = "system";
    try {
      saved = localStorage.getItem(KEY) || "system";
    } catch (error) {
      return; // storage blocked: keep following the system, and keep the control hidden
    }
    section.hidden = false;
    const current = section.querySelector(`input[value="${saved}"]`);
    if (current) current.checked = true;

    section.addEventListener("change", (event) => {
      const choice = event.target.value;
      const root = document.documentElement;
      if (choice === "light" || choice === "dark") root.dataset.theme = choice;
      else delete root.dataset.theme;
      try {
        if (choice === "system") localStorage.removeItem(KEY);
        else localStorage.setItem(KEY, choice);
      } catch (error) {
        /* the theme still applies for this page */
      }
    });
  });

  // After a failed submit, put the cursor on the first field that needs fixing
  const firstInvalid = document.querySelector('[aria-invalid="true"]');
  if (firstInvalid) firstInvalid.focus();

  // Messages fade out on their own after a few seconds
  document.querySelectorAll(".toast").forEach((toast) => {
    setTimeout(() => toast.remove(), 6000);
  });
});

// Back button: the browser can restore this page from its cache (bfcache)
// exactly as it was left, with the submit button still disabled and saying
// "Logging in…". Put every guarded button back to normal.
window.addEventListener("pageshow", (event) => {
  if (!event.persisted) return;
  document.querySelectorAll('form[data-submit-guard] button[type="submit"]').forEach((button) => {
    button.disabled = false;
    button.removeAttribute("aria-busy");
    if (button.dataset.idleLabel) button.textContent = button.dataset.idleLabel;
  });
});
