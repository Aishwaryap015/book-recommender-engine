/**
 * UI: PASSWORD VISIBILITY TOGGLE
 * Changes input type and toggles the icon between hidden (🙈) and visible (👁️).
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
 * UI: TOAST NOTIFICATION
 * Displays a centered message for 2 seconds before running a callback.
 */
window.showToast = function(msg, callback) {
    const toast = document.createElement('div');
    toast.className = "fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-[#f1b40e] text-black px-8 py-4 rounded-xl font-black z-[9999] shadow-2xl border-2 border-black text-center animate-in zoom-in duration-300";
    toast.style.minWidth = "280px";
    toast.innerText = msg;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('animate-out', 'fade-out', 'zoom-out');
        setTimeout(() => {
            toast.remove();
            if (callback) callback();
        }, 300);
    }, 2000);
};

/**
 * AUTH: REGISTER SUBMISSION
 * Includes alphanumeric validation and transition to Preference Modal.
 */
window.submitRegister = async function() {
    const first = document.getElementById('reg-first').value.trim();
    const last = document.getElementById('reg-last').value.trim();
    const email = document.getElementById('reg-email').value.trim();
    const pass = document.getElementById('reg-pass').value;
    const confirm = document.getElementById('reg-confirm').value;

    // RULE: 6+ chars, 1 Capital, 1 Special character
    const passRegex = /^(?=.*[A-Z])(?=.*[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]).{6,}$/;

    if (!first || !email) {
        alert("First Name and Email are required.");
        return;
    }

    if (pass !== confirm) {
        alert("Password doesn't matched");
        return;
    }

    if (!passRegex.test(pass)) {
        alert("Password must be 6+ characters with at least 1 Capital letter and 1 Special character (e.g., Abcd@5)");
        return;
    }

    try {
        const response = await fetch('/api/register/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
           body: JSON.stringify({
    first,
    last,
    email,
    pass,
    confirm
})
        });

        if (response.ok) {
            window.showToast("USER REGISTERED!", () => {
                if (window.DoodleApp) window.DoodleApp.closeModal();
                const prefModal = document.getElementById('prefModal');
                if (prefModal) prefModal.classList.remove('hidden');
            });
        } else {
            alert("Registration failed. Please check your details.");
        }
    } catch (err) {
        console.error("Register Error:", err);
    }
};

/**
 * AUTH: LOGIN & GUEST ACCESS
 */
window.submitLogin = async function() {
    const username = document.getElementById('login-user').value;
    const password = document.getElementById('login-pass').value;

    try {
        const res = await fetch('/api/login/', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json', 
                'X-CSRFToken': getCookie('csrftoken') 
            },
            body: JSON.stringify({ username, password })
        });

        if (res.ok) {
            location.reload(); 
        } else {
            alert("Invalid Credentials");
        }
    } catch (err) {
        alert("Login failed.");
    }
};

window.submitGuest = async function() {
    try {
        const res = await fetch('/api/guest-login/', {
            method: 'POST',
            headers: { 'X-CSRFToken': getCookie('csrftoken') }
        });
        
        if (res.ok) {
            window.showToast("GUEST LOGGED IN", () => {
                if (window.DoodleApp) window.DoodleApp.closeModal();
                const prefModal = document.getElementById('prefModal');
                if (prefModal) prefModal.classList.remove('hidden');
            });
        }
    } catch (err) {
        console.error("Guest Error:", err);
    }
};

/**
 * AUTH: FORGOT PASSWORD
 */
window.showForgot = function() {
    const container = document.getElementById('login-container');
    if (!container) return;

    container.innerHTML = `
        <div class="animate-in fade-in duration-500">
            <h2 class="text-white font-black text-xs mb-4 uppercase tracking-widest">Reset Password</h2>
            <input type="text" id="forgot-id" placeholder="Enter Registered Email / Username" 
                class="w-full bg-slate-800 border-none rounded-xl p-3.5 text-xs text-white outline-none mb-4">
            <button onclick="submitForgot()" class="w-full bg-[#f1b40e] text-black font-black py-3 rounded-xl text-[10px] uppercase">
                Submit Request
            </button>
            <button onclick="location.reload()" class="w-full text-slate-500 text-[9px] mt-4 uppercase font-bold text-center">Back to Login</button>
        </div>
    `;
};

window.submitForgot = function() {
    window.showToast("Password reset link sent to your registered email id.....");
};

/**
 * UTILS: CSRF Helper
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}