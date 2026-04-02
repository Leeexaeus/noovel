(function () {
  function currentStoryTitle() {
    return document.body.dataset.storyTitle || "未命名小说";
  }

  function storageKey() {
    return "story-feedback::" + currentStoryTitle();
  }

  function fields() {
    return Array.from(document.querySelectorAll("[data-feedback-field]"));
  }

  function loadDraft() {
    const raw = localStorage.getItem(storageKey());
    if (!raw) return;
    try {
      const data = JSON.parse(raw);
      fields().forEach((field) => {
        field.value = data[field.dataset.feedbackField] || "";
      });
    } catch (_error) {
      localStorage.removeItem(storageKey());
    }
  }

  function saveDraft() {
    const data = {};
    fields().forEach((field) => {
      data[field.dataset.feedbackField] = field.value;
    });
    localStorage.setItem(storageKey(), JSON.stringify(data));
  }

  function feedbackMarkdown() {
    const values = {};
    fields().forEach((field) => {
      values[field.dataset.feedbackField] = (field.value || "").trim();
    });

    return [
      "## 对《" + currentStoryTitle() + "》的阅读反馈",
      "",
      "- 署名：" + (values.name || "未署名"),
      "- 最喜欢的部分：" + (values.liked || "待补充"),
      "- 不顺或出戏的地方：" + (values.issues || "待补充"),
      "- 想保留或强化的点：" + (values.keep || "待补充"),
      "",
    ].join("\n");
  }

  async function copyFeedback() {
    const text = feedbackMarkdown();
    try {
      await navigator.clipboard.writeText(text);
      alert("反馈已经复制到剪贴板。");
    } catch (_error) {
      alert("复制失败了，可以先用下载按钮导出。");
    }
  }

  function downloadFeedback() {
    const blob = new Blob([feedbackMarkdown()], { type: "text/markdown;charset=utf-8" });
    const link = document.createElement("a");
    const safeTitle = currentStoryTitle().replace(/[\\/:*?\"<>|]/g, "_");
    link.href = URL.createObjectURL(blob);
    link.download = safeTitle + "_feedback.md";
    link.click();
    URL.revokeObjectURL(link.href);
  }

  function clearFeedback() {
    fields().forEach((field) => {
      field.value = "";
    });
    localStorage.removeItem(storageKey());
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (!fields().length) return;

    loadDraft();
    fields().forEach((field) => {
      field.addEventListener("input", saveDraft);
    });

    const copyButton = document.querySelector("[data-action='copy-feedback']");
    const downloadButton = document.querySelector("[data-action='download-feedback']");
    const clearButton = document.querySelector("[data-action='clear-feedback']");

    if (copyButton) copyButton.addEventListener("click", copyFeedback);
    if (downloadButton) downloadButton.addEventListener("click", downloadFeedback);
    if (clearButton) clearButton.addEventListener("click", clearFeedback);
  });
})();
