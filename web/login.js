import { api, byId, error } from "./api.js";

const form = byId("login-form");
const button = byId("login");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  error();
  button.disabled = true;
  button.textContent = "Checking with Jira…";
  try {
    await api("/api/login", {
      username: form.username.value.trim(),
      token: form.token.value.trim(),
    });
    location.href = "/dashboard";
  } catch (problem) {
    error(problem.message);
    button.disabled = false;
    button.textContent = "Sign in →";
  }
});
