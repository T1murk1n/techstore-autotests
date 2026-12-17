(() => {
  const STORAGE_KEY = "techstore-cart";
  const getProducts = () => window.TECHSTORE_PRODUCTS || [];
  const readCart = () => {
    try {
      const value = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
      if (!Array.isArray(value)) return [];
      return value
        .filter(item => item && typeof item.id === "string" && getProducts().some(product => product.id === item.id)
          && Number.isInteger(item.quantity) && item.quantity > 0)
        .map(item => ({ id: item.id, quantity: Math.min(item.quantity, 99) }));
    } catch { return []; }
  };
  let items = readCart();

  const persist = () => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
    document.dispatchEvent(new CustomEvent("cart:updated", { detail: { items: getItems(), total: getTotal(), count: getCount() } }));
  };
  const getItems = () => items.map(entry => {
    const product = getProducts().find(item => item.id === entry.id);
    return product ? { ...product, quantity: entry.quantity } : null;
  }).filter(Boolean);
  const getCount = () => items.reduce((sum, item) => sum + item.quantity, 0);
  const getTotal = () => getItems().reduce((sum, item) => sum + item.price * item.quantity, 0);

  window.TechStoreCart = {
    getItems, getCount, getTotal,
    add(id) {
      if (!getProducts().some(product => product.id === id)) return false;
      const found = items.find(item => item.id === id);
      if (found) found.quantity = Math.min(found.quantity + 1, 99);
      else items.push({ id, quantity: 1 });
      persist(); return true;
    },
    setQuantity(id, quantity) {
      const found = items.find(item => item.id === id);
      if (!found || !Number.isInteger(quantity)) return false;
      if (quantity <= 0) items = items.filter(item => item.id !== id);
      else found.quantity = Math.min(quantity, 99);
      persist(); return true;
    },
    remove(id) { items = items.filter(item => item.id !== id); persist(); },
    clear() { items = []; persist(); }
  };
  document.addEventListener("DOMContentLoaded", persist);
})();
