(() => {
  const money = value => new Intl.NumberFormat("ru-RU").format(value) + " ₽";
  const grid = document.getElementById("product-grid");
  if (!grid) return;
  let activeCategory = "all";
  const search = document.getElementById("product-search");
  const sort = document.getElementById("sort-products");
  const empty = document.getElementById("empty-state");
  const count = document.querySelector('[data-testid="products-count"]');

  const card = product => `
    <article class="product-card" data-testid="product-card" data-product-id="${product.id}">
      <button class="product-visual" type="button" data-action="details" data-product-id="${product.id}" aria-label="Подробнее: ${product.name}">
        ${product.badge ? `<span class="product-badge">${product.badge}</span>` : ""}
        <img src="${product.image}" alt="${product.name}" loading="lazy">
        <span class="quick-view">Подробнее <b>↗</b></span>
      </button>
      <div class="product-meta"><span>${product.categoryName}</span><span class="rating">★ ${product.rating} <small>(${product.reviews})</small></span></div>
      <button class="product-name" type="button" data-action="details" data-product-id="${product.id}" data-testid="product-name">${product.name}</button>
      <div class="product-bottom"><div class="price-wrap"><strong data-testid="product-price">${money(product.price)}</strong>${product.oldPrice ? `<del>${money(product.oldPrice)}</del>` : ""}</div>
        <button class="add-button" type="button" data-action="add" data-product-id="${product.id}" data-testid="add-to-cart-${product.id}" aria-label="Добавить ${product.name} в корзину">+</button>
      </div>
    </article>`;

  const render = () => {
    let products = [...window.TECHSTORE_PRODUCTS];
    const query = search.value.trim().toLocaleLowerCase("ru");
    if (activeCategory !== "all") products = products.filter(p => p.category === activeCategory);
    if (query) products = products.filter(p => `${p.name} ${p.categoryName} ${p.description}`.toLocaleLowerCase("ru").includes(query));
    switch (sort.value) {
      case "price-asc": products.sort((a, b) => a.price - b.price); break;
      case "price-desc": products.sort((a, b) => b.price - a.price); break;
      case "name-asc": products.sort((a, b) => a.name.localeCompare(b.name, "ru")); break;
    }
    grid.innerHTML = products.map(card).join("");
    empty.hidden = products.length > 0;
    grid.hidden = products.length === 0;
    count.textContent = `${products.length} ${products.length === 1 ? "товар" : products.length >= 2 && products.length <= 4 ? "товара" : "товаров"}`;
  };

  document.querySelectorAll("[data-category]").forEach(button => button.addEventListener("click", () => {
    activeCategory = button.dataset.category;
    document.querySelectorAll("[data-category]").forEach(item => item.classList.toggle("active", item === button));
    render();
  }));
  search.addEventListener("input", render);
  sort.addEventListener("change", render);
  document.getElementById("reset-filters").addEventListener("click", () => {
    activeCategory = "all"; search.value = ""; sort.value = "featured";
    document.querySelectorAll("[data-category]").forEach(item => item.classList.toggle("active", item.dataset.category === "all"));
    render();
  });
  document.addEventListener("click", event => {
    const action = event.target.closest("[data-action]");
    if (!action) return;
    const product = window.TECHSTORE_PRODUCTS.find(p => p.id === action.dataset.productId);
    if (!product) return;
    if (action.dataset.action === "add") {
      window.TechStoreCart.add(product.id);
      window.TechStoreUI?.showToast(`${product.name} добавлен в корзину`);
      action.classList.add("added"); action.textContent = "✓";
      setTimeout(() => { action.classList.remove("added"); action.textContent = "+"; }, 700);
    } else if (action.dataset.action === "details") {
      window.TechStoreUI?.showProduct(product);
    }
  });
  document.addEventListener("DOMContentLoaded", render);
})();
