async function submitTask() {
  const input = document.getElementById("taskTitle");
  const resp = await fetch("http://localhost:3000/api/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: input.value, userId: 1 }),
  });
  return resp.json();
}
