// Tabs, and which panel opens first (a shared live-mix link opens Live mix).
import { $ } from "./util.js";
import { initEditor } from "./editor.js";
import { initLive } from "./live.js";
import { initPicker } from "./picker.js";

const tabs = ["editor", "live"];

function show(name, push = true) {
  for (const t of tabs) {
    $(`#tab-${t}`).setAttribute("aria-selected", String(t === name));
    $(`#${t}`).hidden = t !== name;
  }
  if (name === "live") initLive();
  if (push) {
    const h = name === "live" ? (location.hash.startsWith("#live") ? location.hash : "#live") : "#";
    history.replaceState(null, "", h === "#" ? location.pathname + location.search : h);
  }
}

for (const t of tabs) $(`#tab-${t}`).addEventListener("click", () => show(t));

initEditor();
initPicker();
show(location.hash.startsWith("#live") ? "live" : "editor", false);
