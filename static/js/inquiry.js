const form = document.getElementById("inquiry-form");
const message = document.getElementById("message");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const body = Object.fromEntries(new FormData(form));

  try {
    await api("/inquiries", { method: "POST", body });
    message.textContent = "Inquiry received. Amal will be in touch shortly.";
    message.className = "notice success";
    form.reset();
  } catch (err) {
    message.textContent = "Could not submit: " + err.message;
    message.className = "notice error";
  }
});