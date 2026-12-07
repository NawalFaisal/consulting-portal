const STATUSES = ["New", "Contacted", "Won", "Lost"];
const loginSection = document.getElementById("login-section");
const dashboard = document.getElementById("dashboard");

const token = () => sessionStorage.getItem("token");

function render() {
  loginSection.classList.toggle("hidden", Boolean(token()));
  dashboard.classList.toggle("hidden", !token());
  if (token()) {
    loadInquiries();
    loadBookings();
  }
}

document.getElementById("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const error = document.getElementById("login-error");

  try {
    const result = await api("/auth/login", {
      method: "POST",
      body: Object.fromEntries(new FormData(event.target)),
    });
    sessionStorage.setItem("token", result.token);
    error.textContent = "";
    render();
  } catch (err) {
    error.textContent = err.message;
    error.className = "notice error";
  }
});

document.getElementById("logout").addEventListener("click", () => {
  sessionStorage.removeItem("token");
  render();
});

async function loadInquiries() {
  const rows = document.getElementById("inquiry-rows");

  try {
    const inquiries = await api("/inquiries", { token: token() });
    rows.innerHTML = inquiries
      .map((inquiry) => {
        const options = STATUSES.map(
          (s) =>
            `<option ${s === inquiry.status ? "selected" : ""}>${s}</option>`
        ).join("");
        return `<tr>
            <td>${inquiry.company_name}</td>
            <td>${inquiry.contact_name}<br><small>${inquiry.email}</small></td>
            <td>${inquiry.message}</td>
            <td><select data-id="${inquiry.id}">${options}</select></td>
          </tr>`;
      })
      .join("");

    rows.querySelectorAll("select").forEach((select) => {
      select.addEventListener("change", () => updateStatus(select));
    });
  } catch (err) {
    expireIfUnauthorized(err);
  }
}

async function updateStatus(select) {
  try {
    await api("/inquiries/" + select.dataset.id, {
      method: "PATCH",
      body: { status: select.value },
      token: token(),
    });
  } catch (err) {
    expireIfUnauthorized(err);
    loadInquiries();
  }
}

async function loadBookings() {
  const list = document.getElementById("booking-list");

  try {
    const bookings = await api("/bookings", { token: token() });
    list.innerHTML = bookings.length
      ? bookings
          .map(
            (b) =>
              `<li>${new Date(b.slot.start_time).toLocaleString()} &mdash;
               ${b.company_name} (${b.client_name}, ${b.email})</li>`
          )
          .join("")
      : "<li>No consultations booked yet.</li>";
  } catch (err) {
    expireIfUnauthorized(err);
  }
}

function expireIfUnauthorized(err) {
  if (err.status === 401) {
    sessionStorage.removeItem("token");
    render();
  }
}

render();