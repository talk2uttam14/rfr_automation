export const byId = (id) => document.getElementById(id);
const token = document.querySelector('meta[name="release-token"]').content;

export async function api(url, data) {
  const options = {};
  if (data !== undefined) {
    options.method = "POST";
    options.headers = { "X-Release-Token": token };
    if (data instanceof FormData) options.body = data;
    else {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(data);
    }
  }
  const response = await fetch(url, options);
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "The portal could not complete the request.");
  return result;
}

export function error(message = "") {
  byId("error").textContent = message;
  byId("error").hidden = !message;
}

export function watch(url, update, active) {
  return new Promise((resolve) => {
    async function poll() {
      try {
        const state = await api(url);
        update(state);
        if (active(state)) setTimeout(poll, 1200);
        else resolve(state);
      } catch (problem) {
        error(problem.message);
        resolve(null);
      }
    }
    poll();
  });
}
