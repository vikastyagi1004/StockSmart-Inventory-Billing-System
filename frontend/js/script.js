const $ = id => document.getElementById(id);

let token = sessionStorage.getItem("stocksmart_token");
let products = [];
let cart = [];
let charts = {};
let notificationTimer;

const money = value =>
    Number(value || 0).toLocaleString("en-IN", {
        style: "currency",
        currency: "INR"
    });

function escapeHTML(value) {
    const div = document.createElement("div");
    div.textContent = String(value ?? "");
    return div.innerHTML;
}

function notify(message, failed = false) {
    const box = $("notification");

    box.textContent = message;
    box.classList.remove("hidden");
    box.classList.toggle("failed", failed);

    clearTimeout(notificationTimer);

    notificationTimer = setTimeout(() => {
        box.classList.add("hidden");
    }, 4000);
}

// API REQUEST FUNCTION
async function api(path, options = {}) {
    const headers = new Headers(options.headers || {});

    if (token) {
        headers.set("Authorization", `Bearer ${token}`);
    }

    if (options.body &&
        !(options.body instanceof URLSearchParams)) {
        headers.set("Content-Type", "application/json");
    }

    const response = await fetch(path, {
        ...options,
        headers
    });

    if (response.status === 401 &&
        path !== "/api/auth/login") {
        logout();
        throw new Error("Session expired. Please login again.");
    }

    if (!response.ok) {
        const error = await response.json().catch(() => ({}));

        throw new Error(
            typeof error.detail === "string"
                ? error.detail
                : "Request failed. Please check your input."
        );
    }

    if (response.status === 204) return null;

    return response.json();
}

// AUTHENTICATION
$("loginForm").addEventListener("submit", async event => {
    event.preventDefault();

    $("loginError").textContent = "";

    try {
        const body = new URLSearchParams({
            username: $("username").value,
            password: $("password").value
        });

        const data = await api("/api/auth/login", {
            method: "POST",
            body
        });

        token = data.access_token;

        sessionStorage.setItem("stocksmart_token", token);

        $("password").value = "";

        await openApp();

    } catch (error) {
        $("loginError").textContent = error.message;
    }
});

async function openApp() {
    $("loginPage").classList.add("hidden");
    $("app").classList.remove("hidden");

    $("currentDate").textContent =
        new Date().toLocaleDateString("en-IN", {
            weekday: "long",
            day: "numeric",
            month: "long",
            year: "numeric"
        });

    await showPage("dashboard");
}

function logout() {
    sessionStorage.removeItem("stocksmart_token");
    token = null;
    products = [];
    cart = [];

    $("app").classList.add("hidden");
    $("productModal").classList.add("hidden");
    $("loginPage").classList.remove("hidden");

    $("password").value = "";
}

$("logoutBtn").onclick = logout;

// NAVIGATION
const pageTitles = {
    dashboard: "Dashboard",
    products: "Product Management",
    billing: "Create New Bill",
    sales: "Sales History",
    lowstock: "Low Stock Alerts"
};

document.querySelectorAll("nav button").forEach(button => {
    button.onclick = () => showPage(button.dataset.page);
});

async function showPage(page) {
    document.querySelectorAll(".page").forEach(section => {
        section.classList.add("hidden");
    });

    document.querySelectorAll("nav button").forEach(button => {
        button.classList.toggle(
            "active", button.dataset.page === page
        );
    });

    $(page).classList.remove("hidden");
    $("pageTitle").textContent = pageTitles[page];

    try {
        if (page === "dashboard") await loadDashboard();
        if (page === "products") await loadProducts();
        if (page === "billing") await loadBilling();
        if (page === "sales") await loadSales();
        if (page === "lowstock") await loadLowStock();

    } catch (error) {
        notify(error.message, true);
    }
}

