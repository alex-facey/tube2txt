const form = document.getElementById("find-form");
const linkInput = document.getElementById("link");
const findButton = document.getElementById("find-btn");
const statusLine = document.getElementById("status");
const panel = document.getElementById("panel");
const kind = document.getElementById("kind");
const nameLabel = document.getElementById("name");
const count = document.getElementById("count");
const selectAll = document.getElementById("select-all");
const selectBox = document.getElementById("select-box");
const tally = document.getElementById("tally");
const list = document.getElementById("list");
const rowTemplate = document.getElementById("row-template");

function formatDuration(seconds) {
  if (!seconds) return "";
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = Math.floor(seconds % 60);
  const pad = (n) => String(n).padStart(2, "0");
  return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
}

function formatDate(yyyymmdd) {
  if (!yyyymmdd || yyyymmdd.length !== 8) return "";
  return `${yyyymmdd.slice(0, 4)}-${yyyymmdd.slice(4, 6)}-${yyyymmdd.slice(6)}`;
}

function rowBoxes() {
  return list.querySelectorAll("input[type=checkbox]");
}

// "Select all" shows a dash when at least one video is ticked but not all of them
function updateTally() {
  const boxes = [...rowBoxes()];
  const ticked = boxes.filter((box) => box.checked).length;
  tally.textContent = `${ticked} of ${boxes.length} ticked`;
  selectAll.checked = ticked > 0;
  selectBox.classList.toggle("partial", ticked > 0 && ticked < boxes.length);
}

function renderVideos(result) {
  list.replaceChildren();
  for (const video of result.videos) {
    const row = rowTemplate.content.cloneNode(true);
    const box = row.querySelector("input");
    box.dataset.id = video.id;
// text content is used for titles because thats browser property for it
    row.querySelector(".title").textContent = video.title;
    row.querySelector(".meta").textContent = formatDate(video.date);
    row.querySelector(".len").textContent = formatDuration(video.duration);
    list.appendChild(row);
  }
  kind.textContent = result.kind;
  nameLabel.textContent = result.name;
  count.textContent = `${result.videos.length} ${result.videos.length === 1 ? "video" : "videos"} found`;
  panel.hidden = false;
  list.style.animation = "none";
  list.offsetHeight; //reading it forces the browser to restart the reveal animation so the list animates again on every search
  list.style.animation = "";
  updateTally();
}

function setBusy(busy) {
  findButton.disabled = busy;
  findButton.textContent = busy ? "Finding..." : "Find videos";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusLine.textContent = "";
  panel.hidden = true;
  setBusy(true);
  try {
    const result = await window.pywebview.api.find_videos(linkInput.value);
    if (result.ok) {
      renderVideos(result);
    } else {
      statusLine.textContent = result.error;
    }
  } catch (error) {
    statusLine.textContent = "Could not reach the app. Try restarting it.";
  } finally {
    setBusy(false);
  }
});

selectAll.addEventListener("change", () => {
  for (const box of rowBoxes()) box.checked = selectAll.checked;
  updateTally();
});

list.addEventListener("change", updateTally);
