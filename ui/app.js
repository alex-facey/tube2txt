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
const folderLabel = document.getElementById("folder");
const folderButton = document.getElementById("folder-btn");
const downloadButton = document.getElementById("download-btn");
const resultBox = document.getElementById("result");
const resultLine = document.getElementById("result-line");
const noCaptionsHead = document.getElementById("no-captions-head");
const noCaptionsList = document.getElementById("no-captions");
const failedHead = document.getElementById("failed-head");
const failedList = document.getElementById("failed");
const stopButton = document.getElementById("stop-btn");
const runBox = document.getElementById("run");
const bar = document.getElementById("bar");
const barFill = document.getElementById("bar-fill");
const barCount = document.getElementById("bar-count");
const log = document.getElementById("log");
const progressRow = document.getElementById("progress");
const optionsBox = document.getElementById("options");
const formats = document.getElementById("formats");
const headerBox = document.getElementById("header");
const templateInput = document.getElementById("template");
const preview = document.getElementById("preview");
const cleanBox = document.getElementById("clean");
const mergeBox = document.getElementById("merge");
const copyButton = document.getElementById("copy-btn");
const afterInput = document.getElementById("after");
const beforeInput = document.getElementById("before");
const minInput = document.getElementById("min-minutes");
const maxInput = document.getElementById("max-minutes");
const shortsBox = document.getElementById("skip-shorts");
const liveBox = document.getElementById("skip-live");
const historyCount = document.getElementById("history-count");
const clearButton = document.getElementById("clear-btn");
const skippedHead = document.getElementById("skipped-head");
const skippedList = document.getElementById("skipped");

let videos = [];
let folder = "";
let collectionName = "";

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
  videos = result.videos;
  collectionName = result.name;
  copyButton.hidden = true;
  resultBox.hidden = true;
  runBox.hidden = true;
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
  updatePreview();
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

list.addEventListener("change", () => {
  updateTally();
  updatePreview();
});

function currentOptions() {
  return {
    format: formats.querySelector("input:checked").value,
    template: templateInput.value,
    header: headerBox.checked,
    clean: cleanBox.checked,
    merge: mergeBox.checked,
    after: afterInput.value,
    before: beforeInput.value,
    min_minutes: minInput.value,
    max_minutes: maxInput.value,
    skip_shorts: shortsBox.checked,
    skip_live: liveBox.checked,
  };
}

// it greys out choces that dont work with the chosen file type
function syncOptions() {
  const { format, merge } = currentOptions();
  headerBox.disabled = format === "srt" || format === "ai";
  mergeBox.disabled = format === "srt" || format === "vtt";
  templateInput.disabled = merge && !mergeBox.disabled;
}

// it asks python for the name, so the preview follows the same rules as the real file
async function updatePreview() {
  const video = tickedVideos()[0] || videos[0];
  if (!video) return;
  preview.textContent = await window.pywebview.api.preview_name(currentOptions(), video, collectionName);
  preview.title = preview.textContent;
}

function showOptions(saved) {
  const choice = formats.querySelector(`input[value="${saved.format}"]`);
  if (choice) choice.checked = true;
  templateInput.value = saved.template || "{title}";
  headerBox.checked = saved.header === true;
  cleanBox.checked = saved.clean === true;
  mergeBox.checked = saved.merge === true;
  afterInput.value = saved.after || "";
  beforeInput.value = saved.before || "";
  minInput.value = saved.min_minutes || "";
  maxInput.value = saved.max_minutes || "";
  shortsBox.checked = saved.skip_shorts === true;
  liveBox.checked = saved.skip_live === true;
  syncOptions();
}

async function showHistory() {
  const total = await window.pywebview.api.history_count();
  historyCount.textContent = `${total} downloaded`;
  clearButton.hidden = total === 0;
}

clearButton.addEventListener("click", async () => {
  await window.pywebview.api.clear_history();
  showHistory();
});

optionsBox.addEventListener("change", () => {
  syncOptions();
  updatePreview();
  window.pywebview.api.save_options(currentOptions());
});

templateInput.addEventListener("input", updatePreview);
templateInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") templateInput.blur();
});

function showFolder(path) {
  folder = path || "";
  folderLabel.textContent = folder || "No folder chosen";
  folderLabel.title = folder;
}