// DASHBOARD
function createChart(id, type, data) {
    if (typeof Chart === "undefined") return;

    if (charts[id]) charts[id].destroy();

    charts[id] = new Chart($(id), {
        type,
        data,
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}

async function loadDashboard() {
    const [summary, daily, monthly, top, payments,
           categories, recent] = await Promise.all([
        api("/api/dashboard/summary"),
        api("/api/dashboard/daily-sales"),
        api("/api/dashboard/monthly-sales"),
        api("/api/dashboard/top-products"),
        api("/api/dashboard/payment-methods"),
        api("/api/dashboard/categories"),
        api("/api/dashboard/recent-sales")
    ]);

    $("revenue").textContent = money(summary.total_revenue);
    $("profit").textContent = money(summary.total_profit);
    $("productCount").textContent = summary.total_products;
    $("orderCount").textContent = summary.total_sales;
    $("lowStockCount").textContent = summary.low_stock_products;
    $("inventoryValue").textContent = money(summary.inventory_value);

    createChart("dailyChart", "bar", {
        labels: daily.map(x => x.day),
        datasets: [
            {
                label: "Revenue",
                data: daily.map(x => x.revenue),
                backgroundColor: "#2563eb",
                borderRadius: 5
            },
            {
                label: "Profit",
                data: daily.map(x => x.profit),
                backgroundColor: "#22c55e",
                borderRadius: 5
            }
        ]
    });

    createChart("monthlyChart", "line", {
        labels: monthly.map(x => x.month),
        datasets: [
            {
                label: "Revenue",
                data: monthly.map(x => x.revenue),
                borderColor: "#2563eb",
                tension: 0.3
            },
            {
                label: "Profit",
                data: monthly.map(x => x.profit),
                borderColor: "#16a34a",
                tension: 0.3
            }
        ]
    });

    createChart("paymentChart", "doughnut", {
        labels: payments.map(x => x.payment_method),
        datasets: [{
            data: payments.map(x => x.orders),
            backgroundColor: ["#2563eb", "#16a34a", "#f59e0b"]
        }]
    });

    createChart("categoryChart", "doughnut", {
        labels: categories.map(x => x.category),
        datasets: [{
            data: categories.map(x => x.stock),
            backgroundColor: [
                "#2563eb", "#16a34a", "#f59e0b",
                "#9333ea", "#0891b2", "#ef4444"
            ]
        }]
    });

    const max = Math.max(1, ...top.map(x => x.units_sold));

    $("topProducts").innerHTML = top.map(x => `
        <div class="top-product">
            <div class="top-product-info">
                <span>${escapeHTML(x.product_name)}</span>
                <strong>${Number(x.units_sold)} sold</strong>
            </div>
            <div class="progress-track">
                <div class="progress-fill"
                     style="width:${x.units_sold / max * 100}%">
                </div>
            </div>
        </div>
    `).join("") || "<p>No sales yet.</p>";

    $("recentSales").innerHTML = recent.map(x => `
        <tr>
            <td>${escapeHTML(x.invoice_number)}</td>
            <td>${escapeHTML(x.customer_name)}</td>
            <td>${money(x.total_amount)}</td>
            <td>${escapeHTML(x.payment_method)}</td>
        </tr>
    `).join("") || '<tr><td colspan="4">No transactions</td></tr>';
}

// PRODUCT MANAGEMENT
async function loadProducts() {
    products = await api("/api/products/");
    renderProducts(products);
}

function renderProducts(data) {
    $("productTable").innerHTML = data.map(p => `
        <tr>
            <td>${escapeHTML(p.sku)}</td>
            <td><strong>${escapeHTML(p.name)}</strong></td>
            <td>${escapeHTML(p.category)}</td>
            <td>${money(p.purchase_price)}</td>
            <td>${money(p.selling_price)}</td>
            <td>${Number(p.quantity)}</td>
            <td>
                <span class="badge ${
                    p.quantity <= p.low_stock_limit
                        ? "low-stock" : "in-stock"
                }">
                    ${p.quantity <= p.low_stock_limit
                        ? "Low Stock" : "In Stock"}
                </span>
            </td>
            <td>
                <button class="small-btn"
                    onclick="editProduct(${Number(p.id)})">
                    Edit
                </button>
                <button class="small-btn danger"
                    onclick="deleteProduct(${Number(p.id)})">
                    Delete
                </button>
            </td>
        </tr>
    `).join("") || '<tr><td colspan="8">No products found</td></tr>';
}

$("searchProduct").addEventListener("input", event => {
    const keyword = event.target.value.toLowerCase();

    renderProducts(products.filter(p =>
        [p.name, p.sku, p.category].some(value =>
            value.toLowerCase().includes(keyword)
        )
    ));
});

$("addProductBtn").onclick = () => {
    $("productForm").reset();
    $("productId").value = "";
    $("stockLimit").value = 5;
    $("modalTitle").textContent = "Add Product";
    $("productModal").classList.remove("hidden");
};

$("closeModalBtn").onclick = () => {
    $("productModal").classList.add("hidden");
};

function editProduct(id) {
    const p = products.find(x => x.id === id);

    if (!p) return;

    $("productId").value = p.id;
    $("productName").value = p.name;
    $("productSku").value = p.sku;
    $("productCategory").value = p.category;
    $("purchasePrice").value = p.purchase_price;
    $("sellingPrice").value = p.selling_price;
    $("productQuantity").value = p.quantity;
    $("stockLimit").value = p.low_stock_limit;

    $("modalTitle").textContent = "Edit Product";
    $("productModal").classList.remove("hidden");
}

$("productForm").addEventListener("submit", async event => {
    event.preventDefault();

    const id = $("productId").value;

    const data = {
        name: $("productName").value.trim(),
        sku: $("productSku").value.trim(),
        category: $("productCategory").value.trim(),
        purchase_price: $("purchasePrice").value,
        selling_price: $("sellingPrice").value,
        quantity: Number($("productQuantity").value),
        low_stock_limit: Number($("stockLimit").value)
    };

    try {
        await api(
            id ? `/api/products/${id}` : "/api/products/",
            {
                method: id ? "PUT" : "POST",
                body: JSON.stringify(data)
            }
        );

        $("productModal").classList.add("hidden");

        notify("Product saved successfully");

        await loadProducts();

    } catch (error) {
        notify(error.message, true);
    }
});

async function deleteProduct(id) {
    if (!confirm("Delete this product permanently?")) return;

    try {
        await api(`/api/products/${id}`, {
            method: "DELETE"
        });

        cart = cart.filter(x => x.product_id !== id);

        notify("Product deleted successfully");

        await loadProducts();

    } catch (error) {
        notify(error.message, true);
    }
}

// BILLING SYSTEM
async function loadBilling() {
    products = await api("/api/products/");

    const select = $("billingProduct");

    select.innerHTML = "";

    products.filter(p => p.quantity > 0).forEach(p => {
        const option = document.createElement("option");

        option.value = p.id;
        option.textContent =
            `${p.name} - ${money(p.selling_price)} (${p.quantity} available)`;

        select.appendChild(option);
    });

    if (!select.options.length) {
        select.add(new Option("No products available", ""));
    }

    cart = cart.filter(item =>
        products.some(p => p.id === item.product_id)
    );

    cart.forEach(item => {
        const p = products.find(x => x.id === item.product_id);
        item.price = Number(p.selling_price);
        item.name = p.name;
    });

    renderCart();
}

$("addToCartBtn").onclick = () => {
    const id = Number($("billingProduct").value);
    const quantity = Number($("billingQuantity").value);

    const product = products.find(p => p.id === id);

    if (!product || !Number.isInteger(quantity) || quantity <= 0) {
        return notify("Select a valid product and quantity", true);
    }

    const existing = cart.find(x => x.product_id === id);

    const requested = quantity + (existing?.quantity || 0);

    if (requested > product.quantity) {
        return notify("Insufficient stock", true);
    }

    if (existing) {
        existing.quantity = requested;
    } else {
        cart.push({
            product_id: id,
            name: product.name,
            quantity,
            price: Number(product.selling_price)
        });
    }

    renderCart();
};

function renderCart() {
    $("cartTable").innerHTML = cart.map((item, index) => `
        <tr>
            <td>${escapeHTML(item.name)}</td>
            <td>${item.quantity}</td>
            <td>${money(item.price)}</td>
            <td>${money(item.price * item.quantity)}</td>
            <td>
                <button class="small-btn danger"
                    onclick="removeFromCart(${index})">✕</button>
            </td>
        </tr>
    `).join("") || '<tr><td colspan="5">Cart is empty</td></tr>';

    const total = cart.reduce(
        (sum, item) => sum + item.price * item.quantity, 0
    );

    $("grandTotal").textContent = money(total);
}

function removeFromCart(index) {
    cart.splice(index, 1);
    renderCart();
}

$("generateBillBtn").onclick = async () => {
    const customer = $("customerName").value.trim();

    if (!customer || !cart.length) {
        return notify("Enter customer name and add products", true);
    }

    const button = $("generateBillBtn");

    button.disabled = true;

    try {
        const sale = await api("/api/sales/", {
            method: "POST",
            body: JSON.stringify({
                customer_name: customer,
                customer_phone: $("customerPhone").value.trim() || null,
                payment_method: $("paymentMethod").value,
                items: cart.map(item => ({
                    product_id: item.product_id,
                    quantity: item.quantity
                }))
            })
        });

        cart = [];
        $("customerName").value = "";
        $("customerPhone").value = "";

        renderCart();

        notify("Bill generated successfully!");

        try {
            await downloadInvoice(sale.id);
        } catch (error) {
            notify("Sale saved. Download invoice from Sales History.", true);
        }

        await loadBilling();

    } catch (error) {
        notify(error.message, true);

    } finally {
        button.disabled = false;
    }
};

// INVOICE DOWNLOAD
async function downloadInvoice(id) {
    const response = await fetch(`/api/sales/${id}/invoice`, {
        headers: {
            Authorization: `Bearer ${token}`
        }
    });

    if (response.status === 401) {
        logout();
        throw new Error("Session expired");
    }

    if (!response.ok) {
        throw new Error("Invoice download failed");
    }

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;
    link.download = `StockSmart-Invoice-${id}.pdf`;

    document.body.appendChild(link);
    link.click();
    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function saveInvoice(id) {
    try {
        await downloadInvoice(id);
    } catch (error) {
        notify(error.message, true);
    }
}

// SALES HISTORY
async function loadSales() {
    const sales = await api("/api/sales/");

    $("salesTable").innerHTML = sales.map(sale => `
        <tr>
            <td>${escapeHTML(sale.invoice_number)}</td>
            <td>${escapeHTML(sale.customer_name)}</td>
            <td>${money(sale.total_amount)}</td>
            <td>${money(sale.total_profit)}</td>
            <td>${escapeHTML(sale.payment_method)}</td>
            <td>${escapeHTML(
                new Date(sale.created_at).toLocaleDateString("en-IN")
            )}</td>
            <td>
                <button class="small-btn"
                    onclick="saveInvoice(${Number(sale.id)})">
                    Download
                </button>
            </td>
        </tr>
    `).join("") || '<tr><td colspan="7">No sales found</td></tr>';
}

// LOW STOCK
async function loadLowStock() {
    const data = await api("/api/products/low-stock");

    $("lowStockTable").innerHTML = data.map(p => `
        <tr>
            <td>${escapeHTML(p.sku)}</td>
            <td>${escapeHTML(p.name)}</td>
            <td>${escapeHTML(p.category)}</td>
            <td>
                <span class="badge low-stock">
                    ${Number(p.quantity)}
                </span>
            </td>
            <td>${Number(p.low_stock_limit)}</td>
        </tr>
    `).join("") || '<tr><td colspan="5">All stock levels are healthy</td></tr>';
}

// RESTORE SESSION
async function initialize() {
    if (token) {
        try {
            await api("/api/auth/me");
            await openApp();
        } catch {
            logout();
        }
    }
}

initialize();