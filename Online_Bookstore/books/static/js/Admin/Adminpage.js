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
async function getCounts(){
    try{
        const response = await fetch(`${API}/books/getcount/`,{
        credentials: 'include'});
        const data = await response.json();
        if(!response.ok){
            throw new Error('Could not load books');
        }
        document.getElementById('totalBooks').textContent = data.books;
        document.getElementById('totalCustomers').textContent = data.customers;
        document.getElementById('pendingOrders').textContent = data.pending_orders;
        document.getElementById('totalSales').textContent = data.total_sales;
    }
    catch(error){
        console.error(error);
        alert('Could not fetch statistics');
    }
}
let booksData = [];
async function loadBooks(){
    try{
        const response = await fetch(`${API}/books/getbooks/`,{
            credentials: 'include'
        });
        const data = await response.json();
        const books = data.books;
        booksData = books;
        if(!response.ok){
            throw new Error('Could not load books');
        }
        const table = document.getElementById('booksTableBody');
        const select = document.getElementById('replenishmentBookSelect');
        //clear any existing data
        table.innerHTML= '';
        books.forEach(book => {
            const row = document.createElement('tr');
            row.innerHTML = `
            <td>${book.ISBN}</td>
            <td>${book.title}</td>
            <td>${book.authors.join(", ")}</td>
            <td>${book.publisher}</td>
            <td>${book.category}</td>
            <td>${book.price}</td>
            <td>${book.Stock}</td>
            <td>
            <button class="editBookBtn" data.isbn="${book.ISBN}">
                Edit Stock
                </button>
                </td>
             <td>
            <button class="editBookBtn" data.isbn="${book.ISBN}">
                Place Order
                </button>
            </td>
            `;
            table.appendChild(row);

            const option = document.createElement('option');
            option.value = book.ISBN;
            option.textContent = "(" + book.ISBN + ") "+ book.title;

            select.appendChild(option);
         });
    }catch(error){
        console.error(error);
        alert('Could not load books');
    }
}

async function loadPublisherOrders() {
    try {
        const response = await fetch(`${API}/books/publisher_orders/`, {
            credentials: 'include'
        });

        const data = await response.json();

        if (!response.ok) {
            console.log("Status:", response.status);
            console.log("Backend response:", data);
            throw new Error('Could not load publisher orders');
        }

        const table = document.getElementById('publisherOrdersTableBody');
        table.innerHTML = '';

        data.forEach(order => {
            const book = booksData.find(b => b.ISBN === order.ISBN);
            const row = document.createElement('tr');
            row.dataset.status = order.Status;

            row.innerHTML = `
                <td>${order.OrderID}</td>
                <td>${book ? book.title : 'Unknown Book'}</td>
                <td>${order.ISBN}</td>
                <td>${book ? book.publisher : 'Unknown Publisher'}</td>
                <td>${order.Quantity}</td>
                <td>${order.OrderDate}</td>
                <td>${order.Status}</td>
                <td>
                <button
                    class="confirm-btn"
                    data-id="${order.OrderID}"
                     ${order.Status === 'Confirmed' ? 'disabled' : ''}>
                     ${order.Status === 'Confirmed' ? 'Confirmed' : 'Confirm'}
                    </button>
                    </td>
            `;

            table.appendChild(row);
        });

    } catch (error) {
        console.error("Publisher orders error:", error);
    }
}

