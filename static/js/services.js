const box = document.getElementById("services");

api("/services")
  .then((services) => {
    box.innerHTML = services
      .map(
        (s) => `<div class="service">
            <h3>${s.name}</h3>
            <p>${s.description}</p>
            <span class="price">${s.price || ""}</span>
          </div>`
      )
      .join("");
  })
  .catch((err) => {
    box.textContent = "Could not load services: " + err.message;
  });