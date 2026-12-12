const express = require("express");
const cors = require("cors");
const axios = require("axios");

const app = express();
app.use(cors());
app.use(express.json());
app.use(express.static("public"));

const tasks = [
  { id: 1, userId: 1, title: "Read OS chapter 3", done: false },
  { id: 2, userId: 2, title: "Private notes", done: false },
];

app.get("/api/tasks/:id", (req, res) => {
  const item = tasks.find((t) => t.id === Number(req.params.id));
  if (!item) return res.status(404).json({ error: "Not found" });
  return res.json(item);
});

app.post("/api/tasks", (req, res) => {
  const title = (req.body.title || "").trim();
  if (!title || title.length > 100) {
    return res.status(400).json({ error: "Invalid title" });
  }
  const created = { id: tasks.length + 1, userId: Number(req.body.userId || 1), title, done: false };
  tasks.push(created);
  return res.status(201).json(created);
});

app.put("/api/tasks/:id", (req, res) => {
  const title = (req.body.title || "").trim();
  if (!title || title.length > 100) {
    return res.status(400).json({ error: "Invalid title" });
  }
  const item = tasks.find((t) => t.id === Number(req.params.id));
  if (!item) return res.status(404).json({ error: "Not found" });
  item.title = title;
  return res.json(item);
});

app.get("/api/quote", async (_req, res) => {
  try {
    const resp = await axios.get("https://api.example.com/quote");
    return res.json(resp.data);
  } catch (_err) {
    return res.json({ quote: "Keep studying!" });
  }
});

app.listen(process.env.PORT || 3000, () => {
  console.log("Server running");
});
