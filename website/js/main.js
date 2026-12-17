(() => {
  const $ = selector => document.querySelector(selector);
  const money = value => new Intl.NumberFormat("ru-RU").format(value) + " ₽";
  const getShipping = subtotal => subtotal > 0 && subtotal < 10000 ? 490 : 0;
  const getGrandTotal = () => {
    const subtotal = window.TechStoreCart.getTotal();
    return subtotal + getShipping(subtotal);
  };
  const drawer = $("#cart-drawer"), backdrop = $("#drawer-backdrop");
  const modal = $("#checkout-modal"), modalBackdrop = $("#modal-backdrop");
  const success = $("#success-modal");
  let toastTimer;

  const openCart = () => {
    drawer.classList.add("open"); backdrop.classList.add("visible");
    drawer.setAttribute("aria-hidden", "false"); document.body.classList.add("no-scroll");
  };
  const closeCart = () => {
    drawer.classList.remove("open"); backdrop.classList.remove("visible");
    drawer.setAttribute("aria-hidden", "true"); document.body.classList.remove("no-scroll");
  };
  const openCheckout = () => {
    if (!window.TechStoreCart.getCount()) return;
    closeCart(); modal.classList.add("visible"); modalBackdrop.classList.add("visible");
    modal.setAttribute("aria-hidden", "false"); $("#checkout-total").textContent = money(getGrandTotal());
    document.body.classList.add("no-scroll");
  };
  const closeCheckout = () => {
    modal.classList.remove("visible"); modalBackdrop.classList.remove("visible");
    modal.setAttribute("aria-hidden", "true"); document.body.classList.remove("no-scroll");
  };
  const renderCart = () => {
    const items = window.TechStoreCart.getItems(), count = window.TechStoreCart.getCount(), subtotal = window.TechStoreCart.getTotal();
    const shipping = getShipping(subtotal);
    const grandTotal = subtotal + shipping;
    $("#cart-count").textContent = count;
    $('[data-testid="drawer-item-count"]').textContent = `(${count})`;
    $("#cart-items").innerHTML = items.map(item => `
      <article class="cart-item" data-testid="cart-item" data-product-id="${item.id}">
        <div class="cart-item-image"><img src="${item.image}" alt="${item.name}"></div>
        <div class="cart-item-info"><b>${item.name}</b><span>${money(item.price)}</span>
          <div class="quantity-control"><button type="button" data-cart-action="decrease" data-product-id="${item.id}" aria-label="Уменьшить количество">−</button><span data-testid="item-quantity">${item.quantity}</span><button type="button" data-cart-action="increase" data-product-id="${item.id}" aria-label="Увеличить количество">+</button></div>
        </div><button class="remove-item" type="button" data-cart-action="remove" data-product-id="${item.id}" aria-label="Удалить ${item.name}">×</button>
      </article>`).join("");
    $("#cart-empty").hidden = count > 0;
    $("#cart-summary").hidden = count === 0;
    $('[data-testid="cart-subtotal"]').textContent = money(subtotal);
    $('[data-testid="cart-total"]').textContent = money(grandTotal);
    $('[data-testid="cart-shipping"]').textContent = shipping ? money(shipping) : "Бесплатно";
    if (modal.classList.contains("visible")) $("#checkout-total").textContent = money(grandTotal);
  };
  const showToast = message => {
    const toast = $("#toast"); toast.textContent = message; toast.classList.add("visible");
    clearTimeout(toastTimer); toastTimer = setTimeout(() => toast.classList.remove("visible"), 2400);
  };
  const showProduct = product => {
    showToast(`${product.name} — ${product.description}`);
  };
  const showSuccess = orderNumber => {
    closeCheckout(); $("#order-number").textContent = orderNumber;
    success.classList.add("visible"); success.setAttribute("aria-hidden", "false");
    document.body.classList.add("no-scroll");
  };
  const closeSuccess = () => {
    success.classList.remove("visible"); success.setAttribute("aria-hidden", "true");
    document.body.classList.remove("no-scroll");
  };
  window.TechStoreUI = { openCart, closeCart, showToast, showProduct, showSuccess };

  $("#open-cart").addEventListener("click", openCart);
  $("#close-cart").addEventListener("click", closeCart);
  $("#continue-shopping").addEventListener("click", closeCart);
  backdrop.addEventListener("click", closeCart);
  $("#checkout-button").addEventListener("click", openCheckout);
  $("#close-checkout").addEventListener("click", closeCheckout);
  modalBackdrop.addEventListener("click", closeCheckout);
  $("#finish-order").addEventListener("click", () => { closeSuccess(); location.hash = "#catalog"; });
  $("#search-toggle").addEventListener("click", () => { location.hash = "#catalog"; $("#product-search").focus(); });
  $("#mobile-menu").addEventListener("click", () => $(".main-nav").classList.toggle("nav-open"));
  document.querySelectorAll(".main-nav a").forEach(link => link.addEventListener("click", () => $(".main-nav").classList.remove("nav-open")));
  document.addEventListener("click", event => {
    const button = event.target.closest("[data-cart-action]");
    if (!button) return;
    const { productId, cartAction } = button.dataset;
    const current = window.TechStoreCart.getItems().find(item => item.id === productId);
    if (cartAction === "increase") window.TechStoreCart.setQuantity(productId, (current?.quantity || 0) + 1);
    if (cartAction === "decrease") window.TechStoreCart.setQuantity(productId, (current?.quantity || 0) - 1);
    if (cartAction === "remove") window.TechStoreCart.remove(productId);
  });
  document.addEventListener("cart:updated", renderCart);
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") { closeCart(); closeCheckout(); closeSuccess(); }
  });
  document.addEventListener("DOMContentLoaded", renderCart);
})();
