(() => {
  const $ = (id) => document.getElementById(id);
  const form = $("searchForm");
  const input = form?.querySelector("input[name='city']");
  const suggestions = $("suggestions");
  const dashboard = $("weatherDashboard");
  const welcome = $("welcomeState");
  const errorBanner = $("errorBanner");
  const loading = $("loadingState");
  const favoriteButton = $("favoriteButton");
  let activeCity = null;
  let activeCountry = "";
  let debounceTimer = null;
  let suggestionResults = [];

  function showToast(message) {
    const toastEl = $("appToast");
    if (!toastEl || !window.bootstrap) return;
    toastEl.querySelector(".toast-body").textContent = message;
    bootstrap.Toast.getOrCreateInstance(toastEl, {delay: 2600}).show();
  }
  function setLoading(value) {
    loading.classList.toggle("d-none", !value);
    if (value) errorBanner.classList.add("d-none");
  }
  function showError(message) {
    errorBanner.textContent = message;
    errorBanner.classList.remove("d-none");
  }
  function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
  }
  function iconMarkup(url, alt) {
    return `<img src="${escapeHtml(url)}" alt="${escapeHtml(alt)}" loading="lazy">`;
  }
  function renderWeather(data) {
    const c = data.current;
    activeCity = c.city;
    activeCountry = c.country || "";
    if (input) input.value = c.city;
    $("locationName").textContent = [c.city, c.country].filter(Boolean).join(", ");
    $("updatedAt").textContent = `Last updated ${c.updated}`;
    $("currentDate").textContent = new Date().toLocaleDateString(undefined, {weekday:"long", month:"short", day:"numeric"});
    $("temperature").textContent = c.temperature;
    $("feelsLike").textContent = c.feels_like;
    $("feelsDetail").textContent = `${c.feels_like}°C`;
    $("conditionPill").textContent = c.condition.toUpperCase();
    $("description").textContent = c.description;
    $("currentIcon").src = c.icon;
    $("currentIcon").alt = c.condition;
    $("humidity").textContent = `${c.humidity}%`;
    $("wind").textContent = `${c.wind_speed} km/h`;
    $("windDirection").textContent = `${c.wind_direction} direction`;
    $("pressure").textContent = `${c.pressure} hPa`;
    $("visibility").textContent = `${c.visibility} km`;
    $("clouds").textContent = `${c.clouds}%`;
    $("sunrise").textContent = c.sunrise;
    $("sunset").textContent = c.sunset;
    $("hourlyForecast").innerHTML = data.hourly.map(item => `
      <div class="hour-card"><div class="hour-time">${escapeHtml(item.time)}</div>${iconMarkup(item.icon,item.condition)}
      <strong>${item.temperature}°</strong><small>${escapeHtml(item.condition)}</small></div>`).join("");
    $("dailyForecast").innerHTML = data.daily.map(item => `
      <div class="day-card"><strong>${escapeHtml(item.day)}</strong><div class="day-date">${escapeHtml(item.date)}</div>
      ${iconMarkup(item.icon,item.condition)}<div class="day-condition">${escapeHtml(item.condition)}</div>
      <div class="day-temps"><span>${item.max}°</span><span>${item.min}°</span></div>
      <div class="day-meta"><i class="bi bi-droplet"></i> ${item.humidity}% &nbsp; <i class="bi bi-wind"></i> ${item.wind_speed} km/h</div></div>`).join("");
    dashboard.classList.remove("d-none");
    welcome.classList.add("d-none");
    updateFavoriteButton();
    refreshLists();
  }
  async function loadWeather(params) {
    setLoading(true);
    try {
      const query = new URLSearchParams(params);
      const response = await fetch(`/api/weather/?${query.toString()}`);
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Unable to load weather.");
      renderWeather(data);
    } catch (error) {
      showError(error.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  }
  async function refreshLists() {
    try {
      const [favoritesResponse] = await Promise.all([fetch("/api/favorites/")]);
      const data = await favoritesResponse.json();
      const favorites = $("favoriteCities");
      favorites.innerHTML = data.favorites.length
        ? data.favorites.map(item => `<button class="city-chip" data-city="${escapeHtml(item.city)}">${escapeHtml(item.city)} <span>${escapeHtml(item.country)}</span></button>`).join("")
        : '<p class="empty-note">Save a city to find it here quickly.</p>';
    } catch (_) {}
  }
  async function updateFavoriteButton() {
    if (!activeCity) return;
    try {
      const response = await fetch("/api/favorites/");
      const data = await response.json();
      const isFavorite = data.favorites.some(item => item.city.toLowerCase() === activeCity.toLowerCase());
      favoriteButton.classList.toggle("active", isFavorite);
      favoriteButton.innerHTML = isFavorite
        ? '<i class="bi bi-heart-fill"></i><span>Saved</span>'
        : '<i class="bi bi-heart"></i><span>Save city</span>';
    } catch (_) {}
  }
  async function toggleFavorite() {
    if (!activeCity) return;
    const token = document.querySelector("[name=csrfmiddlewaretoken]")?.value;
    try {
      const response = await fetch("/api/favorites/toggle/", {
        method:"POST", headers:{"Content-Type":"application/json","X-CSRFToken":token},
        body:JSON.stringify({city:activeCity,country:activeCountry})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Could not update favorites.");
      showToast(data.message);
      updateFavoriteButton();
      refreshLists();
    } catch (error) { showToast(error.message); }
  }
  async function getSuggestions(query) {
    try {
      const response = await fetch(`/api/cities/?q=${encodeURIComponent(query)}`);
      const data = await response.json();
      suggestionResults = data.results || [];
      suggestions.innerHTML = suggestionResults.map((item,index) =>
        `<button type="button" class="suggestion-item" data-index="${index}"><i class="bi bi-geo-alt me-2"></i>${escapeHtml(item.label)}</button>`
      ).join("");
      suggestions.classList.toggle("show", suggestionResults.length > 0);
    } catch (_) { suggestions.classList.remove("show"); }
  }
  form?.addEventListener("submit", event => {
    event.preventDefault();
    const city = input.value.trim();
    if (city.length < 2) { showError("Enter at least two characters for a city."); return; }
    suggestions.classList.remove("show");
    loadWeather({city});
  });
  input?.addEventListener("input", () => {
    clearTimeout(debounceTimer);
    const value = input.value.trim();
    if (value.length < 2) { suggestions.classList.remove("show"); return; }
    debounceTimer = setTimeout(() => getSuggestions(value), 350);
  });
  suggestions?.addEventListener("click", event => {
    const button = event.target.closest("[data-index]");
    if (!button) return;
    const item = suggestionResults[Number(button.dataset.index)];
    if (!item) return;
    input.value = item.label;
    suggestions.classList.remove("show");
    loadWeather({lat:item.lat,lon:item.lon});
  });
  $("locationButton")?.addEventListener("click", () => {
    if (!navigator.geolocation) { showError("Geolocation is not supported by this browser."); return; }
    setLoading(true);
    navigator.geolocation.getCurrentPosition(
      position => loadWeather({lat:position.coords.latitude,lon:position.coords.longitude}),
      error => {
        setLoading(false);
        showError(error.code === 1 ? "Location permission was denied. You can search for a city instead." : "Unable to determine your location. Please try again.");
      }, {timeout:10000,maximumAge:300000}
    );
  });
  favoriteButton?.addEventListener("click", toggleFavorite);
  document.addEventListener("click", event => {
    const cityButton = event.target.closest("[data-city]");
    if (cityButton) {
      input.value = cityButton.dataset.city;
      loadWeather({city:cityButton.dataset.city});
    } else if (!event.target.closest(".search-form")) suggestions.classList.remove("show");
  });
  $("themeToggle")?.addEventListener("click", () => {
    document.body.classList.toggle("dark-mode");
    const dark = document.body.classList.contains("dark-mode");
    $("themeToggle").innerHTML = dark ? '<i class="bi bi-sun"></i>' : '<i class="bi bi-moon-stars"></i>';
    try { localStorage.setItem("smart-weather-theme", dark ? "dark" : "light"); } catch (_) {}
  });
  try {
    if (localStorage.getItem("smart-weather-theme") === "dark") {
      document.body.classList.add("dark-mode");
      $("themeToggle").innerHTML = '<i class="bi bi-sun"></i>';
    }
  } catch (_) {}
})();
