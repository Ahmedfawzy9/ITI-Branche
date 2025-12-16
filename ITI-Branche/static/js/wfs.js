async function loadWFSData(map) {
    try {
        const res = await fetch("/proxy_wfs");
        const data = await res.json();

        if (!data.features) throw new Error("Invalid data");

        data.features.forEach(f => {
            const [lon, lat] = f.geometry.coordinates;
            const name = f.properties.name || "Unnamed";
            const tracks = f.properties.tracks || "N/A";

            L.marker([lat, lon])
                .addTo(map)
                .bindPopup(`<b>${name}</b><br>📍 ${lat}, ${lon}<br>🎯 ${tracks}`);
        });
    } catch (err) {
        alert("Error loading WFS data");
        console.error(err);
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const map = L.map("map").setView([30.0444, 31.2357], 6);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: "&copy; OpenStreetMap"
    }).addTo(map);

    loadWFSData(map);
});
