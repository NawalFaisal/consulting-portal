const form = document.getElementById("booking-form");
const slotsBox = document.getElementById("slots");
const message = document.getElementById("message");

async function loadSlots() {
  try {
    const slots = await api("/slots");
    if (slots.length === 0) {
      slotsBox.innerHTML = "<p>No open consultation times right now.</p>";
      return;
    }
    slotsBox.innerHTML = slots
      .map((slot) => {
        const start = new Date(slot.start_time);
        const end = new Date(slot.end_time);
        return `<label class="slot">
            <input type="radio" name="slot_id" value="${slot.id}" required>
            ${start.toLocaleDateString()} &middot;
            ${start.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })}
            to ${end.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })}
          </label>`;
      })
      .join("");
  } catch (err) {
    slotsBox.textContent = "Could not load times: " + err.message;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form));

  try {
    await api("/bookings", {
      method: "POST",
      body: { ...data, slot_id: Number(data.slot_id) },
    });
    message.textContent = "Consultation booked.";
    message.className = "notice success";
    form.reset();
  } catch (err) {
    message.textContent = err.message;
    message.className = "notice error";
  }
  loadSlots();
});

loadSlots();