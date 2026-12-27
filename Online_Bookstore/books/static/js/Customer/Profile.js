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
        console.error(error)
       }
}

async function pastOrders(){
    try{
        const response = await fetch(`${API}/orders/history/`,{credentials: 'include'});
        if(!response.ok){
            throw new Error('Could not fetch past orders');}
        const data = await response.json();
        const orders = data.orders;

        const container = document.getElementById('ordersContainer');
        container.innerHTML = '';
        orders.forEach(order => {
            const orderItem = document.createElement('div');
            orderItem.classList.add('order-item');
            const bookList = order.books.map(book => `
            <li>
                ${book.title} (ISBN: ${book.ISBN})<br>
                - Quantity: ${book.quantity}<br>
                - Unit Price: ${book.current_unit_price} EGP
            </li>`).join('');

            orderItem.innerHTML = `
            <div class="order-header">
                <h5>Order #${order.order_number}</h5>
                <span class="order-status">${order.status}</span>
            </div>

            <p><strong>Order Date:</strong> ${order.order_date}</p>

            <p><strong>Books:</strong></p>
            <ul>
                ${bookList}
            </ul>

            <p><strong>Total:</strong> ${order.total_price} EGP</p>
        `;
        container.appendChild(orderItem);
        })
    }catch(error){
    console.error(error);}
}

displayProfile();
pastOrders();


document.querySelector('.edit-profile-form').addEventListener('submit',async event => {
    event.preventDefault();

    const errorMsg = document.getElementById('errorMsg');
    errorMsg.textContent = '';
    errorMsg.style.display = 'none';
   
    const fullName = document.getElementById('editName').value.trim();
    const nameParts = fullName.split(/\s+/);

    const first_name = nameParts[0];
    const last_name = nameParts.slice(1).join(' ');

    const email = document.getElementById('editEmail').value.trim();
    const phone = document.getElementById('editPhone').value.trim();
    const address = document.getElementById('editAddress').value.trim();

    const currentPassword = document.getElementById('currentPassword').value;
    const newPassword = document.getElementById('newPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;

    if (!first_name || !last_name || !email || !phone || !address) {
        errorMsg.textContent = 'Please fill all required fields.';
        errorMsg.style.display = 'block';
        return;
    }
if (!/^\d{11}$/.test(phone)) {
    errorMsg.textContent = 'Phone number must be at least 11 characters.';
    errorMsg.style.display = 'block';
    return;
}
    const isValidEmail =
        /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/.test(email);

    if (!isValidEmail) {
        errorMsg.textContent = 'Invalid Email Format.';
        errorMsg.style.display = 'block';
        return;
    }

    const changingPassword =
        newPassword.length > 0 ||
        confirmPassword.length > 0;

    if (changingPassword) {

        if (!currentPassword || !newPassword || !confirmPassword) {
            errorMsg.textContent =
                'Fill in all three password fields to change your password.';
            errorMsg.style.display = 'block';
            return;
        }

        if (newPassword.length < 8 || newPassword.length > 12) {
            errorMsg.textContent =
                'Password must contain between 8 and 12 characters.';
            errorMsg.style.display = 'block';
            return;
        }

        if (!/[A-Z]/.test(newPassword)) {
            errorMsg.textContent =
                'Password must contain at least one uppercase character.';
            errorMsg.style.display = 'block';
            return;
        }

        if (!/[a-z]/.test(newPassword)) {
            errorMsg.textContent =
                'Password must contain at least one lowercase character.';
            errorMsg.style.display = 'block';
            return;
        }

        if (!/[0-9]/.test(newPassword)) {
            errorMsg.textContent =
                'Password must contain at least one digit.';
            errorMsg.style.display = 'block';
            return;
        }

        if (!/[^a-zA-Z0-9]/.test(newPassword)) {
            errorMsg.textContent =
                'Password must contain at least one special character.';
            errorMsg.style.display = 'block';
            return;
        }

        if (newPassword !== confirmPassword) {
            errorMsg.textContent = 'Passwords do not match.';
            errorMsg.style.display = 'block';
            return;
        }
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
            first_name: first_name,
            last_name: last_name,
            email: email,
            phone_number: phone,
            shipping_address: address
})
        });

      

        const data = await response.json();
        
        

if (!response.ok) {
    throw new Error(data.error || 'Could not update profile');
}


if (changingPassword) {
    const passwordResponse = await fetch(`${API}/auth/change-password/`, {
        method: 'POST',
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({
            current_password: currentPassword,
            new_password: newPassword,
            confirm_password: confirmPassword
        })
    });

    const passwordData = await passwordResponse.json();

    if (!passwordResponse.ok) {
        throw new Error(passwordData.error || 'Could not change password.');
    }
}

    // Clear password fields
    document.getElementById('currentPassword').value = '';
    document.getElementById('newPassword').value = '';
    document.getElementById('confirmPassword').value = '';


        alert('Profile updated successfully!');
       await displayProfile();


    } catch (error) {
        console.error(error);
        alert(error.message);
    }
});

document.getElementById('logoutBtn').addEventListener('click', async event => {
    event.preventDefault();
    const loginPage = event.currentTarget.href;

    try {
        const response = await fetch(`${API}/auth/logout/`, {
            method: 'POST',
            credentials: 'include'
        });
        if (!response.ok) {
            throw new Error('Logout failed');
        }
        deleteCookie('csrftoken');
        deleteCookie('sessionid');
        window.location.href = loginPage;
    } catch (error) {
        console.error(error);
        alert(error.message);
    }
});

function deleteCookie(name) {
    document.cookie = `${name}=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;`;
}