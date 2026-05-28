const form = document.querySelector("#converter-form");
const dropZone = document.querySelector("#drop-zone");
const fileInput = document.querySelector("#image-input");
const selectedFile = document.querySelector("#selected-file");
const outputFormat = document.querySelector("#format");
const quality = document.querySelector("#quality");
const qualityOutput = document.querySelector("#quality-output");
const qualityField = document.querySelector("#quality-field");
const convertButton = document.querySelector("#convert-button");
const feedback = document.querySelector("#feedback");
const visualCard = document.querySelector(".cube-card");

function showFile(file) {
  if (!file) {
    selectedFile.hidden = true;
    return;
  }
  const size = file.size / (1024 * 1024);
  selectedFile.textContent = `${file.name} - ${size.toFixed(2)} MB`;
  selectedFile.hidden = false;
}

function setFeedback(message = "", type = "") {
  feedback.textContent = message;
  feedback.className = `feedback ${type}`.trim();
}

function updateQualityState() {
  const supportsQuality = ["jpg", "webp"].includes(outputFormat.value);
  quality.disabled = !supportsQuality;
  qualityField.classList.toggle("disabled", !supportsQuality);
}

fileInput.addEventListener("change", () => {
  showFile(fileInput.files[0]);
  setFeedback();
});

["dragenter", "dragover"].forEach((eventName) => {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropZone.classList.add("drag-active");
  });
});

["dragleave", "drop"].forEach((eventName) => {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropZone.classList.remove("drag-active");
  });
});

dropZone.addEventListener("drop", (event) => {
  const [file] = event.dataTransfer.files;
  if (!file || !file.type.startsWith("image/")) {
    setFeedback("Please drop a valid image file.", "error");
    return;
  }
  const transfer = new DataTransfer();
  transfer.items.add(file);
  fileInput.files = transfer.files;
  showFile(file);
  setFeedback();
});

quality.addEventListener("input", () => {
  qualityOutput.textContent = `${quality.value}%`;
});

outputFormat.addEventListener("change", updateQualityState);
updateQualityState();

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!fileInput.files.length) {
    setFeedback("Choose an image before converting.", "error");
    return;
  }

  const data = new FormData(form);
  data.set("keep_aspect", form.elements.keep_aspect.checked.toString());
  convertButton.disabled = true;
  convertButton.querySelector("span").textContent = "Converting...";
  setFeedback("Preparing your download...");

  try {
    const response = await fetch("/api/convert", { method: "POST", body: data });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || "Conversion failed.");
    }

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const disposition = response.headers.get("Content-Disposition") || "";
    const matchedName = disposition.match(/filename="?([^"]+)"?/i);
    const download = document.createElement("a");
    download.href = url;
    download.download = matchedName ? matchedName[1] : `converted-image.${outputFormat.value}`;
    download.click();
    URL.revokeObjectURL(url);
    setFeedback("Conversion complete. Your download has started.", "success");
  } catch (error) {
    setFeedback(error.message, "error");
  } finally {
    convertButton.disabled = false;
    convertButton.querySelector("span").textContent = "Convert image";
  }
});

document.addEventListener("mousemove", (event) => {
  if (window.innerWidth < 970 || !visualCard) {
    return;
  }
  const horizontal = (event.clientX / window.innerWidth - 0.5) * 8;
  const vertical = (event.clientY / window.innerHeight - 0.5) * -6;
  visualCard.style.transform = `rotateY(${-11 + horizontal}deg) rotateX(${7 + vertical}deg)`;
});
