const API = 'http://127.0.0.1:8000';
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
let allBooks = [];

async function addToCart(isbn) {
    try {
        const response = await fetch(`${API}/cart/add/`, {
            method: 'POST',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                ISBN: isbn,
                quantity: 1
            })
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Could not add book');
        }
        alert('Book added to cart successfully!');
    } catch (error) {
        console.error(error);
        alert(error.message);
    }
}
function displayBooks(books) {
    const container = document.getElementById("booksContainer");
    container.innerHTML = '';
    if (books.length === 0) {
        container.textContent = 'No books found';
        return;
    }
    books.forEach(book => {
        const bookCard = document.createElement('div');
        console.log(book.ISBN);
        console.log(`${IMAGES_URL}/${book.ISBN}.jpg`);
        bookCard.classList.add('book-card');
        bookCard.innerHTML = `
            <div class="book-image">
                <img src="${IMAGES_URL}/${book.ISBN}.jpg"
                alt="${book.title}"
                onerror="this.src='${IMAGES_URL}/default-book.png'">
         </div>
         <div class="book-info">
            <h5>${book.title}</h5>
            <p><strong>ISBN:</strong> ${book.ISBN}</p>
            <p><strong>Author:</strong> ${book.authors.join(', ')}</p>
            <p><strong>Publisher:</strong> ${book.publisher}</p>
            <p><strong>Price:</strong> ${book.price}</p>
            <p><strong>Category:</strong> ${book.category}</p>
            <p><strong>Quantity:</strong> ${book.Stock}</p>
            <p><strong>Publication Year:</strong> ${book.publication_year}</p>
            </div>
            <button class="add-to-cart-btn">
                Add to Shopping Cart
            </button>

        `;
        const button = bookCard.querySelector('.add-to-cart-btn');
        button.addEventListener('click', () => {
            addToCart(book.ISBN);
        });
       container.appendChild(bookCard);
    });
}
async function loadBooks() {
    try {
        const response = await fetch(`${API}/books/getbooks/`);
        if (!response.ok) {
            throw new Error('Could not load books');
        }
        const data = await response.json();
        allBooks = data.books;
        displayBooks(allBooks);
    } catch (error) {
        console.error(error);
        alert(error.message);
    }
}

document.getElementById('bookSearch').addEventListener('input', event => {
    const search = event.target.value.toLowerCase();
    const filteredBooks = allBooks.filter(book => {
        return (
            String(book.ISBN).toLowerCase().includes(search) ||
            book.title.toLowerCase().includes(search) ||
            book.authors.join(' ').toLowerCase().includes(search) ||
            book.publisher.toLowerCase().includes(search) ||
            book.category.toLowerCase().includes(search)
        );
    });


    displayBooks(filteredBooks);
});

document.querySelectorAll('.category-item').forEach(item => {
    item.addEventListener('click', event => {
        event.preventDefault();
        const category = item.dataset.category.toLowerCase();
        const filteredBooks = allBooks.filter(book =>
            book.category.toLowerCase() === category
        );
        displayBooks(filteredBooks);
    });
});
loadBooks();

