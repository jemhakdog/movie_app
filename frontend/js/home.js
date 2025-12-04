import { api } from './api.js';
import { renderNavbar, renderMediaCard, showLoading } from './main.js';

document.addEventListener('DOMContentLoaded', async () => {
    renderNavbar();

    // Show loading states
    showLoading('trending-container');
    showLoading('popular-movies-container');
    showLoading('top-rated-container');

    try {
        // Fetch data in parallel
        const [trending, popular, topRated] = await Promise.all([
            api.getTrending(),
            api.getPopularMovies(),
            api.getTopRatedMovies()
        ]);

        // Render Hero Section (using the first trending item)
        if (trending.results && trending.results.length > 0) {
            const heroItem = trending.results[0];
            const heroBg = `https://image.tmdb.org/t/p/original${heroItem.backdrop_path}`;
            const heroTitle = heroItem.title || heroItem.name;
            const heroOverview = heroItem.overview;

            const heroEl = document.getElementById('hero');
            heroEl.style.backgroundImage = `url('${heroBg}')`;

            const heroContentEl = document.getElementById('hero-content');
            heroContentEl.innerHTML = `
                <h1 class="text-5xl font-extrabold text-white mb-4 drop-shadow-lg">${heroTitle}</h1>
                <p class="text-lg text-gray-200 mb-8 line-clamp-3 drop-shadow-md">${heroOverview}</p>
                <a href="details.html?id=${heroItem.id}&type=${heroItem.media_type}" class="bg-red-600 text-white px-8 py-3 rounded-full font-bold hover:bg-red-700 transition-colors shadow-lg flex items-center w-fit">
                    <svg class="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20"><path d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z"/></svg>
                    Watch Now
                </a>
            `;
        }

        // Render Sections
        renderSection('trending-container', trending.results);
        renderSection('popular-movies-container', popular.results);
        renderSection('top-rated-container', topRated.results);

    } catch (error) {
        console.error('Failed to load home content:', error);
    }
});

function renderSection(containerId, items) {
    const container = document.getElementById(containerId);
    if (!container) return;

    if (!items || items.length === 0) {
        container.innerHTML = '<p class="text-gray-500">No content available.</p>';
        return;
    }

    container.innerHTML = items.map(item => renderMediaCard(item)).join('');
}
