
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
async function getCart(){
    const response = await fetch(`${API}/cart/`,{
        method: 'GET',
        credentials: 'include'
    });
    const data = await response.json();
    if(!response.ok){
        throw new Error(data.error || 'Failed to load Cart');
    }
    return data;
}
function displayCart(data){
    const container = document.getElementById('cartContainer');
    const total = document.getElementById('cartTotal');
    container.innerHTML = '';

    if(data.items.length === 0){
        container.textContent = 'Empty Cart';
        total.textContent = '0 EGP';
        return;
    }
    data.items.forEach(item =>{
        container.innerHTML += `
        <div class="cart-item">
         <div class="cart-item-details">
        <h4>${item.title}</h4>
        <p>Price: ${item.unit_price} EGP</p>
        <p>Quantity: ${item.quantity}</p>
        <p>Subtotal: ${item.subtotal} EGP</p>
        </div>
            <button type="button" class="remove-btn" data-isbn="${item.ISBN}" title="Remove from cart">
            <i class="bi bi-basket"></i>
            </button>
            </div>
            `;
    });
    total.textContent = `${data.total_price} EGP`;
}
document.addEventListener('DOMContentLoaded',async() =>{
    try{
        const data = await getCart();
        displayCart(data);
    }catch(error){
        console.error('Error:',error);
        document.getElementById('cartContainer').textContent = 'Failed to load Cart';
    }
});
document.getElementById('cartContainer').addEventListener('click',async (event) =>{
    console.log("Removing from cart..");
    const button = event.target.closest('.remove-btn');
    if (!button) return;

    const isbn = button.dataset.isbn;
        try{
            const response = await fetch(`${API}/cart/remove/`,{
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({ISBN:isbn})
            });
            const data = await response.json();
            if(!response.ok){
                throw new Error(data.error || 'Failed to remove book');
            }
            const cartData = await getCart();
            displayCart(cartData);
        }catch(error){
            console.error('Error removing book:',error);
            alert(error.message);
        }

});
// document.getElementById('clearCartBtn').addEventListener('click',async()=>{
//         try{
//             const response = await fetch(`${API}/cart/clear/`,{
//                 method: 'POST',
//                 credentials: 'include',
//                 headers: {
//                     'Content-Type': 'application/json',
//                     'X-CSRFToken': getCookie('csrftoken')
//             }
//             });
//             const data = await response.json();
//             if(!response.ok){
//                 throw new Error(data.error || 'Failed to clear cart');
//             }
//             const cartData = await getCart();
//             displayCart(cartData);
//             alert(data.message);
//         }catch(error){
//             console.error('Error clearing cart:',error);
//             alert(error.message);
//         }
// });
document.getElementById('checkoutBtn').addEventListener('click', async () => {
    try {
        const data = await getCart();

        if (data.items.length === 0) {
            alert('Your cart is empty');
            return;
        }

        document.getElementById('Checkoutsection').style.display = 'block';

    } catch (error) {
        console.error('Error:', error);
        alert(error.message);
    }
});
document.getElementById('placeOrderBtn').addEventListener('click', async() =>{
    const cardNumber = document.getElementById('cardNumber').value.trim();
    // const expiryDate = document.getElementById('expiryDate').value;
    const expiryValue = document.getElementById('expiryDate').value;
    if (!expiryValue) {
    alert('Please select an expiry date');
    return;
    }
    const [year, month] = expiryValue.split('-');
    const expiryDate = `${month}/${year.slice(-2)}`;
       try{
            const response = await fetch(`${API}/cart/checkout/`,{
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                card_number: cardNumber,
                expiry_date: expiryDate
            })
            });
            const data = await response.json();
            if(!response.ok){
                throw new Error(data.error || 'Failed to checkout');
            }

            alert(data.message);
            const cartData = await getCart();
            displayCart(cartData);
            document.getElementById('Checkoutsection').style.display = 'none';
             document.getElementById('cardNumber').value = '';
            document.getElementById('expiryDate').value = '';
        }catch(error){
            console.error('Error in checkout:',error);
            alert(error.message);
        }

});