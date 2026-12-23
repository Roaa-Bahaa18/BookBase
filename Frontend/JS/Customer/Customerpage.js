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
};

async function displayBooks(books){
    const container = document.getElementById("booksContainer");
    container.innerHTML = '';
    books.forEach(book =>{
        const bookCard = document.createElement('div');
        bookCard.classList.add('book-card');

        bookCard.innerHTML = `
         <img src="img/${book.Title}" alt="${book.Title}">
         <h5>${book.Title}<\h5>
         <p><strong>ISBN:</strong> ${book.ISBN}</p>
         <p><strong>Author:</strong> ${book.Author}</p>
         <p><strong>Publisher:</strong> ${book.Publisher}</p>
         <p><strong>Price:</strong> ${book.Price}</p>
         <p><strong>Category:</strong> ${book.category}</p>
         <p><strong>Quantity:</strong> ${book.quantity}</p>
         <p><strong>Publication Year:</strong> ${book.publication_year}</p>
           <button id="add-to-cart-btn">
                Add to Shopping Cart
            </button>
        `;
        const button = bookCard.querySelector('.add-to-cart-btn');

        button.addEventListener('click', () => {
            addToCart(book.ISBN);
        });

        container.appendChild(bookCard);
    })
};

document.querySelectorAll('.category-item').forEach(item => {
        item.addEventListener('click', async event =>{
               event.preventDefault();
               const category = item.dataset.category;
               try{
                    const response = await fetch(`${API}/books/search/category/`,{
                        credentials: 'include',
                        body: JSON.stringify({
                            category: category
                        })
                    });
                    if(!response.ok){
                        throw new Error('Could not load books');
                    }
                    const books = await response.json();
                    displayBooks(books);}
                 catch(error){
                console.error(error);
                alert('Could not load books');
            }

});
});

document.getElementById('bookSearch').addEventListener('input', async event => {
    const search = event.target.value.toLowerCase();
    try{
        const [response1,response2,response3,response4] = await Promise.all([
            fetch(`${API}/books/${search}/`),
            fetch(`${API}/books/search/title/`,{credentials: 'include',body: JSON.stringify({title:search})}),
            fetch(`${API}/books/search/author/`,{credentials: 'include',body: JSON.stringify({author:search})}),
            fetch(`${API}/books/search/publisher/`,{credentials: 'include',body: JSON.stringify({publisher:search})})
        ]);
        if (!response1.ok || !response2.ok || !response3.ok || !response4.ok) {
            throw new Error('Request failed');
        }
          const [books1, books2, books3, books4] = await Promise.all([
            response1.json(),
            response2.json(),
            response3.json(),
            response4.json()
        ]);
        const allBooks = [...books1, ...books2, ...books3, ...books4];
        displayBooks(allBooks);
    } catch(error){
        console.error(error);
    }
});