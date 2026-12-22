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
const folderLabels = document.querySelectorAll(".folder");
const downloadButton = document.getElementById("download-btn");
const resultBox = document.getElementById("result");
const resultLine = document.getElementById("result-line");
const noCaptionsHead = document.getElementById("no-captions-head");
const noCaptionsList = document.getElementById("no-captions");
const failedHead = document.getElementById("failed-head");
const failedList = document.getElementById("failed");
const stopButton = document.getElementById("stop-btn");
const newButton = document.getElementById("new-btn");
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
const navLinks = document.querySelectorAll(".nav a[data-page]");
const watchForm = document.getElementById("watch-form");
const watchInput = document.getElementById("watch-link");
const watchButton = document.getElementById("watch-btn");
const watchStatus = document.getElementById("watch-status");
const watchTotal = document.getElementById("watch-total");
const watchEmpty = document.getElementById("watch-empty");
const watchLog = document.getElementById("watch-log");
const watchFolderButton = document.getElementById("watch-folder-btn");
const watchStopButton = document.getElementById("watch-stop-btn");
const lastCheck = document.getElementById("last-check");
const channelList = document.getElementById("channels");
const channelTemplate = document.getElementById("channel-template");
const dailyBox = document.getElementById("daily");
const checkButton = document.getElementById("check-btn");
const splitRow = document.getElementById("split-row");
const splitInput = document.getElementById("split-tokens");
const historyTotal = document.getElementById("history-total");
const historyEmpty = document.getElementById("history-empty");
const historyList = document.getElementById("history-list");
const historyClearButton = document.getElementById("history-clear-btn");
const pastTemplate = document.getElementById("past-template");
const settingsStatus = document.getElementById("settings-status");
const settingsFolderButton = document.getElementById("settings-folder-btn");
const settingsDaily = document.getElementById("settings-daily");
const settingsSplit = document.getElementById("settings-split");
const dailyBoxes = [dailyBox, settingsDaily];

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
  showSetup();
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
    split_tokens: splitInput.value,
  };
}

// it greys out choces that dont work with the chosen file type
function syncOptions() {
  const { format, merge } = currentOptions();
  headerBox.disabled = format === "srt" || format === "ai";
  mergeBox.disabled = format === "srt" || format === "vtt";
  templateInput.disabled = merge && !mergeBox.disabled;
  splitRow.hidden = !merge || mergeBox.disabled;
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
  splitInput.value = saved.split_tokens || 150000;
  settingsSplit.value = splitInput.value;
  syncOptions();
}
// rebuilds the list each time so its fresh after eveyr download or lcear
async function showHistory() {
  const entries = await window.pywebview.api.history_entries();
  historyCount.textContent = `${entries.length} downloaded`;
  historyTotal.textContent = `${entries.length} ${entries.length === 1 ? "video" : "videos"}`;
  clearButton.hidden = entries.length === 0;
  historyClearButton.hidden = entries.length === 0;
  historyEmpty.hidden = entries.length > 0;
  historyList.hidden = entries.length === 0;
  historyList.replaceChildren();
  for (const entry of entries) {
    const row = pastTemplate.content.cloneNode(true);
    const [channel, saved] = row.querySelectorAll(".meta");
    row.querySelector(".title").textContent = entry.title;
    row.querySelector(".title").title = entry.title;
    channel.textContent = entry.channel;
    saved.textContent = entry.saved;
    historyList.appendChild(row);
  }
}

async function clearHistory() {
  await window.pywebview.api.clear_history();
  showHistory();
}

clearButton.addEventListener("click", clearHistory);
historyClearButton.addEventListener("click", clearHistory);

