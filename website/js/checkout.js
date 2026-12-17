(() => {
  const form = document.getElementById("checkout-form");
  if (!form) return;
  const rules = {
    name: value => value.trim().length >= 2 ? "" : "Укажи имя (минимум 2 символа).",
    email: value => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim()) ? "" : "Введи корректный email.",
    phone: value => value.replace(/\D/g, "").length >= 10 ? "" : "Введи корректный номер телефона.",
    address: value => value.trim().length >= 5 ? "" : "Укажи адрес (минимум 5 символов)."
  };
  const validate = () => {
    let valid = true;
    Object.entries(rules).forEach(([name, rule]) => {
      const input = form.elements[name];
      const message = rule(input.value);
      const error = form.querySelector(`[data-error-for="${name}"]`);
      error.textContent = message;
      input.setAttribute("aria-invalid", message ? "true" : "false");
      if (message) valid = false;
    });
    return valid;
  };
  Object.keys(rules).forEach(name => form.elements[name].addEventListener("input", () => {
    const message = rules[name](form.elements[name].value);
    form.querySelector(`[data-error-for="${name}"]`).textContent = message;
    form.elements[name].setAttribute("aria-invalid", message ? "true" : "false");
  }));
  form.addEventListener("submit", event => {
    event.preventDefault();
    if (!validate()) return;
    if (!window.TechStoreCart.getCount()) {
      window.TechStoreUI?.showToast("Корзина пуста");
      return;
    }
    const orderNumber = "TS-" + String(Date.now()).slice(-6);
    window.TechStoreCart.clear();
    form.reset();
    window.TechStoreUI?.showSuccess(orderNumber);
  });
})();
