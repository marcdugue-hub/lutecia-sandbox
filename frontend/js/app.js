// Application monopage LutecIA Consulting (Alpine.js) : vitrine client + back-office.

const ORDER_STATUSES = ["En attente de validation", "Validée", "En cours de livraison", "Terminée", "Annulée"];
const TICKET_STATUSES = ["Nouveau", "En cours", "En attente", "Terminé"];
const CATEGORIES = ["Accompagnement", "Plateforme IA", "Formation", "Conseil"];
const SERIES_COLORS = ["#E9722D", "#1f8fb8", "#8a9440", "#9a5a8c"]; // ordre fixe, une couleur par catégorie
const VAT = 0.2;

const eur = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR", maximumFractionDigits: 0 });
const eur2 = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR", minimumFractionDigits: 2 });
const num = new Intl.NumberFormat("fr-FR");

function store(key, fallback) {
  try { const v = localStorage.getItem(key); return v ? JSON.parse(v) : fallback; } catch { return fallback; }
}
function save(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* stockage indisponible */ }
}
function slug(s) {
  return (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z]+/g, "-").replace(/^-|-$/g, "");
}

function lutecia() {
  return {
    // ---------- état global ----------
    mode: store("lutecia.mode", "shop"),
    tab: "catalogue",
    adminTab: "orders",
    user: store("lutecia.user", null),
    cart: store("lutecia.cart", []),
    products: [],
    toastMsg: "",
    modal: null,             // 'login' | 'about'
    loginMode: "login",      // 'login' | 'register'
    loginForm: { email: "", company_name: "", contact_name: "" },
    loginError: "",
    afterLogin: null,

    ORDER_STATUSES, TICKET_STATUSES, CATEGORIES,

    // ---------- vitrine ----------
    catFilter: "Toutes",
    qty: {},
    myOrders: [],
    orderDone: null,
    orderError: "",
    support: { email: "", subject: "", order_id: "", message: "" },
    supportDone: null,
    supportError: "",

    // ---------- back-office ----------
    orders: { items: [], total: 0, page: 1, page_size: 25, status: "", search: "", loading: false },
    customers: { items: [], total: 0, page: 1, page_size: 25, search: "", sort: "company_name", with_orders: "", loading: false },
    customer: null,
    tickets: { items: [], total: 0, page: 1, page_size: 25, status: "", answered: "", search: "", loading: false },
    ticket: null,
    reply: { content: "", status: "" },
    dash: null,
    charts: {},

    async init() {
      try { this.products = await API.products(); } catch (e) { this.toast("API indisponible : " + e.message); }
      this.products.forEach((p) => (this.qty[p.id] = 1));
      if (this.mode === "admin") this.openAdmin(this.adminTab);
      this.$watch("cart", (v) => save("lutecia.cart", v));
    },

    // ---------- utilitaires d'affichage ----------
    eur: (v) => eur.format(v || 0),
    eur2: (v) => eur2.format(v || 0),
    num: (v) => num.format(v || 0),
    pct: (v) => (100 * (v || 0)).toLocaleString("fr-FR", { maximumFractionDigits: 1 }) + " %",
    date(s) { if (!s) return ""; const d = new Date(s.replace(" ", "T")); return d.toLocaleDateString("fr-FR", { day: "2-digit", month: "short", year: "numeric" }); },
    datetime(s) { if (!s) return ""; const d = new Date(s.replace(" ", "T")); return d.toLocaleDateString("fr-FR", { day: "2-digit", month: "short" }) + " " + d.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" }); },
    month(m) { const [y, mo] = m.split("-"); return new Date(+y, +mo - 1, 1).toLocaleDateString("fr-FR", { month: "short", year: "2-digit" }); },
    orderStatusClass(s) {
      return { "En attente de validation": "st-attente", "Validée": "st-validee", "En cours de livraison": "st-livraison", "Terminée": "st-terminee", "Annulée": "st-annulee" }[s] || "";
    },
    ticketStatusClass(s) { return "st-" + slug(s); },
    sentimentClass(s) { return "se-" + slug(s); },
    unitLabel(p, q) {
      if (p.unit_label === "jour") return q > 1 ? "jours" : "jour";
      if (p.unit_label === "session") return q > 1 ? "sessions" : "session";
      if (p.unit_label === "an") return q > 1 ? "ans" : "an";
      return q > 1 ? "sièges" : "siège";
    },
    unitShort(u, q) { return { jour: "j", session: "sess.", an: "an" + (q > 1 ? "s" : ""), "siège / an": "siège" + (q > 1 ? "s" : "") }[u] || ""; },
    priceSuffix(p) { return { jour: "/ jour", session: "/ session", an: "/ an", "siège / an": "/ siège / an" }[p.unit_label]; },
    discount(p) { return p.undiscounted_price_ht ? p.undiscounted_price_ht - p.unit_price_ht : 0; },
    discountPct(p) { return p.undiscounted_price_ht ? Math.round(100 * (1 - p.unit_price_ht / p.undiscounted_price_ht)) : 0; },
    itemsSummary(o) { return (o.items || []).map((i) => `${i.product_name} × ${i.quantity}`).join(" · "); },
    toast(msg) { this.toastMsg = msg; clearTimeout(this._t); this._t = setTimeout(() => (this.toastMsg = ""), 3200); },

    // ---------- navigation ----------
    go(tab) {
      this.tab = tab;
      this.orderDone = null; this.supportDone = null;
      if (tab === "compte") this.loadMyOrders();
      if (tab === "support" && this.user) this.loadMyOrders();
      window.scrollTo({ top: 0 });
    },
    openAdmin(tab) {
      this.mode = "admin"; save("lutecia.mode", "admin");
      this.adminTab = tab || "orders";
      this.customer = null; this.ticket = null;
      if (this.adminTab === "orders") this.loadOrders();
      if (this.adminTab === "customers") this.loadCustomers();
      if (this.adminTab === "tickets") this.loadTickets();
      if (this.adminTab === "dashboard") this.loadDashboard();
      window.scrollTo({ top: 0 });
    },
    leaveAdmin() { this.mode = "shop"; save("lutecia.mode", "shop"); this.go("catalogue"); },

    // ---------- connexion client ----------
    openLogin(after) { this.modal = "login"; this.loginMode = "login"; this.loginError = ""; this.afterLogin = after || null; },
    async submitLogin() {
      this.loginError = "";
      try {
        if (this.loginMode === "login") {
          this.user = await API.login(this.loginForm.email.trim());
        } else {
          this.user = await API.register({
            email: this.loginForm.email.trim(),
            company_name: this.loginForm.company_name.trim(),
            contact_name: this.loginForm.contact_name.trim(),
          });
          this.toast("Compte créé, bienvenue " + this.user.contact_name);
        }
        save("lutecia.user", this.user);
        this.modal = null;
        const next = this.afterLogin; this.afterLogin = null;
        if (next === "order") this.confirmOrder();
        else if (next) this.go(next);
      } catch (e) {
        this.loginError = e.message;
        if (this.loginMode === "login" && /Aucun compte/.test(e.message)) this.loginError += " Vous pouvez créer un compte en un instant.";
      }
    },
    logout() { this.user = null; save("lutecia.user", null); this.myOrders = []; if (this.tab === "compte") this.go("catalogue"); },

    // ---------- catalogue & panier ----------
    get visibleProducts() { return this.catFilter === "Toutes" ? this.products : this.products.filter((p) => p.category === this.catFilter); },
    product(id) { return this.products.find((p) => p.id === id) || {}; },
    step(id, d) { this.qty[id] = Math.max(1, Math.min(500, (parseInt(this.qty[id]) || 1) + d)); },
    addToCart(p) {
      const q = Math.max(1, parseInt(this.qty[p.id]) || 1);
      const line = this.cart.find((l) => l.product_id === p.id);
      if (line) line.quantity += q; else this.cart.push({ product_id: p.id, quantity: q });
      this.cart = [...this.cart];
      this.toast(`${p.name} ajouté au panier`);
      this.qty[p.id] = 1;
    },
    setLineQty(line, v) { line.quantity = Math.max(1, Math.min(500, parseInt(v) || 1)); this.cart = [...this.cart]; },
    removeLine(line) { this.cart = this.cart.filter((l) => l !== line); },
    get cartCount() { return this.cart.reduce((s, l) => s + l.quantity, 0); },
    get cartHT() { return this.cart.reduce((s, l) => s + (this.product(l.product_id).unit_price_ht || 0) * l.quantity, 0); },
    get cartTVA() { return Math.round(this.cartHT * VAT * 100) / 100; },
    get cartTTC() { return this.cartHT + this.cartTVA; },
    async confirmOrder() {
      this.orderError = "";
      if (!this.cart.length) return;
      if (!this.user) { this.openLogin("order"); return; }
      try {
        const order = await API.createOrder({ customer_id: this.user.id, items: this.cart.map((l) => ({ product_id: l.product_id, quantity: l.quantity })) });
        this.orderDone = order;
        this.cart = [];
      } catch (e) { this.orderError = e.message; }
    },

    // ---------- mon compte ----------
    async loadMyOrders() {
      if (!this.user) return;
      try { this.myOrders = await API.customerOrders(this.user.id); } catch (e) { this.toast(e.message); }
    },

    // ---------- service client ----------
    async submitTicket() {
      this.supportError = "";
      const payload = { subject: this.support.subject, message: this.support.message, order_id: this.support.order_id ? +this.support.order_id : null };
      if (this.user) payload.customer_id = this.user.id; else payload.email = this.support.email.trim();
      try {
        this.supportDone = await API.createTicket(payload);
        this.support = { email: "", subject: "", order_id: "", message: "" };
      } catch (e) { this.supportError = e.message; }
    },

    // ---------- back-office : commandes ----------
    async loadOrders(page) {
      const o = this.orders; if (page) o.page = page;
      o.loading = true;
      try {
        const r = await API.adminOrders({ status: o.status, search: o.search, page: o.page, page_size: o.page_size });
        Object.assign(o, { items: r.items, total: r.total });
      } catch (e) { this.toast(e.message); }
      o.loading = false;
    },
    filterOrders(status) { this.orders.status = status; this.loadOrders(1); },
    async changeOrderStatus(order, status) {
      try { const r = await API.setOrderStatus(order.id, status); order.status = r.status; this.toast(`${order.order_number} : ${status}`); }
      catch (e) { this.toast(e.message); }
    },
    pages(s) { return Math.max(1, Math.ceil(s.total / s.page_size)); },

    // ---------- back-office : clients ----------
    async loadCustomers(page) {
      const c = this.customers; if (page) c.page = page;
      c.loading = true;
      try {
        const r = await API.adminCustomers({ search: c.search, sort: c.sort, with_orders: c.with_orders, page: c.page, page_size: c.page_size });
        Object.assign(c, { items: r.items, total: r.total });
      } catch (e) { this.toast(e.message); }
      c.loading = false;
    },
    async openCustomer(id) {
      this.adminTab = "customers";
      try { this.customer = await API.adminCustomer(id); window.scrollTo({ top: 0 }); } catch (e) { this.toast(e.message); }
    },

    // ---------- back-office : tickets ----------
    async loadTickets(page) {
      const t = this.tickets; if (page) t.page = page;
      t.loading = true;
      try {
        const r = await API.adminTickets({ status: t.status, answered: t.answered, search: t.search, page: t.page, page_size: t.page_size });
        Object.assign(t, { items: r.items, total: r.total });
      } catch (e) { this.toast(e.message); }
      t.loading = false;
    },
    async openTicket(id) {
      this.adminTab = "tickets";
      try { this.ticket = await API.adminTicket(id); this.reply = { content: "", status: "" }; window.scrollTo({ top: 0 }); }
      catch (e) { this.toast(e.message); }
    },
    async changeTicketStatus(status) {
      try { this.ticket = await API.setTicketStatus(this.ticket.id, status); this.toast(`${this.ticket.ticket_number} : ${status}`); }
      catch (e) { this.toast(e.message); }
    },
    async sendReply() {
      if (!this.reply.content.trim()) return;
      try {
        this.ticket = await API.replyTicket(this.ticket.id, this.reply.content, this.reply.status);
        this.reply = { content: "", status: "" };
        this.toast("Réponse envoyée");
      } catch (e) { this.toast(e.message); }
    },

    // ---------- back-office : tableau de bord ----------
    async loadDashboard() {
      try { this.dash = await API.dashboard(6); } catch (e) { this.toast(e.message); return; }
      this.$nextTick(() => this.drawCharts());
    },
    drawCharts() {
      if (!window.Chart || !this.dash) return;
      Object.values(this.charts).forEach((c) => c.destroy());
      Chart.defaults.font.family = "'DM Sans', system-ui, sans-serif";
      Chart.defaults.font.size = 12;
      Chart.defaults.color = "#7a6e65";
      const grid = { color: "rgba(40,32,28,.08)", drawTicks: false };
      const axisEur = { grid, border: { display: false }, ticks: { padding: 8, callback: (v) => (v >= 1e6 ? num.format(v / 1e6) + " M€" : v >= 1000 ? num.format(v / 1000) + " k€" : v + " €") } };
      const tooltip = {
        backgroundColor: "#28201c", titleColor: "#f7ede1", bodyColor: "#f7ede1", padding: 10, cornerRadius: 8,
        titleFont: { family: "'DM Mono', monospace", size: 11 }, boxPadding: 4,
      };
      const d = this.dash;
      const months = d.monthly.map((m) => m.month);

      // 1. CA HT mensuel empilé par catégorie
      const datasets = CATEGORIES.map((cat, i) => ({
        label: cat,
        data: months.map((m) => (d.monthly_by_category.find((r) => r.month === m && r.category === cat) || {}).revenue_ht || 0),
        backgroundColor: SERIES_COLORS[i], borderColor: "#fffdf9", borderWidth: { top: 2 }, borderRadius: 4,
        borderSkipped: "start", maxBarThickness: 44,
      }));
      this.charts.monthly = new Chart(document.getElementById("chart-monthly"), {
        type: "bar",
        data: { labels: months.map((m) => this.month(m)), datasets },
        options: {
          maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
          plugins: {
            legend: { position: "top", align: "start", labels: { usePointStyle: true, pointStyle: "rectRounded", boxWidth: 10, color: "#28201c" } },
            tooltip: { ...tooltip, callbacks: { label: (c) => ` ${c.dataset.label} : ${eur.format(c.parsed.y)}`, footer: (items) => "Total : " + eur.format(items.reduce((s, i) => s + i.parsed.y, 0)) } },
          },
          scales: { x: { stacked: true, grid: { display: false }, border: { color: "#28201c" } }, y: { stacked: true, ...axisEur } },
        },
      });

      // 2. CA HT par catégorie (une seule série : pas de légende)
      this.charts.category = new Chart(document.getElementById("chart-category"), {
        type: "bar",
        data: {
          labels: d.by_category.map((c) => c.category),
          datasets: [{ label: "CA HT", data: d.by_category.map((c) => c.revenue_ht), backgroundColor: SERIES_COLORS, borderRadius: 4, borderSkipped: "start", maxBarThickness: 30 }],
        },
        options: {
          indexAxis: "y", maintainAspectRatio: false,
          plugins: { legend: { display: false }, tooltip: { ...tooltip, callbacks: { label: (c) => { const r = d.by_category[c.dataIndex]; return [` CA HT : ${eur.format(r.revenue_ht)}`, ` ${num.format(r.orders)} commandes`]; } } } },
          scales: { x: axisEur, y: { grid: { display: false }, border: { color: "#28201c" }, ticks: { color: "#28201c" } } },
        },
      });

      // 3. CA HT par produit, coloré selon la catégorie du produit
      const prods = [...d.by_product].sort((a, b) => b.revenue_ht - a.revenue_ht);
      this.charts.product = new Chart(document.getElementById("chart-product"), {
        type: "bar",
        data: {
          labels: prods.map((p) => p.name.replace(" (abonnement annuel)", "").replace("Formation Transformation IA — ", "Formation ").replace(" (sur devis)", "")),
          datasets: [{ label: "CA HT", data: prods.map((p) => p.revenue_ht), backgroundColor: prods.map((p) => SERIES_COLORS[CATEGORIES.indexOf(p.category)]), borderRadius: 4, borderSkipped: "start", maxBarThickness: 22 }],
        },
        options: {
          indexAxis: "y", maintainAspectRatio: false,
          plugins: { legend: { display: false }, tooltip: { ...tooltip, callbacks: { label: (c) => { const p = { ...prods[c.dataIndex] }; return [` ${p.category}`, ` CA HT : ${eur.format(p.revenue_ht)}`, ` ${num.format(p.orders)} commandes · ${num.format(p.quantity)} ${this.unitLabel(p, p.quantity)}`]; } } } },
          scales: { x: axisEur, y: { grid: { display: false }, border: { color: "#28201c" }, ticks: { color: "#28201c" } } },
        },
      });
    },
  };
}
