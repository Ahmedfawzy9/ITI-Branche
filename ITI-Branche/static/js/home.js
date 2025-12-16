const map = L.map("map").setView([30.0444, 31.2357], 6);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 18,
}).addTo(map);

fetch("http://localhost:8080/geoserver/isi/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=isi:iti-Branches&outputFormat=application/json")
  .then(res => res.json())
  .then(data => {
    const count = data.features.length;
    document.getElementById("branchCount").textContent = count;

    L.geoJSON(data, {
      onEachFeature: (f, layer) => {
        const props = f.properties;
        const [x, y] = f.geometry.coordinates;
        layer.bindPopup(`
          <strong>${props.name || "N/A"}</strong><br>
          Longitude: ${x.toFixed(5)}<br>
          Latitude: ${y.toFixed(5)}<br>
          Track: ${props.tracks || "N/A"}
        `);
      },
    }).addTo(map);
  })
  .catch(err => {
    document.getElementById("branchCount").textContent = "Error";
    console.error(err);
  });
