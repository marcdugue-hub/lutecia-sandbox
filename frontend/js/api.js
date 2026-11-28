// Client minimal de l'API REST LutecIA (toutes les données passent par /api/...).
const API = (() => {
  const base = (window.LUTECIA_CONFIG && window.LUTECIA_CONFIG.apiBaseUrl || "").replace(/\/$/, "");

  async function request(method, path, body, params) {
    let url = base + path;
    if (params) {
      const qs = new URLSearchParams();
      Object.entries(params).forEach(([k, v]) => {
        if (v !== undefined && v !== null && v !== "") qs.append(k, v);
      });
      const s = qs.toString();
      if (s) url += "?" + s;
    }
    const res = await fetch(url, {
      method,
      headers: body ? { "Content-Type": "application/json" } : {},
      body: body ? JSON.stringify(body) : undefined,
    });
    const data = res.status === 204 ? null : await res.json().catch(() => null);
    if (!res.ok) {
      let msg = `Erreur ${res.status}`;
      if (data && typeof data.detail === "string") msg = data.detail;
      else if (data && Array.isArray(data.detail)) msg = data.detail.map((d) => d.msg).join(" ; ");
      throw new Error(msg);
    }
    return data;
  }

  return {
    products: () => request("GET", "/api/products"),
    login: (email) => request("POST", "/api/auth/login", { email }),
    register: (payload) => request("POST", "/api/auth/register", payload),
    customerOrders: (id) => request("GET", `/api/customers/${id}/orders`),
    createOrder: (payload) => request("POST", "/api/orders", payload),
    createTicket: (payload) => request("POST", "/api/tickets", payload),

    adminOrders: (params) => request("GET", "/api/admin/orders", null, params),
    setOrderStatus: (id, status) => request("PATCH", `/api/admin/orders/${id}/status`, { status }),
    adminCustomers: (params) => request("GET", "/api/admin/customers", null, params),
    adminCustomer: (id) => request("GET", `/api/admin/customers/${id}`),
    adminTickets: (params) => request("GET", "/api/admin/tickets", null, params),
    adminTicket: (id) => request("GET", `/api/admin/tickets/${id}`),
    replyTicket: (id, content, status) => request("POST", `/api/admin/tickets/${id}/reply`, { content, status: status || null }),
    setTicketStatus: (id, status) => request("PATCH", `/api/admin/tickets/${id}/status`, { status }),
    dashboard: (months) => request("GET", "/api/admin/dashboard", null, { months }),
  };
})();