async function loadPendingOrdersReport() {
    try {
        const response = await fetch(`${API}/books/pending_orders/`, {
            credentials: 'include'
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error('Could not load pending publisher orders');
        }

        const table = document.getElementById('pendingOrdersReportTableBody');
        table.innerHTML = '';

        data.forEach(order => {
            const book = booksData.find(b => b.ISBN === order.ISBN);

            const row = document.createElement('tr');

            row.innerHTML = `
                <td>${order.OrderID}</td>
                <td>${book ? book.title : 'Unknown Book'}</td>
                <td>${order.ISBN}</td>
                <td>${book ? book.publisher : 'Unknown Publisher'}</td>
                <td>${order.Quantity}</td>
                <td>${order.OrderDate}</td>
            `;

            table.appendChild(row);
        });

    } catch (error) {
        console.error('Pending orders report error:', error);
    }
}
document.getElementById('addBookBtn').addEventListener('click', () => {
    document.getElementById('addBookForm').style.display = 'block';
    document.getElementById('bookForm').scrollIntoView({
        behavior: 'smooth'
    });
});

document.getElementById('cancelBookBtn').addEventListener('click', () => {
    document.getElementById('addBookForm').style.display = 'none';
});

document.getElementById('bookForm').addEventListener('submit', async event => {
    event.preventDefault();

    const book = {
        ISBN: document.getElementById('bookISBN').value,
        Title: document.getElementById('bookTitle').value,
        authors: document.getElementById('bookAuthor').value,
        publisher: document.getElementById('bookPublisher').value,
        publication_year: document.getElementById('publicationYear').value,
        category: document.getElementById('bookCategory').value,
        price: document.getElementById('bookPrice').value,
        quantity: document.getElementById('bookStock').value,
        threshold: document.getElementById('stockThreshold').value
    };
    const currentYear = new Date().getFullYear();
    if (Number(book.publication_year) > currentYear) {
        alert("Publication year cannot be in the future!");
        return;
    }

    try {
        const response = await fetch(`${API}/books/addbook/`, {
            method: 'POST',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify(book)
        });

        const data = await response.json();

        if (response.ok) {
            alert(data.message || 'Book added successfully!');
            event.target.reset();
            document.getElementById('addBookForm').style.display = 'none';
        } else {
            alert(data.message || 'Could not add book.');
        }
    } catch {
        alert('Could not connect to the server.');
    }
});

document.getElementById('booksTableBody').addEventListener('click', async event => {
    //check that the clicked element is editbookbtn
    if (!event.target.classList.contains('editBookBtn')) return;
    const buttonText = event.target.textContent.trim();
    const row = event.target.closest('tr');
    const isbn = row.cells[0].textContent;
    const stock = prompt('Enter the new stock quantity:');

    if (stock === null) return;

    if (stock.trim() === '' || !Number.isInteger(Number(stock)) || Number(stock) < 0) {
        alert('Please enter a valid stock quantity.');
        return;
    }
if(buttonText == "Edit Stock"){
    try {

        const response = await fetch(
            `${API}/books/modifybook/${encodeURIComponent(isbn)}/`,
            {
                method: 'PUT',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({ Stock: Number(stock) })
            }
        );

        const data = await response.json();

        alert(data.message || (response.ok ? 'Stock updated!' : 'Could not update stock.'));


    } catch {
        alert('Could not connect to the server Or Invalid Stock (Below Threshold)');
    }}
    else if (buttonText == "Place Order"){
    try{
        const publisher = row.cells[3].textContent;
        const response = await fetch(
            `${API}/books/place_publisher_order/`,
            {
                method: 'PUT',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({ quantity: Number(stock),
                                        publisher : publisher,
                                        ISBN: isbn})
            }
        );

        const data = await response.json();
         loadPublisherOrders();
         loadPendingOrdersReport();
            alert(data.message || (response.ok ? 'Order Placed!' : 'Could not place order.'));

        }
    catch {
        alert('Could not connect to the server');
    }}
});

document.getElementById('publisherOrdersTableBody').addEventListener('click', async event => {
    const button = event.target.closest('.confirm-btn');
    if (!button || button.disabled) return;

    const orderId = button.dataset.id;

    if (!confirm('Are you sure you want to confirm this order?')) return;

    try {
         button.disabled = true;
        const response = await fetch(
            `${API}/books/confirmorder/${encodeURIComponent(orderId)}/`,
            {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken')
                }
            }
        );

        const data = await response.json();
        if (!response.ok) {
            button.disabled = false;
            alert(data.message || 'Could not confirm order.');
            return;
        }
        alert(data.message || 'Order confirmed successfully!');

        await loadPublisherOrders();
        await loadPendingOrdersReport();
        await getCounts();
    } catch {
        button.disabled = false;
        console.error(error);
        alert('Could not connect to the server.');
    }
});

document.getElementById('bookSearch').addEventListener('input', event => {
    const search = event.target.value.toLowerCase();
    const rows = document.querySelectorAll('#booksTableBody tr');

    rows.forEach(row => {
        row.style.display = row.textContent.toLowerCase().includes(search) ? '' : 'none';
    });
});

document.getElementById('orderStatus').addEventListener('change', event => {
    const status = event.target.value.toLowerCase();
    const rows = document.querySelectorAll('#publisherOrdersTableBody tr');

    rows.forEach(row => {
        const rowStatus = row.dataset.status.toLowerCase();

        row.style.display =
            status === 'all' || rowStatus.includes(status) ? '' : 'none';
    });
});

