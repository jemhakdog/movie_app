import { api } from './api.js';

export function renderNavbar() {
    const isAuthenticated = api.isAuthenticated();
    const nav = document.createElement('nav');
    nav.className = 'bg-gray-900 text-white p-4 fixed w-full z-50 top-0 transition-all duration-300';
    nav.innerHTML = `
        <div class="container mx-auto flex justify-between items-center">
            <a href="index.html" class="text-2xl font-bold text-red-600">StreamFlix</a>
            <div class="flex items-center space-x-6">
                <a href="index.html" class="hover:text-gray-300 transition-colors">Home</a>
                <a href="explore.html" class="hover:text-gray-300 transition-colors">Explore</a>
                <a href="search.html" class="hover:text-gray-300 transition-colors">Search</a>
                ${isAuthenticated ? `
                    <a href="library.html" class="hover:text-gray-300">My Library</a>
                    <button id="logout-btn" class="hover:text-gray-300">Logout</button>
                ` : `
                    <a href="login.html" class="hover:text-gray-300">Login</a>
                    <a href="register.html" class="bg-red-600 px-4 py-2 rounded hover:bg-red-700">Sign Up</a>
                `}
            </div>
        </div>
    `;

    document.body.prepend(nav);

    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            api.clearToken();
            window.location.href = 'login.html';
        });
    }

    // Add scroll effect
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            nav.classList.add('bg-black/90', 'backdrop-blur-sm');
            nav.classList.remove('bg-gray-900');
        } else {
            nav.classList.remove('bg-black/90', 'backdrop-blur-sm');
            nav.classList.add('bg-gray-900');
        }
    });
}

export function renderMediaCard(item) {
    const title = item.title || item.name;
    const date = item.release_date || item.first_air_date || 'N/A';
    const posterPath = item.poster_path
        ? `https://image.tmdb.org/t/p/w500${item.poster_path}`
        : 'https://via.placeholder.com/500x750?text=No+Image';

    // Determine link based on media type (assuming we know it or can infer it)
    // The API returns 'media_type' in trending, but maybe not in others.
    // We'll default to 'movie' if not present, or try to guess.
    const mediaType = item.media_type || (item.title ? 'movie' : 'tv');
    const href = `details.html?id=${item.id}&type=${mediaType}`;

    return `
        <a href="${href}" class="block group relative overflow-hidden rounded-lg transition-transform duration-300 hover:scale-105 hover:z-10">
            <img src="${posterPath}" alt="${title}" class="w-full h-auto object-cover rounded-lg" loading="lazy">
            <div class="absolute inset-0 bg-gradient-to-t from-black/90 via-black/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex flex-col justify-end p-4">
                <h3 class="text-white font-bold text-lg truncate">${title}</h3>
                <p class="text-gray-300 text-sm">${date.split('-')[0]}</p>
            </div>
        </a>
    `;
}

export function showLoading(elementId) {
    const el = document.getElementById(elementId);
    if (el) {
        el.innerHTML = '<div class="flex justify-center items-center h-40"><div class="animate-spin rounded-full h-10 w-10 border-b-2 border-red-600"></div></div>';
    }
}
