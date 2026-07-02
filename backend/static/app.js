const api = (path, options) => fetch(path, options).then(async (r) => {
  const body = await r.json().catch(() => ({}));
  return { ok: r.ok, status: r.status, body };
});

document.getElementById("add-order-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    order_id: document.getElementById("order_id").value,
    item_name: document.getElementById("item_name").value,
    quantity: Number(document.getElementById("quantity").value),
    customer_id: document.getElementById("customer_id").value,
  };
  const { ok, body } = await api("/api/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  document.getElementById("add-order-message").textContent = ok
    ? `Order ${body.order_id} created with status "${body.status}".`
    : `Error: ${body.error}`;
  if (ok) {
    e.target.reset();
    loadOrders();
  }
});

document.getElementById("lookup-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const orderId = document.getElementById("lookup_order_id").value;
  const { body } = await api(`/api/orders/${encodeURIComponent(orderId)}`);
  document.getElementById("lookup-result").textContent = JSON.stringify(body, null, 2);
});

document.getElementById("status-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const orderId = document.getElementById("status_order_id").value;
  const newStatus = document.getElementById("new_status").value;
  const { ok, body } = await api(`/api/orders/${encodeURIComponent(orderId)}/status`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ new_status: newStatus }),
  });
  document.getElementById("status-message").textContent = ok
    ? `Order ${body.order_id} is now "${body.status}".`
    : `Error: ${body.error}`;
  if (ok) loadOrders();
});

document.getElementById("filter_status").addEventListener("change", loadOrders);
document.getElementById("refresh-orders").addEventListener("click", loadOrders);

async function loadOrders() {
  const status = document.getElementById("filter_status").value;
  const url = status ? `/api/orders?status=${encodeURIComponent(status)}` : "/api/orders";
  const { body: orders } = await api(url);
  const tbody = document.querySelector("#orders-table tbody");
  tbody.innerHTML = "";
  (orders || []).forEach((o) => {
    const row = document.createElement("tr");
    row.innerHTML = `<td>${o.order_id}</td><td>${o.item_name}</td><td>${o.quantity}</td><td>${o.customer_id}</td><td>${o.status}</td>`;
    tbody.appendChild(row);
  });
}

loadOrders();
