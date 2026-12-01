const form = document.querySelector("#search-form");
const searchInput = document.querySelector("#kit-search");
const grid = document.querySelector("#kit-grid");
const message = document.querySelector("#results-message");
const count = document.querySelector("#result-count");
const filterButtons = [...document.querySelectorAll(".filter-button")];
const results = document.querySelector(".results");
const detailPanel = document.querySelector("#kit-detail");
const detailContent = document.querySelector("#detail-content");
const detailMessage = document.querySelector("#detail-message");
const detailClose = document.querySelector("#detail-close");

let selectedCategory = "";
let requestNumber = 0;
let detailRequestNumber = 0;
let selectedCard = null;
let currentPage = 1;
let totalPages = 1;
let activeSearch = "";

function addTextElement(parent, tag, className, text) {
  const element = document.createElement(tag);
  element.className = className;
  element.textContent = text || "";
  parent.append(element);
  return element;
}

function addKitImage(parent, kit) {
  const frame = addTextElement(parent, "span", "kit-image", "");
  const placeholder = addTextElement(frame, "span", "image-placeholder", "Image coming soon");
  if (!kit.image_url) return;
  try {
    const url = new URL(kit.image_url, window.location.origin);
    // Only locally hosted, authorized images are displayed.
    if (url.origin !== window.location.origin || !url.pathname.startsWith("/static/")) return;
    const img = document.createElement("img");
    img.alt = kit.name || "Gunpla kit";
    img.loading = "lazy";
    img.hidden = true;
    img.addEventListener("load", () => { img.hidden = false; placeholder.hidden = true; });
    img.addEventListener("error", () => { img.hidden = true; placeholder.hidden = false; });
    frame.append(img);
    img.src = url.href;
  } catch (error) { /* Keep placeholder for invalid URLs. */ }
}

function renderKits(kits, total) {
  grid.replaceChildren();
  count.textContent = `${total.toLocaleString()} ${total === 1 ? "kit" : "kits"}`;

  if (!kits.length) {
    addTextElement(grid, "p", "empty-state", "No kits found. Try another search or grade.");
    return;
  }
  
  for (const kit of kits) {
    const card = addTextElement(grid, "button", "kit-card", "");
    card.type = "button";
    card.setAttribute("aria-label", `View details for ${kit.name}`);
    addKitImage(card, kit);
    const meta = addTextElement(card, "span", "kit-meta", "");
    addTextElement(meta, "span", "grade-badge", kit.grade || kit.category || "Gunpla");
    if (kit.status) addTextElement(meta, "span", "status-badge", kit.status);
    addTextElement(card, "span", "kit-title", kit.name);
    card.addEventListener("click", () => openKitDetails(kit, card));
  }
}

function renderKitDetails(kit) {
  detailContent.replaceChildren();
  addTextElement(detailContent, "h2", "detail-title", kit.name || "Kit details").id = "detail-title";
  addKitImage(detailContent, kit);

  const facts = addTextElement(detailContent, "div", "detail-facts", "");
  for (const [label, value] of [
    ["Grade", kit.grade],
    ["Category", kit.category],
    ["Status", kit.status]
  ]) {
    if (!value) continue;
    const fact = addTextElement(facts, "span", "detail-fact", "");
    const strong = addTextElement(fact, "strong", "", `${label}: `);
    strong.append(document.createTextNode(value));
  }

  addTextElement(detailContent, "h3", "price-heading", "Retailer listings");
  
const prices = Array.isArray(kit.prices) ? [...kit.prices] : [];

function getAvailabilityRank(listing) {
  const status = (listing.availability || "")
    .trim()
    .toLowerCase()
    .replace(/[\s_]+/g, "-");

  if (status === "in-stock") return 0;
  if (status === "pre-order" || status === "preorder") return 1;
  if (status === "out-of-stock") return 2;
  if (status === "discontinued") return 3;

  return 4;
}

function getEstimatedTotal(listing) {
  if (
    listing.price === null ||
    listing.price === undefined ||
    listing.price === "" ||
    listing.shipping_fee === null ||
    listing.shipping_fee === undefined ||
    listing.shipping_fee === ""
  ) {
    return null;
  }

  const price = Number(listing.price);
  const shipping = Number(listing.shipping_fee);

  if (
    !Number.isFinite(price) ||
    !Number.isFinite(shipping) ||
    price < 0 ||
    shipping < 0
  ) {
    return null;
  }

  return price + shipping;
}

prices.sort((a, b) => {
  // Availability takes priority over price.
  const availabilityDifference =
    getAvailabilityRank(a) - getAvailabilityRank(b);

  if (availabilityDifference !== 0) {
    return availabilityDifference;
  }

  // Within each availability group, compare total cost.
  const totalA = getEstimatedTotal(a);
  const totalB = getEstimatedTotal(b);

  // Listings without a calculable total go last in their group.
  if (totalA === null && totalB === null) return 0;
  if (totalA === null) return 1;
  if (totalB === null) return -1;

  return totalA - totalB;
});
  if (!prices.length) {
    addTextElement(detailContent, "p", "detail-empty", "No retailer price listings are available for this kit yet.");
    return;
  }

  const list = addTextElement(detailContent, "div", "price-list", "");
  for (const listing of prices) {
    const item = addTextElement(list, "article", "price-item", "");
    const info = addTextElement(item, "div", "", "");
    addTextElement(info, "p", "price-store", listing.store || "Retailer");

    if (listing.updated_at) {
      const updatedDate = new Date(listing.updated_at);

      if (!Number.isNaN(updatedDate.getTime())) {
        addTextElement(
          info,
          "span",
          "last-updated",
          `Last updated: ${updatedDate.toLocaleDateString("en-US", {
            year: "numeric",
            month: "long",
            day: "numeric",
            timeZone: "UTC"
          })}`
        );
      }
    }

    const metadata = addTextElement(info, "div", "price-meta", "");
    if (listing.availability) addTextElement(metadata, "span", "", `Availability: ${listing.availability}`);
    if (listing.stock !== null && listing.stock !== undefined) {
      addTextElement(metadata, "span", "", `Stock: ${listing.stock}`);
    } else {
      addTextElement(metadata, "span", "", "Stock quantity: Not reported");
    }

    const costs = addTextElement(item, "div", "price-costs", "");
    const validAmount = value => value !== null && value !== undefined && value !== "" && Number.isFinite(Number(value)) && Number(value) >= 0;
    addTextElement(costs, "span", "price-value", validAmount(listing.price)
      ? `Regular price: $${Number(listing.price).toFixed(2)}` : "Price unavailable");
    addTextElement(costs, "span", "shipping-value", validAmount(listing.shipping_fee)
      ? `Shipping: $${Number(listing.shipping_fee).toFixed(2)}` : "Shipping: Not available");
    const estimatedTotal = getEstimatedTotal(listing);
    addTextElement(costs, "span", "estimated-total", estimatedTotal !== null
      ? `Estimated total: $${estimatedTotal.toFixed(2)}` : "Estimated total: Unavailable");

    if (listing.product_url) {
      try {
        const productUrl = new URL(listing.product_url, window.location.origin);
        if (productUrl.protocol === "http:" || productUrl.protocol === "https:") {
          const link = addTextElement(info, "a", "product-link", "View product page");
          link.href = productUrl.href;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
        }
      } catch (error) {
        // Ignore invalid URLs; only backend-provided, valid product links are shown.
      }
    }
  }
}

