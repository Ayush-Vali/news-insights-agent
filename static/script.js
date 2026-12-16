const queryInput = document.getElementById("query");
const searchButton = document.getElementById("searchButton");
const statusBox = document.getElementById("status");
const resultsBox = document.getElementById("results");

function showStatus(message, type = "") {
  statusBox.hidden = false;
  statusBox.className = `status ${type}`;
  statusBox.replaceChildren();

  if (type === "loading") {
    const spinner = document.createElement("span");
    spinner.className = "spinner";
    statusBox.append(spinner);
  }
  statusBox.append(document.createTextNode(message));
}

function addText(parent, tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.textContent = text ?? "";
  parent.append(element);
  return element;
}

function renderInsights(insights) {
  resultsBox.replaceChildren();

  const heading = document.createElement("div");
  heading.className = "results-heading";
  addText(heading, "h2", "", "Analysis results");
  addText(heading, "span", "", `${insights.length} article${insights.length === 1 ? "" : "s"} analyzed`);
  resultsBox.append(heading);

  insights.forEach((insight, index) => {
    const card = document.createElement("details");
    card.className = "card";
    card.open = index === 0;

    const summary = document.createElement("summary");
    addText(summary, "span", "rank", String(index + 1).padStart(2, "0"));
    const titleWrap = document.createElement("div");
    titleWrap.style.flex = "1";
    addText(titleWrap, "div", "card-title", insight.title || "Untitled article");

    const meta = document.createElement("div");
    meta.className = "meta";
    addText(meta, "span", "chip", insight.category || "Other");
    addText(meta, "span", "chip score", `Relevance ${insight.urgency_score ?? "—"}/10`);
    titleWrap.append(meta);
    summary.append(titleWrap);
    card.append(summary);

    const body = document.createElement("div");
    body.className = "card-body";
    addText(body, "h3", "", "Summary");
    addText(body, "p", "", insight.summary || "No summary available.");
    addText(body, "h3", "", "Key topics");

    const topics = document.createElement("div");
    topics.className = "topics";
    (Array.isArray(insight.topics) ? insight.topics : []).forEach(topic => {
      addText(topics, "span", "topic", topic);
    });
    body.append(topics);
    card.append(body);
    resultsBox.append(card);
  });
}

async function runSearch() {
  const query = queryInput.value.trim();
  if (query.length < 2) {
    showStatus("Please enter a search topic with at least 2 characters.", "error");
    return;
  }

  searchButton.disabled = true;
  searchButton.querySelector("span").textContent = "Analyzing...";
  resultsBox.replaceChildren();
  showStatus("Searching recent news and analyzing articles. This may take a little while.", "loading");

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query })
    });

  // here we pass the error or insights variable after they Post
    const data = await response.json();
    if (!response.ok || data.error) {
      throw new Error(data.error || `Request failed (${response.status})`);
    }

    const insights = data.insights || [];
    if (!insights.length) {
      showStatus("The workflow completed, but no article insights were returned.");
      return;
    }

    statusBox.hidden = true;
    renderInsights(insights);
  } catch (error) {
    showStatus(error.message || "Something went wrong. Please try again.", "error");
  } finally {
    searchButton.disabled = false;
    searchButton.querySelector("span").textContent = "Search and Analyze";
  }
}

searchButton.addEventListener("click", runSearch);
queryInput.addEventListener("keydown", event => {
  if (event.key === "Enter") runSearch();
});
