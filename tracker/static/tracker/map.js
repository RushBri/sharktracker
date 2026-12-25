// Find the map box on the page and read the two data addresses from it.
const mapElement = document.getElementById("map");
const sharksUrl = mapElement.dataset.url;
const areasUrl = mapElement.dataset.areasUrl;
const sightingsUrl = mapElement.dataset.sightingsUrl;

// Create the map, centered near Long Island, zoomed out to see the coast.
const map = L.map("map").setView([40.5, -72.5], 7);

// Add the background map pictures (tiles) from OpenStreetMap.
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    referrerPolicy: "strict-origin-when-cross-origin",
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

        const icon = L.divIcon({ className: "shark-marker", iconSize: [16, 16] });
        L.marker([shark.latitude, shark.longitude], { icon: icon })
            .addTo(map)
            .bindPopup(popup);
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
            color: "#FF8A5B",
            dashArray: "6",
        })
            .addTo(map)
            .bindPopup(popup);
    });
}

// Draw one small purple dot per historical sighting, then update the status line.
async function drawSightings() {
    const status = document.getElementById("status");
    const data = await getJson(sightingsUrl);

    if (data === null || data.sightings.length === 0) {
        status.textContent =
            status.textContent =
            status.textContent =
            "Turquoise dots are SIMULATED sharks. Orange circles are beaches you watch: log in and add them under My areas. Historical sightings are unavailable right now.";
        return;
    }

    data.sightings.forEach((sighting) => {
        const popup = document.createElement("div");
        popup.textContent =
            "Historical sighting, " + sighting.date +
            " | " + sighting.dataset +
            " | Credit: " + sighting.credit +
            ", via OBIS | License: " + sighting.license;

        L.circleMarker([sighting.latitude, sighting.longitude], {
            radius: 6,
            color: "#C58BFF",
        })
            .addTo(map)
            .bindPopup(popup);
    });

    status.textContent =
        status.textContent =
        status.textContent =
        "Turquoise dots are SIMULATED sharks. Orange circles are beaches you watch: log in and add them under My areas. Purple dots are historical sightings from OBIS, not live tracking.";
}


drawSharks();
drawAreas();
drawSightings();