async function openKitDetails(kit, card) {
  if (kit.id === undefined || kit.id === null) return;
  selectedCard = card;
  results.hidden = true;
  detailPanel.hidden = false;
  detailContent.replaceChildren();
  detailMessage.textContent = "Loading kit details…";
  detailClose.focus();
  detailPanel.scrollIntoView({ behavior: "smooth", block: "start" });

  const currentRequest = ++detailRequestNumber;
  try {
    const response = await fetch(`/gunpla/${encodeURIComponent(kit.id)}`);
    if (!response.ok) throw new Error("Kit details request failed");
    const details = await response.json();
    if (currentRequest !== detailRequestNumber) return;
    renderKitDetails(details);
    detailMessage.textContent = "";
  } catch (error) {
    if (currentRequest !== detailRequestNumber) return;
    detailContent.replaceChildren();
    detailMessage.textContent = "Could not load details for this kit. Please try again.";
  }
}

detailClose.addEventListener("click", () => {
  detailRequestNumber += 1;
  detailPanel.hidden = true;
  results.hidden = false;
  if (selectedCard) selectedCard.focus();
});


function updatePagination(data) {
  const pagination = document.querySelector("#pagination");
  const previousButton = document.querySelector("#previous-page");
  const nextButton = document.querySelector("#next-page");
  const pageInfo = document.querySelector("#page-info");

  currentPage = data.page;
  totalPages = data.total_pages;

  // Controls will be added to index.html next.
  if (!pagination || !previousButton || !nextButton || !pageInfo) return;

  pagination.hidden = totalPages <= 1;

  previousButton.disabled = currentPage <= 1;
  nextButton.disabled = currentPage >= totalPages;

  pageInfo.textContent = `Page ${currentPage} of ${totalPages}`;
}

async function loadKits() {
  const currentRequest = ++requestNumber;
  const params = new URLSearchParams();

  if (activeSearch) params.set("name", activeSearch);
  if (selectedCategory) params.set("category", selectedCategory);

  params.set("page", currentPage);

  const pagination = document.querySelector("#pagination");
  if (pagination) pagination.hidden = true;

  message.textContent = "Loading kits…";
  count.textContent = "";

  try {
    const response = await fetch(`/search?${params.toString()}`);
    if (!response.ok) throw new Error("Kit search failed");

    const data = await response.json();

    if (currentRequest !== requestNumber) return;

    renderKits(data.kits, data.total);
    updatePagination(data);

    message.textContent = "";
  } catch (error) {
    if (currentRequest !== requestNumber) return;

    grid.replaceChildren();
    if (pagination) pagination.hidden = true;

    message.textContent = "Could not load kits. Please refresh the page or try again later.";
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();

  activeSearch = searchInput.value.trim();
  currentPage = 1;

  loadKits();
});

filterButtons.forEach((button) => {
  button.addEventListener("click", () => {
    selectedCategory = button.dataset.category;
    activeSearch = searchInput.value.trim();
    currentPage = 1;

    filterButtons.forEach((item) => {
      const active = item === button;
      item.classList.toggle("is-active", active);
      item.setAttribute("aria-pressed", String(active));
    });

    loadKits();
  });
});

document.querySelector("#previous-page")?.addEventListener("click", () => {
  if (currentPage > 1) {
    currentPage -= 1;
    loadKits();
    results.scrollIntoView({ behavior: "smooth", block: "start" });
  }
});

document.querySelector("#next-page")?.addEventListener("click", () => {
  if (currentPage < totalPages) {
    currentPage += 1;
    loadKits();
    results.scrollIntoView({ behavior: "smooth", block: "start" });
  }
});

loadKits();