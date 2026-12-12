function formatLegacyReport(items) {
  return items.map((item) => `- ${item.title}`).join("\n");
}

module.exports = { formatLegacyReport };