function fillList(headElement, listElement, items, describe) {
  listElement.replaceChildren();
  for (const item of items) {
    const li = document.createElement("li");
    li.textContent = describe(item);
    listElement.appendChild(li);
  }
  headElement.hidden = items.length === 0;
}

function showResult(outcome) {
  const { saved, no_captions, failed, skipped, stopped, merged } = outcome;
  resultLine.textContent = `${stopped ? "Stopped. " : ""}Saved ${saved.length} / No captions ${no_captions.length} / Failed ${failed.length} / Skipped ${skipped.length}`;
  if (merged) addLog(`merged: ${merged.file} (~${merged.tokens.toLocaleString("en-US")} tokens)`);
  copyButton.textContent = "Copy all";
  copyButton.hidden = saved.length === 0;
  fillList(noCaptionsHead, noCaptionsList, no_captions, (video) => video.title);
  fillList(failedHead, failedList, failed, (video) => `${video.title} (${video.reason})`);
  fillList(skippedHead, skippedList, skipped, (video) => `${video.title} (${video.reason})`);
  resultBox.hidden = false;
}

function tickedVideos() {
  const ids = new Set([...rowBoxes()].filter((box) => box.checked).map((box) => box.dataset.id));
  return videos.filter((video) => ids.has(video.id));
}

folderButton.addEventListener("click", async () => {
  const chosen = await window.pywebview.api.pick_folder();
  if (chosen) showFolder(chosen);
});

function setRunning(running) {
  downloadButton.hidden = running;
  stopButton.hidden = !running;
  stopButton.disabled = false;
  stopButton.textContent = "Stop";
  findButton.disabled = running;
  folderButton.disabled = running;
  optionsBox.hidden = running;
  progressRow.hidden = !running;
}

function showProgress(done, total) {
  barFill.style.width = `${total ? (done / total) * 100 : 0}%`;
  barCount.textContent = `${done} / ${total}`;
  bar.setAttribute("aria-valuemax", total);
  bar.setAttribute("aria-valuenow", done);
}

function addLog(text) {
  const li = document.createElement("li");
  li.textContent = text;
  log.appendChild(li);
  log.scrollTop = log.scrollHeight;
}
// it hangs off window because python calls it by name
window.onProgress = ({ done, total, title, status, reason, tokens }) => {
  const labels = { saved: "saved", added: "added", no_captions: "no captions", failed: `failed (${reason})`, skipped: `skipped (${reason})` };
  let line = `${labels[status]}: ${title}`;
  if (status === "saved" || status === "added") {
    line += ` (~${tokens.toLocaleString("en-US")} tokens)`;
    if (reason) line += ` [${reason}]`;
  }
  showProgress(done, total);
  addLog(line);
};

// start_download returns before the work is finished so the final result has to arrive separately 
window.onDone = (outcome) => {
  setRunning(false);
  showHistory();
  if (outcome.ok) {
    showResult(outcome);
    addLog(outcome.stopped ? "stopped." : "done.");
  } else {
    statusLine.textContent = outcome.error;
  }
};

downloadButton.addEventListener("click", async () => {
  statusLine.textContent = "";
  const ticked = tickedVideos();
  setRunning(true);
  resultBox.hidden = true;
  copyButton.hidden = true;
  log.replaceChildren();
  showProgress(0, ticked.length);
  runBox.hidden = ticked.length === 0 || !folder;
  try {
    const started = await window.pywebview.api.start_download(ticked, folder, currentOptions(), collectionName);
    if (!started.ok) {
      statusLine.textContent = started.error;
      setRunning(false);
      runBox.hidden = true;
    }
  } catch (error) {
    statusLine.textContent = "Could not reach the app. Try restarting it.";
    setRunning(false);
  }
});

// the page does the copying and shows a message if it fails
copyButton.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(await window.pywebview.api.get_transcripts());
    copyButton.textContent = "Copied";
  } catch (error) {
    statusLine.textContent = "Could not copy. Try again.";
  }
});

stopButton.addEventListener("click", async () => {
  stopButton.disabled = true;
  stopButton.textContent = "Stopping...";
  await window.pywebview.api.stop_download();
});

window.addEventListener("pywebviewready", async () => {
  const saved = await window.pywebview.api.get_settings();
  showFolder(saved.folder);
  showOptions(saved);
  showHistory();
});
