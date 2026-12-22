
const API = 'http://127.0.0.1:8000';

//CSRF Token
function getCookie(name) {
    let cookieValue = null;

    if (document.cookie) {
        const cookies = document.cookie.split(';');

        for (let cookie of cookies) {
            cookie = cookie.trim();

            if (cookie.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }

    return cookieValue;
}

document.getElementById('togglePassword').addEventListener('click', () => {
    const password = document.getElementById('password');
    const togglePassword = document.getElementById('togglePassword');

    if (password.type === 'password') {
        password.type = 'text';
        togglePassword.classList.replace('fa-eye', 'fa-eye-slash');
    } else {
        password.type = 'password';
        togglePassword.classList.replace('fa-eye-slash', 'fa-eye');
    }
});

document.getElementById('loginBtn').addEventListener('click', async () => {

    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    const errorMsg = document.getElementById('errorMsg');
    const successMsg = document.getElementById('successMsg');
    const button = document.getElementById('loginBtn');

    errorMsg.style.display = 'none';
    successMsg.style.display = 'none';

    if (!email || !password) {
        errorMsg.textContent = 'Please fill all required fields.';
        errorMsg.style.display = 'block';
        return;
    }

    try {
        button.innerText = 'Signing in..';
        button.disabled = true;

        const response = await fetch(`${API}/auth/login/`, {
            method: 'POST',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                Email: email,
                Password: password
            })
        });

        const data = await response.json();

        if (!response.ok) {
            errorMsg.textContent = data.message || 'Login failed.';
            errorMsg.style.display = 'block';
            return;
        }

        successMsg.textContent = 'Login successful!';
        successMsg.style.display = 'block';

        if (data.role === 'Admin') {
            window.location.href = '../Admin/AdminPage.html';
        } else if (data.role === 'Customer') {
            window.location.href = '../Customer/CustomerPage.html';
        } else {
            errorMsg.textContent = 'Invalid role.';
            errorMsg.style.display = 'block';
        }

    } catch {
        errorMsg.textContent = 'Could not connect to the server.';
        errorMsg.style.display = 'block';

    } finally {
        button.innerText = 'Sign In';
        button.disabled = false;
    }
});
