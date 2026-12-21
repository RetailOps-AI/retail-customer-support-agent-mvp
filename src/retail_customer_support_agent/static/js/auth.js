// Store JWT in JavaScript memory only

let accessToken = null;
let currentUser = null;
let expirationTimer = null;

console.log("Auth JS loaded");
// Get HTML elements

const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");
const message = document.getElementById("message");
const authSection = document.getElementById("authSection");
const customerSection = document.getElementById("customerSection");
const logoutButton = document.getElementById("logoutButton");

// Expose JWT for future product and chatbot requests
export function getAccessToken() {
    return accessToken;
}

export function getCurrentUser() {
    return currentUser;
}


// Display messages

export function showMessage(text, type) {
    message.textContent = text;
    message.className = `alert alert-${type} mt-3`;
    message.hidden = false;
}


// Switch between login and registration forms

function showForm(type) {

    const isLogin = type === "login";

    loginForm.hidden = !isLogin;

    registerForm.hidden = isLogin;

    message.hidden = true;

    document.getElementById("showLogin").className =
        isLogin
            ? "btn btn-dark"
            : "btn btn-outline-dark";

    document.getElementById("showRegister").className =
        isLogin
            ? "btn btn-outline-dark"
            : "btn btn-dark";
}


document.getElementById("showLogin")
    .addEventListener("click", () => showForm("login"));


document.getElementById("showRegister")
    .addEventListener("click", () => showForm("register"));


// Generic POST request method

async function postRequest(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });
    const result = await response.json();
    if (!response.ok) {
        throw new Error(
            typeof result.detail === "string"
                ? result.detail
                : "Request failed"
        );
    }
    return result;
}


// Registration

registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = registerForm.querySelector(
        'button[type="submit"]'
    );

    button.disabled = true;
    message.hidden = true;
    const formData = new FormData(registerForm);
    const request = Object.fromEntries(formData);
    try {

        await postRequest(
            "/api/auth/register",
            request
        );

        registerForm.reset();
        showForm("login");
        showMessage(
            "Registration successful. Please sign in.",
            "success"
        );

    } catch (error) {
        showMessage(error.message, "danger");
    } finally {
        button.disabled = false;
    }
});


// Login

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = loginForm.querySelector(
        'button[type="submit"]'
    );

    button.disabled = true;
    message.hidden = true;
    const formData = new FormData(loginForm);
    const request = Object.fromEntries(formData);

    try {
        const response = await postRequest(
            "/api/auth/login",
            request
        );
        // Save JWT in memory
        accessToken = response.accessToken;
        currentUser = {
            userId: response.userId,
            customerId: response.customerId,
            username: response.username,
            role: response.role
        };

        // Clear submitted credentials
        loginForm.reset();

        // Hide login section
        authSection.hidden = true;

        // Display customer homepage
        customerSection.hidden = false;
        logoutButton.hidden = false;

        document.getElementById("welcomeMessage")
            .textContent = `Welcome, ${currentUser.username}!`;

        // Automatically log out on token expiration
        clearTimeout(expirationTimer);
        expirationTimer = setTimeout(() => {
            logout();
            showMessage(
                "Your session has expired. Please sign in again.",
                "warning"
            );
        }, response.expiresIn * 1000);

        document.dispatchEvent(new Event("auth:login"));
        console.log("Login successful. Dispatching event");

    } catch (error) {
        showMessage(error.message, "danger");
    } finally {
        button.disabled = false;
    }
});


// Logout

export function logout() {
    accessToken = null;
    currentUser = null;
    clearTimeout(expirationTimer);
    expirationTimer = null;
    customerSection.hidden = true;
    authSection.hidden = false;
    logoutButton.hidden = true;
    document.getElementById("productSection").replaceChildren();
    document.getElementById("welcomeMessage").textContent = "";
    showForm("login");
    loginForm.reset();
    document.dispatchEvent(new Event("auth:logout"));
}

logoutButton.addEventListener("click", logout);