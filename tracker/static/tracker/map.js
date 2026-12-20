// Find the map box on the page and read the two data addresses from it.
const mapElement = document.getElementById("map");
const sharksUrl = mapElement.dataset.url;
const areasUrl = mapElement.dataset.areasUrl;

// Create the map, centered near Long Island, zoomed out to see the coast.
const map = L.map("map").setView([40.5, -72.5], 7);

// Add the background map pictures (tiles) from OpenStreetMap.
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
}).addTo(map);

// Ask the server for data. Returns the parsed JSON, or null if the request failed.
async function getJson(url) {
    const response = await fetch(url);
    if (!response.ok) {
        console.error("Request failed:", url, response.status);
        return null;
    }
    return await response.json();
}

// Draw one marker per shark.
async function drawSharks() {
    const data = await getJson(sharksUrl);
    if (data === null) {
        return;
    }

    data.sharks.forEach((shark) => {
        const popup = document.createElement("div");

        const title = document.createElement("strong");
        title.textContent = shark.name;
        popup.appendChild(title);

        const details = document.createElement("div");
        details.textContent =
            shark.species + " | last ping " + shark.timestamp +
            (shark.is_simulated ? " (SIMULATED)" : "");
        popup.appendChild(details);

        const link = document.createElement("a");
        link.href = shark.detail_url;
        link.textContent = "View details and path";
        popup.appendChild(link);

        L.marker([shark.latitude, shark.longitude]).addTo(map).bindPopup(popup);
    });
}

// Draw one circle per watched area (empty list if logged out).
async function drawAreas() {
    const data = await getJson(areasUrl);
    if (data === null) {
        return;
    }

    data.areas.forEach((area) => {
        const popup = document.createElement("div");
        popup.textContent = area.name + " (" + area.radius_km + " km)";

        L.circle([area.latitude, area.longitude], {
            radius: area.radius_km * 1000, // kilometers -> meters
            color: "darkorange",
            dashArray: "6",
        })
            .addTo(map)
            .bindPopup(popup);
    });
}

drawSharks();
drawAreas();