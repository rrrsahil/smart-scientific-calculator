document.addEventListener("DOMContentLoaded", () => {
    const calcForm = document.getElementById("calcForm");
    const exprInput = document.getElementById("exprInput");
    const lcdExpression = document.getElementById("lcdExpression");
    const lcdResult = document.getElementById("lcdResult");
    const lcdModeTag = document.getElementById("lcdModeTag");
    const lcdError = document.getElementById("lcdError");
    const lcdErrorText = document.getElementById("lcdErrorText");
    const ansValue = document.getElementById("ansValue");
    const historyList = document.getElementById("historyList");
    const historyPanel = document.getElementById("historyPanel");
    const clearHistoryBtn = document.getElementById("clearHistoryBtn");
    const exportHistoryBtn = document.getElementById("exportHistoryBtn");
    const copyResultBtn = document.getElementById("copyResultBtn");
    const copyBtnText = document.getElementById("copyBtnText");
    const helpBtn = document.getElementById("helpBtn");
    const degBadge = document.getElementById("degBadge");
    const degBadgeText = document.getElementById("degBadgeText");
    const angleKeyBtn = document.getElementById("angleKeyBtn");
    const helpModal = document.getElementById("helpModal");
    const closeHelpBtn = document.getElementById("closeHelpBtn");

    let angleMode = "DEG";
    const commandHistory = [];
    let historyCursor = -1;

    function showError(message) {
        lcdErrorText.textContent = message;
        lcdError.classList.remove("hidden");
    }

    function clearError() {
        lcdError.classList.add("hidden");
        lcdErrorText.textContent = "";
    }

    function updateAnsDisplay(ans) {
        ansValue.textContent = ans === null || ans === undefined ? "None" : String(ans);
    }

    function toggleAngleMode() {
        angleMode = angleMode === "DEG" ? "RAD" : "DEG";
        lcdModeTag.textContent = angleMode;
        angleKeyBtn.textContent = angleMode;
        degBadgeText.textContent =
            angleMode === "DEG" ? "DEG Mode (Degrees)" : "RAD Mode (Radians)";
        exprInput.focus();
    }

    function renderHistory(history) {
        historyList.innerHTML = "";

        if (!history || history.length === 0) {
            historyList.innerHTML = `
                <div class="history-empty">
                    <i class="fa-regular fa-clipboard"></i>
                    <p>No calculations recorded yet.</p>
                    <small>Run an expression to save it to calc_history.txt</small>
                </div>
            `;
            return;
        }

        history.forEach((item, index) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "history-item" + (index === 0 ? " active" : "");
            btn.dataset.expression = item.expression;
            btn.dataset.result = item.result;
            btn.title = "Click to reuse expression (Shift+Click to insert result)";

            const exprSpan = document.createElement("span");
            exprSpan.className = "history-expr";
            exprSpan.textContent = `\u2022 ${item.expression}`;

            const resSpan = document.createElement("span");
            resSpan.className = "history-res";
            resSpan.textContent = `= ${item.result}`;

            btn.appendChild(exprSpan);
            btn.appendChild(resSpan);
            historyList.appendChild(btn);
        });
    }

    async function runCalculation(expression) {
        const trimmed = expression.trim();
        if (!trimmed) {
            showError("Input Error: Please enter an expression to calculate.");
            exprInput.focus();
            return;
        }

        clearError();

        try {
            const response = await fetch("/api/calculate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ expression: trimmed, angle_mode: angleMode }),
            });
            const data = await response.json();

            if (!response.ok || data.status !== "success") {
                showError(data.error || "Failed to evaluate expression.");
                updateAnsDisplay(data.ans);
                return;
            }

            if (commandHistory[0] !== trimmed) {
                commandHistory.unshift(trimmed);
            }
            historyCursor = -1;

            lcdExpression.textContent = `${data.expression} =`;
            lcdResult.textContent = String(data.result);
            updateAnsDisplay(data.ans);
            renderHistory(data.history);
            exprInput.value = "";
            exprInput.focus();
        } catch (err) {
            showError("Connection Error: Unable to reach the calculator server.");
        }
    }

    async function refreshHistory() {
        try {
            const response = await fetch("/api/history");
            const data = await response.json();
            if (data.status === "success") {
                renderHistory(data.history);
                updateAnsDisplay(data.ans);
            }
        } catch (err) {
            showError("Connection Error: Unable to load calculation history.");
        }
    }

    async function clearHistory() {
        clearError();
        try {
            const response = await fetch("/api/clear", { method: "POST" });
            const data = await response.json();
            if (data.status === "success") {
                renderHistory([]);
                updateAnsDisplay(null);
                lcdExpression.textContent = "History cleared";
                lcdResult.textContent = "0";
            }
        } catch (err) {
            showError("Connection Error: Unable to clear calculation history.");
        }
    }

    async function exportHistory() {
        try {
            const response = await fetch("/api/history");
            const data = await response.json();
            const entries = (data.history || []).slice().reverse();
            if (entries.length === 0) {
                showError("History is empty. Run a calculation before exporting.");
                return;
            }
            const content = entries.map((item) => item.raw).join("\n") + "\n";
            const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
            const url = URL.createObjectURL(blob);
            const link = document.createElement("a");
            link.href = url;
            link.download = "calc_history.txt";
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            URL.revokeObjectURL(url);
        } catch (err) {
            showError("Unable to export calculation history.");
        }
    }

    async function copyResult() {
        const value = lcdResult.textContent.trim();
        try {
            await navigator.clipboard.writeText(value);
            copyBtnText.textContent = "Copied!";
            setTimeout(() => {
                copyBtnText.textContent = "Copy";
            }, 1400);
        } catch (err) {
            showError("Clipboard permission denied.");
        }
    }

    function insertAtCursor(text) {
        clearError();
        const start = exprInput.selectionStart ?? exprInput.value.length;
        const end = exprInput.selectionEnd ?? exprInput.value.length;
        const current = exprInput.value;
        exprInput.value = current.slice(0, start) + text + current.slice(end);
        const nextPos = start + text.length;
        exprInput.setSelectionRange(nextPos, nextPos);
        exprInput.focus();
    }

    function wrapWithParens() {
        clearError();
        const value = exprInput.value.trim();
        if (!value) {
            insertAtCursor("()");
            const pos = exprInput.value.length - 1;
            exprInput.setSelectionRange(pos, pos);
            return;
        }
        exprInput.value = `(${exprInput.value})`;
        exprInput.focus();
    }

    function handleBackspace() {
        clearError();
        const start = exprInput.selectionStart ?? exprInput.value.length;
        const end = exprInput.selectionEnd ?? exprInput.value.length;
        const current = exprInput.value;

        if (start !== end) {
            exprInput.value = current.slice(0, start) + current.slice(end);
            exprInput.setSelectionRange(start, start);
        } else if (start > 0) {
            exprInput.value = current.slice(0, start - 1) + current.slice(end);
            exprInput.setSelectionRange(start - 1, start - 1);
        }
        exprInput.focus();
    }

    // Form submit (Enter key or Run / Calculate button)
    calcForm.addEventListener("submit", (event) => {
        event.preventDefault();
        runCalculation(exprInput.value);
    });

    // Terminal-style Up/Down arrow history navigation
    exprInput.addEventListener("keydown", (event) => {
        if (event.key === "ArrowUp") {
            if (commandHistory.length === 0) return;
            event.preventDefault();
            historyCursor = Math.min(historyCursor + 1, commandHistory.length - 1);
            exprInput.value = commandHistory[historyCursor];
            exprInput.setSelectionRange(exprInput.value.length, exprInput.value.length);
        } else if (event.key === "ArrowDown") {
            if (historyCursor <= 0) {
                historyCursor = -1;
                exprInput.value = "";
                return;
            }
            event.preventDefault();
            historyCursor -= 1;
            exprInput.value = commandHistory[historyCursor];
            exprInput.setSelectionRange(exprInput.value.length, exprInput.value.length);
        }
    });

    // Keypad clicks
    document.querySelector(".keypad-layout").addEventListener("click", (event) => {
        const button = event.target.closest("button.key");
        if (!button) return;

        const insertVal = button.dataset.insert;
        const action = button.dataset.action;

        if (insertVal !== undefined) {
            insertAtCursor(insertVal);
            return;
        }

        switch (action) {
            case "equals":
                runCalculation(exprInput.value);
                break;
            case "ce":
                clearError();
                exprInput.value = "";
                exprInput.focus();
                break;
            case "ac":
                clearError();
                exprInput.value = "";
                lcdExpression.textContent = "Ready for calculation";
                lcdResult.textContent = "0";
                exprInput.focus();
                break;
            case "backspace":
                handleBackspace();
                break;
            case "parens":
                wrapWithParens();
                break;
            case "history":
                refreshHistory();
                historyPanel.scrollIntoView({ behavior: "smooth", block: "nearest" });
                break;
            case "clear-history":
                clearHistory();
                break;
            case "toggle-angle":
                toggleAngleMode();
                break;
            default:
                break;
        }
    });

    // History item click -> reuse expression (or Shift+Click -> insert result)
    historyList.addEventListener("click", (event) => {
        const item = event.target.closest(".history-item");
        if (!item) return;

        clearError();
        document.querySelectorAll(".history-item.active").forEach((el) => el.classList.remove("active"));
        item.classList.add("active");

        if (event.shiftKey && item.dataset.result) {
            insertAtCursor(item.dataset.result);
        } else if (item.dataset.expression) {
            exprInput.value = item.dataset.expression;
            exprInput.focus();
        }
    });

    clearHistoryBtn.addEventListener("click", clearHistory);
    exportHistoryBtn.addEventListener("click", exportHistory);
    copyResultBtn.addEventListener("click", copyResult);
    degBadge.addEventListener("click", toggleAngleMode);

    // Help Modal
    function openModal() {
        helpModal.classList.remove("hidden");
        closeHelpBtn.focus();
    }

    function closeModal() {
        helpModal.classList.add("hidden");
        exprInput.focus();
    }

    helpBtn.addEventListener("click", openModal);
    closeHelpBtn.addEventListener("click", closeModal);

    helpModal.addEventListener("click", (event) => {
        if (event.target === helpModal) {
            closeModal();
        }
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !helpModal.classList.contains("hidden")) {
            closeModal();
        }
    });
});
