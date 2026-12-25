const mapElement = document.getElementById("track-map");
const statusElement = document.getElementById("status");
const dataUrl = mapElement.dataset.url;

const map = L.map("track-map").setView([40.0, -72.2], 7);

L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    referrerPolicy: "strict-origin-when-cross-origin",
    maxZoom: 19,
    attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
}).addTo(map);

async function loadTrack() {
    const response = await fetch(dataUrl);
    if (!response.ok) {
        throw new Error("Server answered with status " + response.status);
    }

    const data = await response.json();
    const pings = data.pings;

    if (pings.length === 0) {
        statusElement.textContent = "No pings recorded for this shark yet.";
        return;
    }

    const points = pings.map(function (ping) {
        return [ping.latitude, ping.longitude];
    });

    const line = L.polyline(points, { color: "#1d3557", weight: 3 }).addTo(map);

    pings.forEach(function (ping, index) {
        const isLatest = index === pings.length - 1;

        const dot = L.circleMarker([ping.latitude, ping.longitude], {
            radius: isLatest ? 8 : 4,
            color: isLatest ? "#b00020" : "#1d3557",
            fillOpacity: 0.9,
        }).addTo(map);

        dot.bindTooltip(new Date(ping.timestamp).toLocaleString());
    });

    if (points.length === 1) {
        map.setView(points[0], 8);
    } else {
        map.fitBounds(line.getBounds(), { padding: [30, 30] });
    }

    statusElement.textContent =
        pings.length + " pings shown (" + data.shark.name + ").";
}

loadTrack().catch(function (error) {
    console.error(error);
    statusElement.textContent = "Could not load the path. See the console.";
});