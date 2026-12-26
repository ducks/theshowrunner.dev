const toggle = document.querySelector("#theme");
function labelTheme() {
  toggle.title =
    "Switch to " + (root.dataset.theme === "dark" ? "light" : "dark") + " mode";
  toggle.setAttribute("aria-label", toggle.title);
}
labelTheme();
toggle.onclick = () => {
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
  try {
    localStorage.setItem(themeKey, root.dataset.theme);
  } catch {}
  if (location.search.includes("theme=")) {
    const url = new URL(location.href);
    url.searchParams.delete("theme");
    history.replaceState(null, "", url);
  }
  labelTheme();
};

const title = document.querySelector(".wordmark");
if (title && document.fonts) {
  document.fonts
    .load("700 100px Cartridge", "SHOWRUNNER")
    .then((faces) => {
      if (faces.length) title.classList.add("loaded");
    })
    .catch(() => {
      /* Keep the system font when the licensed font is absent. */
    });
}
const dialog = document.querySelector("dialog");
const read = document.querySelector("#read");
if (dialog && read) {
  read.addEventListener("click", () => {
    dialog.showModal();
    dialog.scrollTop = 0;
  });
  dialog
    .querySelector("button")
    .addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => read.focus({ preventScroll: true }));
}

const swap = document.querySelector("#swap");
if (swap) {
  const beats = document.querySelector("#beats");
  const result = document.querySelector("#result");
  const warning = result.textContent;
  swap.addEventListener("click", () => {
    beats.append(beats.firstElementChild);
    const passed = result.classList.toggle("ok");
    result.textContent = passed
      ? "Passed. Jules reads the email before mentioning the new time."
      : warning;
  });
}

const copy = document.querySelector("#copy");
if (copy) {
  const commands = document.querySelector("#commands");
  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(commands.textContent);
      copy.textContent = "Copied";
    } catch {
      commands.focus();
      window.getSelection().selectAllChildren(commands);
      copy.textContent = "Selected — copy manually";
    }
  });
}
