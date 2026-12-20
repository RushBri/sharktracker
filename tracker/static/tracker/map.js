const mapElement = document.getElementById("map");
const statusElement = document.getElementById("status");
const dataUrl = mapElement.dataset.url;

const map = L.map("map").setView([40.0, -72.2], 7);

L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
}).addTo(map);

function buildPopup(shark) {
    const container = document.createElement("div");

    const title = document.createElement("strong");
    title.textContent = shark.name;

    const species = document.createElement("div");
    species.textContent = shark.species;

    const lastSeen = document.createElement("div");
    lastSeen.textContent =
        "Last ping: " + new Date(shark.timestamp).toLocaleString();

    const link = document.createElement("a");
    link.href = shark.detail_url;
    link.textContent = "View details and path";

    container.appendChild(title);
    container.appendChild(species);
    container.appendChild(lastSeen);

    if (shark.is_simulated) {
        const tag = document.createElement("div");
        tag.textContent = "SIMULATED";
        tag.style.color = "#b00020";
        tag.style.fontWeight = "bold";
        container.appendChild(tag);
    }

    container.appendChild(link);

    return container;
}

async function loadSharks() {
    const response = await fetch(dataUrl);
    if (!response.ok) {
        throw new Error("Server answered with status " + response.status);
    }

    const data = await response.json();

    for (const shark of data.sharks) {
        const marker = L.marker([shark.latitude, shark.longitude]).addTo(map);
        marker.bindPopup(buildPopup(shark));
    }

    statusElement.textContent = data.sharks.length + " sharks shown (simulated).";
}

loadSharks().catch(function (error) {
    console.error(error);
    statusElement.textContent = "Could not load shark data. See the console.";
});