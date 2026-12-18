// Prototype interactions only. This file has no service URL, credential, storage,
// analytics or outbound network request. It must not be used to claim a sent message.
const header = document.querySelector('[data-header]');
const toggle = header?.querySelector('[data-menu-toggle]');
const panel = header?.querySelector('[data-menu-panel]');
const label = toggle?.querySelector('[data-menu-label]');
const mobile = window.matchMedia('(max-width: 1023px)');

function setMenu(open, restore = false) {
  if (!toggle || !panel || !label) return;
  const shouldOpen = Boolean(open && mobile.matches);
  toggle.setAttribute('aria-expanded', String(shouldOpen));
  label.textContent = shouldOpen ? 'Close' : 'Menu';
  panel.hidden = !shouldOpen;
  if (!shouldOpen && restore) toggle.focus();
}
if (toggle && panel && label) {
  toggle.addEventListener('click', () => setMenu(toggle.getAttribute('aria-expanded') !== 'true'));
  panel.addEventListener('click', (event) => { if (event.target.closest('a')) setMenu(false); });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !panel.hidden) setMenu(false, true);
  });
  document.addEventListener('click', (event) => {
    if (!panel.hidden && !header.contains(event.target)) setMenu(false);
  });
  mobile.addEventListener('change', () => setMenu(false));
}

// The approved MKT-01 contact form must retain input and not imply delivery.
// Validation is intentionally limited to this clearly labelled prototype form.
const form = document.querySelector('[data-prototype-form]');
if (form) {
  const fields = [
    { id: 'contact-name', label: 'Your name', max: 100 },
    { id: 'contact-email', label: 'Work email', max: 254 },
    { id: 'contact-message', label: 'Your question', max: 2000 },
  ];
  const summary = form.querySelector('[data-form-summary]');
  const result = form.querySelector('[data-form-result]');
  const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  function problemFor(field, value) {
    if (!value.trim()) return `${field.label} is required.`;
    if (value.length > field.max) return `${field.label} must be ${field.max} characters or fewer.`;
    if (field.id === 'contact-email' && !emailPattern.test(value.trim())) return 'Enter an email address in the format name@example.com.';
    return '';
  }
  function check(input, showError = true) {
    const field = fields.find((item) => item.id === input.id);
    const problem = problemFor(field, input.value);
    const message = document.getElementById(`${input.id}-error`);
    if (showError) {
      message.textContent = problem;
      if (problem) input.setAttribute('aria-invalid', 'true');
      else input.removeAttribute('aria-invalid');
    }
    return problem;
  }
  function clearOutcome() {
    summary.replaceChildren();
    summary.hidden = true;
    result.textContent = '';
  }
  for (const field of fields) {
    const input = document.getElementById(field.id);
    input.addEventListener('input', () => {
      clearOutcome();
      if (input.hasAttribute('aria-invalid')) check(input);
    });
    input.addEventListener('blur', () => { if (input.value) check(input); });
  }
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    clearOutcome();
    const issues = [];
    for (const field of fields) {
      const input = document.getElementById(field.id);
      const problem = check(input);
      if (problem) issues.push({ input, problem });
    }
    if (issues.length) {
      const title = document.createElement('strong');
      title.textContent = `Check ${issues.length === 1 ? 'one field' : `${issues.length} fields`}. Your entries are still here.`;
      const list = document.createElement('ul');
      for (const { input, problem } of issues) {
        const link = document.createElement('a');
        link.href = `#${input.id}`;
        link.textContent = problem;
        link.addEventListener('click', (click) => {
          click.preventDefault();
          input.focus();
        });
        const item = document.createElement('li');
        item.append(link);
        list.append(item);
      }
      summary.append(title, list);
      summary.hidden = false;
      summary.focus();
      return;
    }
    result.innerHTML = '<strong>Prototype check complete. No message was sent.</strong>This form does not send or store your entries. Do not use it to submit an enquiry or request an urgent response.';
  });
}
