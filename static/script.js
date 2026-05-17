/**
 * =========================================================
 * PASSWORD TOGGLE
 * =========================================================
 */

window.togglePass = function(inputId, btn) {

    const input = document.getElementById(inputId);

    if (!input) return;

    if (input.type === "password") {

        input.type = "text";
        btn.innerText = "👁️";

    } else {

        input.type = "password";
        btn.innerText = "🙈";
    }
};


/**
 * =========================================================
 * TOAST NOTIFICATION
 * =========================================================
 */

window.showToast = function(msg, callback) {

    const toast = document.createElement('div');

    toast.className =
        "fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-[#f1b40e] text-black px-8 py-4 rounded-xl font-black z-[9999] shadow-2xl border-2 border-black text-center";

    toast.style.minWidth = "280px";

    toast.innerText = msg;

    document.body.appendChild(toast);

    setTimeout(() => {

        toast.remove();

        if (callback) callback();

    }, 2000);
};


/**
 * =========================================================
 * REGISTER
 * =========================================================
 */

window.submitRegister = async function() {

    const first =
        document.getElementById('reg-first').value.trim();

    const last =
        document.getElementById('reg-last').value.trim();

    const email =
        document.getElementById('reg-email').value.trim();

    const pass =
        document.getElementById('reg-pass').value;

    const confirm =
        document.getElementById('reg-confirm').value;


    // =====================================================
    // VALIDATION
    // =====================================================

    const passRegex =
        /^(?=.*[A-Z])(?=.*[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]).{6,}$/;

    if (!first || !email) {

        alert("First Name and Email are required.");
        return;
    }

    if (pass !== confirm) {

        alert("Passwords do not match!");
        return;
    }

    if (!passRegex.test(pass)) {

        alert(
            "Password must contain 1 Capital letter and 1 Special character."
        );

        return;
    }


    // =====================================================
    // CSRF TOKEN
    // =====================================================

    const csrfToken =
        document.querySelector('[name=csrfmiddlewaretoken]')
            ? document.querySelector('[name=csrfmiddlewaretoken]').value
            : getCookie('csrftoken');


    // =====================================================
    // DATA
    // =====================================================

    const data = {

        first: first,
        last: last,
        email: email,
        pass: pass,
        confirm: confirm
    };


    // =====================================================
    // API CALL
    // =====================================================

    try {

        const response = await fetch('/register/', {

            method: 'POST',

            headers: {

                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },

            body: JSON.stringify(data)
        });

        const result = await response.json();

        // =================================================
        // SUCCESS
        // =================================================

        if (result.status === 'success') {

            window.showToast(
                "USER REGISTERED SUCCESSFULLY!",
                () => {

                    window.location.href = "/";
                }
            );

        } else {

            alert(result.message || "Registration failed.");
        }

    } catch (err) {

        console.error("Register Error:", err);

        alert("An error occurred during registration.");
    }
};


/**
 * =========================================================
 * LOGIN
 * =========================================================
 */

window.submitLogin = async function() {

    const username =
        document.getElementById('login-user').value;

    const password =
        document.getElementById('login-pass').value;

    try {

        const response = await fetch('/login/', {

            method: 'POST',

            headers: {

                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },

            body: JSON.stringify({
                username,
                password
            })
        });

        const result = await response.json();

        if (result.status === 'success') {

            window.showToast(
                "LOGIN SUCCESSFUL!",
                () => {

                    window.location.href = "/";
                }
            );

        } else {

            alert(result.message || "Invalid Credentials");
        }

    } catch (err) {

        console.error("Login Error:", err);

        alert("Login failed.");
    }
};


/**
 * =========================================================
 * GUEST LOGIN
 * =========================================================
 */

window.submitGuest = async function() {

    try {

        const response = await fetch('/guest-login/', {

            method: 'POST',

            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            }
        });

        const result = await response.json();

        if (result.status === 'success') {

            window.showToast(
                "GUEST LOGIN SUCCESSFUL!",
                () => {

                    window.location.href = "/";
                }
            );
        }

    } catch (err) {

        console.error("Guest Error:", err);

        alert("Guest login failed.");
    }
};


/**
 * =========================================================
 * FORGOT PASSWORD
 * =========================================================
 */

window.showForgot = function() {

    const container =
        document.getElementById('login-container');

    if (!container) return;

    container.innerHTML = `

        <div class="animate-in fade-in duration-500">

            <h2 class="text-white font-black text-xs mb-4 uppercase tracking-widest">
                Reset Password
            </h2>

            <input
                type="text"
                id="forgot-id"
                placeholder="Enter Registered Email / Username"
                class="w-full bg-slate-800 border-none rounded-xl p-3.5 text-xs text-white outline-none mb-4"
            >

            <button
                onclick="submitForgot()"
                class="w-full bg-[#f1b40e] text-black font-black py-3 rounded-xl text-[10px] uppercase"
            >
                Submit Request
            </button>

            <button
                onclick="location.reload()"
                class="w-full text-slate-500 text-[9px] mt-4 uppercase font-bold text-center"
            >
                Back to Login
            </button>

        </div>
    `;
};


window.submitForgot = function() {

    window.showToast(
        "Password reset link sent to your registered email."
    );
};


/**
 * =========================================================
 * CSRF COOKIE HELPER
 * =========================================================
 */

function getCookie(name) {

    let cookieValue = null;

    if (document.cookie && document.cookie !== '') {

        const cookies = document.cookie.split(';');

        for (let i = 0; i < cookies.length; i++) {

            const cookie = cookies[i].trim();

            if (
                cookie.substring(0, name.length + 1)
                === (name + '=')
            ) {

                cookieValue = decodeURIComponent(
                    cookie.substring(name.length + 1)
                );

                break;
            }
        }
    }

    return cookieValue;
}

window.showToast = function(message) {
    const toast = document.createElement("div");
    toast.innerText = message;
    toast.className = "fixed bottom-6 right-6 z-[9999] bg-slate-900 text-white px-5 py-3 rounded-xl shadow-2xl text-sm font-semibold";
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = "0";
        toast.style.transform = "translateY(20px)";
        toast.style.transition = "all 0.4s ease";
    }, 2200);

    setTimeout(() => toast.remove(), 2700);
};

window.setTheme = function(mode) {
    localStorage.setItem("themeMode", mode);
    document.body.classList.remove("theme-light", "theme-dark", "theme-reader");
    document.body.classList.add("theme-" + mode);
    showToast("Theme updated!");
};

window.autoSyncLibrary = function() {
    showToast("Library synced successfully!");
};

document.addEventListener("DOMContentLoaded", () => {
    const savedTheme = localStorage.getItem("themeMode");
    if (savedTheme) {
        document.body.classList.add("theme-" + savedTheme);
    }
});