optionsBox.addEventListener("change", () => {
  settingsSplit.value = splitInput.value;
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
  for (const label of folderLabels) {
    label.textContent = folder || "No folder chosen";
    label.title = folder;
  }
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
  resultLine.title = resultLine.textContent;
  for (const part of merged || []) addLog(`merged: ${part.file} (~${part.tokens.toLocaleString("en-US")} tokens)`);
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

async function chooseFolder() {
  const chosen = await window.pywebview.api.pick_folder();
  if (chosen) showFolder(chosen);
}

watchFolderButton.addEventListener("click", chooseFolder);
settingsFolderButton.addEventListener("click", chooseFolder);

function showSetup() {
  optionsBox.hidden = false;
  runBox.hidden = true;
  resultBox.hidden = true;
  copyButton.hidden = true;
  newButton.hidden = true;
  downloadButton.hidden = false;
}

function setRunning(running) {
  downloadButton.hidden = true;
  optionsBox.hidden = true;
  stopButton.hidden = !running;
  stopButton.disabled = false;
  stopButton.textContent = "Stop";
  newButton.hidden = running;
  findButton.disabled = running;
  progressRow.hidden = !running;
  syncBusy();
}

function syncBusy() {
  document.body.classList.toggle("busy", !stopButton.hidden || !watchStopButton.hidden);
}

function showProgress(done, total) {
  barFill.style.setProperty("--p", total ? done / total : 0);
  barFill.classList.toggle("full", total > 0 && done === total);
  barCount.textContent = `${done} / ${total}`;
  bar.setAttribute("aria-valuemax", total);
  bar.setAttribute("aria-valuenow", done);
}

function addLog(text, target = log) {
  const li = document.createElement("li");
  li.textContent = text;
  target.appendChild(li);
  target.scrollTop = target.scrollHeight;
}

function describeVideo({ title, status, reason, tokens }) {
  const labels = { saved: "saved", added: "added", no_captions: "no captions", failed: `failed (${reason})`, skipped: `skipped (${reason})` };
  let line = `${labels[status]}: ${title}`;
  if (status === "saved" || status === "added") {
    line += ` (~${tokens.toLocaleString("en-US")} tokens)`;
    if (reason) line += ` [${reason}]`;
  }
  return line;
}

// it hangs off window because python calls it by name
window.onProgress = (event) => {
  showProgress(event.done, event.total);
  addLog(describeVideo(event));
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
  if (ticked.length === 0) {
    statusLine.textContent = "Tick at least one video.";
    return;
  }
  const target = await window.pywebview.api.ask_download_folder();
  if (!target) return;
  setRunning(true);
  resultBox.hidden = true;
  copyButton.hidden = true;
  log.replaceChildren();
  showProgress(0, ticked.length);
  runBox.hidden = false;
  try {
    const started = await window.pywebview.api.start_download(ticked, target, currentOptions(), collectionName);
    if (!started.ok) {
      statusLine.textContent = started.error;
      setRunning(false);
      showSetup();
    }
  } catch (error) {
    statusLine.textContent = "Could not reach the app. Try restarting it.";
    setRunning(false);
    showSetup();
  }
});

newButton.addEventListener("click", () => {
  statusLine.textContent = "";
  showSetup();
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

for (const link of navLinks) {
  link.addEventListener("click", (event) => {
    event.preventDefault();
    for (const other of navLinks) {
      other.toggleAttribute("aria-current", false);
      document.getElementById(other.dataset.page).hidden = other !== link;
    }
    link.setAttribute("aria-current", "page");
    if (link.dataset.page === "history-page") showHistory();
  });
}

function showLastCheck(last) {
  if (!last) {
    lastCheck.textContent = "Not checked yet";
    return;
  }
  const problems = last.errors ? `, ${last.errors} failed` : "";
  lastCheck.textContent = `Checked ${last.time}: ${last.saved} saved${problems}`;
}

async function showWatchlist() {
  const { channels, last_check } = await window.pywebview.api.get_watchlist();
  channelList.replaceChildren();
  for (const channel of channels) {
    const row = channelTemplate.content.cloneNode(true);
    const button = row.querySelector("button");
    row.querySelector("li").dataset.id = channel.id;
    row.querySelector(".title").textContent = channel.name;
    button.setAttribute("aria-label", `Remove ${channel.name}`);
    button.addEventListener("click", async () => {
      await window.pywebview.api.remove_channel(channel.id);
      showWatchlist();
    });
    channelList.appendChild(row);
  }
  watchTotal.textContent = `${channels.length} ${channels.length === 1 ? "channel" : "channels"}`;
  watchEmpty.hidden = channels.length > 0;
  channelList.hidden = channels.length === 0;
  showLastCheck(last_check);
  return channels;
}

function setChecking(checking) {
  checkButton.hidden = checking;
  watchStopButton.hidden = !checking;
  watchStopButton.disabled = false;
  watchStopButton.textContent = "Stop";
  watchButton.disabled = checking;
  watchFolderButton.disabled = checking;
  for (const button of channelList.querySelectorAll("button")) button.disabled = checking;
  syncBusy();
}

async function checkWatchlist() {
  watchStatus.textContent = "";
  watchLog.replaceChildren();
  watchLog.hidden = true;
  setChecking(true);
  try {
    const started = await window.pywebview.api.check_watchlist();
    if (!started.ok) {
      watchStatus.textContent = started.error;
      setChecking(false);
    }
  } catch (error) {
    watchStatus.textContent = "Could not reach the app. Try restarting it.";
    setChecking(false);
  }
}

function describeState({ state, saved, waiting }) {
  if (state === "checking") return "checking";
  if (state === "error") return "could not check";
  const parts = [];
  if (saved) parts.push(`${saved} saved`);
  if (waiting) parts.push(`${waiting} to retry`);
  return parts.join(", ") || "up to date";
}

window.onChannel = (event) => {
  const row = [...channelList.children].find((item) => item.dataset.id === event.id);
  if (!row) return;
  row.classList.toggle("checking", event.state === "checking");
  row.querySelector(".state").textContent = describeState(event);
};

window.onWatchProgress = (event) => {
  watchLog.hidden = false;
  addLog(describeVideo(event), watchLog);
};

window.onWatchDone = (outcome) => {
  setChecking(false);
  showHistory();
  if (!outcome.ok) {
    for (const row of channelList.children) row.classList.remove("checking");
    watchStatus.textContent = outcome.error;
  } else if (outcome.stopped) {
    watchStatus.textContent = "Stopped. The rest will be checked next time.";
  } else {
    showLastCheck(outcome);
  }
};

watchForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  watchStatus.textContent = "";
  watchButton.disabled = true;
  checkButton.disabled = true;
  watchButton.textContent = "Adding...";
  try {
    const added = await window.pywebview.api.add_channel(watchInput.value);
    if (added.ok) {
      watchInput.value = "";
      watchCursor();
      await showWatchlist();
    } else {
      watchStatus.textContent = added.error;
    }
  } catch (error) {
    watchStatus.textContent = "Could not reach the app. Try restarting it.";
  } finally {
    watchButton.disabled = false;
    checkButton.disabled = false;
    watchButton.textContent = "Watch channel";
  }
});

checkButton.addEventListener("click", checkWatchlist);

watchStopButton.addEventListener("click", async () => {
  watchStopButton.disabled = true;
  watchStopButton.textContent = "Stopping...";
  await window.pywebview.api.stop_download();
});

async function changeDaily(event) {
  const on = event.target.checked;
  watchStatus.textContent = "";
  settingsStatus.textContent = "";
  for (const box of dailyBoxes) {
    box.checked = on;
    box.disabled = true;
  }
  const changed = await window.pywebview.api.set_daily(on);
  for (const box of dailyBoxes) {
    box.checked = changed.ok ? on : !on;
    box.disabled = false;
  }
  //  if windows refuses the change, both checkboxes go back, so they never hsow the wrong state
  if (!changed.ok) {
    watchStatus.textContent = changed.error;
    settingsStatus.textContent = changed.error;
  }
}

for (const box of dailyBoxes) box.addEventListener("change", changeDaily);

// copies the number into the downloads pages box so both pages save the samee setting
settingsSplit.addEventListener("change", () => {
  splitInput.value = settingsSplit.value;
  window.pywebview.api.save_options(currentOptions());
});

// the font is monospace so the cursor position is just letters x 1 ch
function trackCursor(input) {
  const field = input.closest(".field");
  const cursor = field.querySelector(".cursor");
  const update = () => {
    const focused = document.activeElement === input;
    const at = input.selectionStart ?? input.value.length;
    const fits = input.scrollWidth <= input.clientWidth && (at + 1) * cursor.offsetWidth <= input.clientWidth - 16;
    // brings back the normal cursor when the fake one would be wrong, like when the text is selected or too long
    const native = focused && (input.selectionStart !== input.selectionEnd || !fits);
    field.classList.toggle("fake", focused && !native);
    cursor.hidden = native || !(focused || !input.value);
    cursor.style.setProperty("--at", at);
    cursor.style.animation = "none";
    cursor.offsetWidth;
    cursor.style.animation = "";
  };
  for (const name of ["input", "keydown", "keyup", "click", "focus", "blur", "select"]) {
    input.addEventListener(name, () => requestAnimationFrame(update));
  }
  window.addEventListener("resize", update);
  update();
  return update;
}

trackCursor(linkInput);
const watchCursor = trackCursor(watchInput);

window.addEventListener("pywebviewready", async () => {
  const saved = await window.pywebview.api.get_settings();
  showFolder(saved.folder);
  showOptions(saved);
  showHistory();
  const channels = await showWatchlist();
  // starts the check when the app opens
  // waits until the page is ready so the page can show the updates
  if (channels.length > 0) checkWatchlist();
  const daily = await window.pywebview.api.daily_is_on();
  for (const box of dailyBoxes) box.checked = daily;
});