document.getElementById('generateSalesReportBtn').addEventListener('click', async () => {
    const startDate = document.getElementById('salesStartDate').value;
    const endDate = document.getElementById('salesEndDate').value;

    if (!startDate || !endDate) {
        alert('Please select both dates.');
        return;
    }

    try {
        const response = await fetch(
            `${API}/books/total_sales/?start_date=${startDate}&end_date=${endDate}`,
            { credentials: 'include' }
        );

        const data = await response.json();

        if (response.ok) {
            document.getElementById('totalSalesAmount').textContent = data.total_sales;
        } else {
            alert(data.message || 'Could not generate report.');
        }
    } catch {
        alert('Could not connect to the server.');
    }
});

document.getElementById('generateTopCustomersReportBtn').addEventListener('click', async () => {
    try {
        const response = await fetch(
            `${API}/books/top_5_customers/`,
            { credentials: 'include' }
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.message || 'Could not generate report.');
            return;
        }

        const table = document.getElementById('topCustomersTableBody');
        table.innerHTML = '';

        data.forEach(customer => {
            const row = document.createElement('tr');

            row.innerHTML = `
                <td>${customer.customer_name}</td>
                <td>${customer.email}</td>
                <td>${customer.orders}</td>
                <td>${customer.total_purchase}</td>
            `;

            table.appendChild(row);
        });
    } catch {
        alert('Could not connect to the server.');
    }
});

document.getElementById('generateTopBooksReportBtn').addEventListener('click', async () => {
    const category = document.getElementById('topBooksCategory').value;
    try {
        const response = await fetch(
               `${API}/books/top_3_selling_books/?category=${encodeURIComponent(category)}`,
            {
                method: 'GET',
                credentials: 'include'
            }
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.message || 'Could not generate report.');
            return;
        }

        const table = document.getElementById('topBooksTableBody');
        table.innerHTML = '';

        data.forEach(book => {
            const row = document.createElement('tr');

            row.innerHTML = `
                <td>${book.Title}</td>
                <td>${book.authors.join(", ")}</td>
                <td>${book.total_sold}</td>
                <td>${book.total_sales}</td>
            `;

            table.appendChild(row);
        });
    } catch {
        alert('Could not connect to the server.');
    }
});

document.getElementById('generateReplenishmentCountBtn').addEventListener('click', async () => {
    const isbn = document.getElementById('replenishmentBookSelect').value;

    if (!isbn) {
        alert('Please select a book.');
        return;
    }

    try {
        const response = await fetch(
            `${API}/books/total_num_of_orders/?isbn=${encodeURIComponent(isbn)}`,
            { credentials: 'include' }
        );

        const data = await response.json();

        if (response.ok) {
            document.getElementById('replenishmentOrderCount').textContent = data.times_ordered;
        } else {
            alert(data.message || 'Could not generate report.');
        }
    } catch {
        alert('Could not connect to the server.');
    }
});

async function loadCustomer(){
    try{
        const response = await fetch(`${API}/admin/getcustomers/`,{
            credentials: 'include'
        });
        const data_1 = await response.json();
        const data = data_1.customers;
        if(!response.ok){
            throw new Error('Could not load customers');
        }
         const table = document.getElementById('customersTableBody');
         table.innerHTML = '';

        data.forEach(customer => {
            const row = document.createElement('tr');
            row.innerHTML = `
            <td>${customer.customer_id}</td>
            <td>${customer.Name}</td>
            <td>${customer.email}</td>
            <td>${customer.phone}</td>
            <td>${customer.address}</td>`

            table.appendChild(row);
         });
    }catch(error){
        console.error(error);
        alert('Could not load customers');
    }
}
document.getElementById('customerSearch').addEventListener('input', event => {
    const search = event.target.value.toLowerCase();
    const rows = document.querySelectorAll('#customersTableBody tr');

    rows.forEach(row => {
        row.style.display = row.textContent.toLowerCase().includes(search) ? '' : 'none';
    });
});
loadBooks().then(() => {
    loadPublisherOrders();
    loadPendingOrdersReport();
});

getCounts();
loadCustomer();

function deleteCookie() {
    document.cookie = `csrftoken=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;`;
    document.cookie = `sessionid=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;`;
}