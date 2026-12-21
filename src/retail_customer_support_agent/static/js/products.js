import {
    getAccessToken,
    logout,
    showMessage
} from "./auth.js";

console.log("products.js loaded successfully");
const productSection =
    document.getElementById("productSection");

const productStatus =
    document.getElementById("productStatus");

const refreshButton =
    document.getElementById("refreshProducts");


// Optional local product images

const productImages = {

    "PROD-101": "/static/images/headphones.jpg",

    "PROD-102": "/static/images/smartwatch.jpg",

    "PROD-103": "/static/images/speaker.jpg",

    "PROD-104": "/static/images/backpack.jpg",

    "PROD-105": "/static/images/mouse.jpg",

    "PROD-106": "/static/images/keyboard.jpg",

    "PROD-107": "/static/images/usbc-hub.jpg"

};


// Currency formatter

const currencyFormatter = new Intl.NumberFormat(
    "en-US",
    {
        style: "currency",
        currency: "USD"
    }
);


// Retrieve products from FastAPI

export async function loadProducts() {
    console.log("loadProducts called");
    const token = getAccessToken();
    console.log("Token available:", Boolean(token));

    if (!token) {
        return;
    }

    productStatus.textContent = "Loading products...";
    refreshButton.disabled = true;
    try {
        const response = await fetch("/api/v1/products", {
            method: "GET",
            headers: {
                "Authorization": `Bearer ${token}`

            }
        });
        console.log("Response status:", response.status);

        // Ignore responses from an earlier login session

       /* if (token !== getAccessToken()) {
            return;
        }

        if (response.status === 401) {
            logout();
            showMessage(
                "Your session has expired. Please sign in.",
                "warning"
            );

            return;
        }*/

        const products = await response.json();
        console.log("Products received:", products);

        if (!response.ok) {

            throw new Error(
                products.detail || "Unable to load products"
            );
        }

        if (!Array.isArray(products)) {

            throw new Error("Invalid product response");
        }

        if (token !== getAccessToken()) {
            return;
        }

        displayProducts(products);

    } catch (error) {

        if (token === getAccessToken()) {

            productSection.replaceChildren();

            productStatus.textContent = error.message;
        }

    } finally {

        if (token === getAccessToken()) {

            refreshButton.disabled = false;
        }
    }
}


// Display products

function displayProducts(products) {

    productSection.replaceChildren();

    if (products.length === 0) {

        productStatus.textContent =
            "No products available.";

        return;
    }

    productStatus.textContent = "";

    products.forEach(product => {

        const card = createProductCard(product);

        productSection.appendChild(card);
    });
}


// Create Bootstrap product card

function createProductCard(product) {

    const column = document.createElement("div");

    column.className = "col-sm-6 col-lg-4";


    const card = document.createElement("div");

    card.className = "card product-card h-100";


    // Optional product image

    if (productImages[product.productId]) {

        const image = document.createElement("img");

        image.className = "card-img-top product-image";

        image.src = productImages[product.productId];

        image.alt = product.name;

        image.loading = "lazy";

        // Remove image if the local file does not exist

        image.addEventListener("error", () => {

            image.remove();
        });

        card.appendChild(image);
    }


    const body = document.createElement("div");

    body.className = "card-body d-flex flex-column p-4";


    // Product ID

    const productId = document.createElement("small");

    productId.className = "text-secondary mb-2";

    productId.textContent = product.productId;


    // Product name

    const name = document.createElement("h5");

    name.className = "card-title fw-bold";

    name.textContent = product.name;


    // Product description

    const description = document.createElement("p");

    description.className = "card-text text-secondary";

    description.textContent = product.description || "";


    // Product price

    const price = document.createElement("div");

    price.className = "product-price mt-auto";

    price.textContent = currencyFormatter.format(
        Number(product.price)
    );


    body.append(
        productId,
        name,
        description,
        price
    );


    card.appendChild(body);

    column.appendChild(card);

    return column;
}


// Load products immediately after successful login

document.addEventListener("auth:login", () => {
    console.log("auth:login event received");
    loadProducts();
})


// Manually refresh products

refreshButton.addEventListener("click", loadProducts);