const tableBody = document.querySelector("#branchesTable tbody");

fetch("http://localhost:8080/geoserver/isi/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=isi:iti-Branches&outputFormat=application/json")
  .then(res => res.json())
  .then(data => {
    data.features.forEach(f => {
      const name = f.properties.name || "N/A";
      const track = f.properties.track || "N/A";
      const [x, y] = f.geometry.coordinates;
      const row = `
        <tr>
          <td>${name}</td>
          <td>${x.toFixed(5)}</td>
          <td>${y.toFixed(5)}</td>
          <td>${track}</td>
        </tr>`;
      tableBody.insertAdjacentHTML("beforeend", row);
    });
  })
  .catch(err => {
    console.error("Error loading data:", err);
    tableBody.innerHTML = `<tr><td colspan="4">Error loading data</td></tr>`;
  });
