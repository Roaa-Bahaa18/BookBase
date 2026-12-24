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

async function displayProfile(){
    try{
    const response = await fetch(`${API}/customer/get_profile/`, {
            method: 'GET',
            credentials: 'include'
        });
        if (!response.ok) {
            throw new Error('Could not load profile');
        }

        const user = await response.json();

        document.getElementById('profileName').textContent = user.first_name + " " + user.last_name;
        document.getElementById('profileEmail').textContent = user.email;
        document.getElementById('profilePhone').textContent = user.phone;
        document.getElementById('profileAddress').textContent = user.address;

        document.getElementById('editName').value =
            `${user.first_name || ''} ${user.last_name || ''}`.trim();

        document.getElementById('editEmail').value = user.email || '';

        document.getElementById('editPhone').value = user.phone || '';

        document.getElementById('editAddress').value = user.address || '';
        }
       catch(error){
        console.log(error)
       }
}

async function pastOrders(){
    try{
        const response = await fetch(`${API}/orders/history/`,{credentials: 'include'});
        if(!response.ok){
        throw new Error('Could not fetch past orders');}
        const orders = await response.json();

        const container = document.getElementById('ordersContainer');
        container.innerHTML = '';
        orders.forEach(order => {
            const orderItem = document.createElement('div');
            orderItem.classList.add('order-item');
            const bookList = order.books.map(book => `
            <li>
                    ${book.title} (ISBN: ${book.isbn})
                    -Quantity: ${book.quantity}
                    -Unit Price: ${book.current_unit_price}
            </li>`).join('');

            orderItem.innerHTML = `
            <div class="order-header">
                <h5>Order #${order.order_number}</h5>
                <span class="order-status">${order.status}</span>
            </div>

            <p><strong>Order Date:</strong> ${order.order_date}</p>

            <p><strong>Publisher:</strong> ${order.publisher}</p>

            <p><strong>Books:</strong></p>
            <ul>
                ${booksList}
            </ul>

            <p><strong>Total:</strong> ${order.total_price} EGP</p>
        `;
        container.appendChild(orderItem);
        })
    }catch(error){
    console.log(error);}
}

displayProfile();
pastOrders();

document.querySelector('.edit-profile-form').addEventListener('submit',async event => {
    event.preventDefault();

    const username = document.getElementById('editName').value;
    const email = document.getElementById('editEmail').value;
    const phone = document.getElementById('editPhone').value;
    const address = document.getElementById('editAddress').value;
    const password = document.getElementById('editPassword').value;

    const isValidEmail = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/.test(email);

    if (!isValidEmail) {
        errorMsg.textContent = 'Invalid Email Format.';
        errorMsg.style.display = 'block';
        return;
    }
     const hasUpperCase = /[A-Z]/.test(password);
    const hasLowerCase = /[a-z]/.test(password);
    const hasNumber = /[0-9]/.test(password);
    const hasSpecial = /[^a-zA-Z0-9]/.test(password);
    const hasValidLength = password.length >= 8 && password.length <= 12;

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

    if (!hasValidLength) {
        errorMsg.textContent = 'Password must contain between 8 and 12 characters.';
        errorMsg.style.display = 'block';
        return;
    }

    try {
        const response = await fetch(`${API}/auth/profile/`, {
            method: 'PATCH',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                username: username,
                email: email,
                phone_number: phone,
                shipping_address: address
            })
        });

        const response2 = await fetch(`${API}/auth/forgot-password/`, {
            method: 'POST',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                Email: email,
                Password: password,
                ConfirmPassword: password
            })
        });


        if (!response.ok || !response2.ok)  {
            throw new Error(data.error || 'Could not update profile');
        }
        const data = await response.json();
        const data2 = await response2.json();

        alert('Profile updated successfully!');

        // Clear password field after successful update
        document.getElementById('editPassword').value = '';

    } catch (error) {
        console.error(error);
        alert(error.message);
    }
});