const map = L.map("map").setView([30.0444, 31.2357], 6);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 18 }).addTo(map);

let marker;
map.on("click", function (e) {
  const lat = e.latlng.lat;
  const lng = e.latlng.lng;
  document.getElementById("x").value = lng;
  document.getElementById("y").value = lat;

  if (marker) map.removeLayer(marker);
  marker = L.marker([lat, lng]).addTo(map);
});

function submitBranch() {
  const name = document.getElementById("name").value;
  const x = document.getElementById("x").value;
  const y = document.getElementById("y").value;
  const tracks = document.getElementById("tracks").value;

  if (!name || !x || !y || !tracks) {
    alert("Please fill all fields");
    return;
  }

  fetch("/add_branch", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, x, y, tracks }),
  })
    .then((res) => res.json())
    .then((data) => {
      alert(data.message);
    })
    .catch((err) => {
      console.error(err);
      alert("Error adding branch");
    });
}
