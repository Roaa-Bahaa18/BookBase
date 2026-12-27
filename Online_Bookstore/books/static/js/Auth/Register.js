const API = 'http://127.0.0.1:8000';

//CSRF Token from the browsers cookie so javascript can send request
function getCookie(name) {
    let cookieValue = null;
//check if cookie exists
    if (document.cookie) {
        const cookies = document.cookie.split(';');

        for (let cookie of cookies) {
            cookie = cookie.trim();
            // check if it is the requested cookie
            if (cookie.startsWith(name + '=')) {
                //remove cookie name and the = sign
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }

    return cookieValue;
}

// for the eye sign in the password form
function setupPasswordToggle(inputId, toggleId) {
    const input = document.getElementById(inputId);
    const toggle = document.getElementById(toggleId);

    toggle.addEventListener('click', () => {
        if (input.type === 'password') {
            input.type = 'text';
            toggle.classList.replace('fa-eye', 'fa-eye-slash');
        } else {
            input.type = 'password';
            toggle.classList.replace('fa-eye-slash', 'fa-eye');
        }
    });
}

setupPasswordToggle('password', 'togglePassword');
setupPasswordToggle('confirmPassword', 'toggleConfirmPassword');


document.getElementById('registerBtn').addEventListener('click', async () => {

    const username = document.getElementById('username').value;
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    const firstname = document.getElementById('firstname').value;
    const lastname = document.getElementById('lastname').value;
    const phone = document.getElementById('phone').value;
    const shippingaddress = document.getElementById('shippingaddress').value;

    const errorMsg = document.getElementById('errorMsg');
    const successMsg = document.getElementById('successMsg');
    const button = document.getElementById('registerBtn');

    errorMsg.style.display = 'none';
    successMsg.style.display = 'none';


    if (!username || !email || !password || !confirmPassword ||
        !firstname || !lastname || !phone || !shippingaddress) {
        errorMsg.textContent = 'Please fill all required fields.';
        errorMsg.style.display = 'block';
        return;
    }

if (!/^\d{11}$/.test(phone)) {
    errorMsg.textContent = 'Phone number must be at least 11 characters.';
    errorMsg.style.display = 'block';
    return;
}

    const isValidEmail = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/.test(email);

    if (!isValidEmail) {
        errorMsg.textContent = 'Invalid Email Format.';
        errorMsg.style.display = 'block';
        return;
    }
    if (password !== confirmPassword) {
        errorMsg.textContent = 'Passwords do not match.';
        errorMsg.style.display = 'block';
        return;
    }

    const hasUpperCase = /[A-Z]/.test(password);
    const hasLowerCase = /[a-z]/.test(password);
    const hasNumber = /[0-9]/.test(password);
    const hasSpecial = /[^a-zA-Z0-9]/.test(password);
    const hasValidLength = password.length >= 8 && password.length <= 12;

    if (!hasValidLength) {
        errorMsg.textContent = 'Password must contain between 8 and 12 characters.';
        errorMsg.style.display = 'block';
        return;
    }

    if (!hasUpperCase) {
        errorMsg.textContent = 'Password must contain at least one uppercase character.';
        errorMsg.style.display = 'block';
        return;
    }

    if (!hasLowerCase) {
        errorMsg.textContent = 'Password must contain at least one lowercase character.';
        errorMsg.style.display = 'block';
        return;
    }

    if (!hasNumber) {
        errorMsg.textContent = 'Password must contain at least one digit.';
        errorMsg.style.display = 'block';
        return;
    }

    if (!hasSpecial) {
        errorMsg.textContent = 'Password must contain at least one special character.';
        errorMsg.style.display = 'block';
        return;
    }
    try {
        button.innerText = 'Creating account...';
        button.disabled = true;

        const response = await fetch(`${API}/auth/register/`, {
            method: 'POST',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                email: email,
                password: password,
                first_name: firstname,
                last_name: lastname,
                phone_number: phone,
                shipping_address: shippingaddress,
                username: username
})
        });
        const data = await response.json();


        if (response.ok) {
            successMsg.textContent = data.message || 'Account created successfully!';
            successMsg.style.display = 'block';

            window.location.href = '/login/';
        } else {
            errorMsg.textContent = data.message || 'Registration failed.';
            errorMsg.style.display = 'block';
        }

    } catch {
        errorMsg.textContent = 'Could not connect to the server.';
        errorMsg.style.display = 'block';

    } finally {
        button.innerText = 'Submit';
        button.disabled = false;
    }
});
