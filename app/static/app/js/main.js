document.querySelectorAll('input[type="checkbox"]').forEach((checkbox) => {
  checkbox.classList.add('form-check-input');
});

document.addEventListener("DOMContentLoaded", () => {
  const filterForm = document.getElementById("catalogFilterForm");
  if (!filterForm) return;

  const searchInput = filterForm.querySelector('input[name="q"]');
  const categorySelect = filterForm.querySelector('select[name="category"]');
  const resetButton = filterForm.querySelector("[data-filter-reset]");
  const cards = Array.from(document.querySelectorAll("[data-product-card]"));
  const noResultBlock = document.getElementById("noFilterResults");

  const applyCatalogFilter = () => {
    const query = (searchInput?.value || "").trim().toLowerCase();
    const selectedCategory = (categorySelect?.value || "").trim();
    let visibleCount = 0;

    cards.forEach((card) => {
      const cardName = (card.getAttribute("data-name") || "").toLowerCase();
      const cardCategoryId = card.getAttribute("data-category-id") || "";

      const queryMatch = !query || cardName.includes(query);
      const categoryMatch = !selectedCategory || cardCategoryId === selectedCategory;
      const shouldShow = queryMatch && categoryMatch;

      card.classList.toggle("d-none", !shouldShow);
      if (shouldShow) visibleCount += 1;
    });

    if (noResultBlock) {
      noResultBlock.classList.toggle("d-none", visibleCount !== 0);
    }
  };

  filterForm.addEventListener("submit", (event) => {
    event.preventDefault();
    applyCatalogFilter();
  });

  if (categorySelect) {
    categorySelect.addEventListener("change", applyCatalogFilter);
  }

  if (searchInput) {
    searchInput.addEventListener("input", () => {
      clearTimeout(searchInput._catalogTimer);
      searchInput._catalogTimer = setTimeout(applyCatalogFilter, 120);
    });
  }

  if (resetButton) {
    resetButton.addEventListener("click", () => {
      if (searchInput) searchInput.value = "";
      if (categorySelect) categorySelect.value = "";
      applyCatalogFilter();
    });
  }
});
