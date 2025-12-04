import { api } from './api.js';
import { renderNavbar, renderMediaCard, showLoading } from './main.js';

document.addEventListener('DOMContentLoaded', () => {
    renderNavbar();

    const form = document.getElementById('search-form');
    const input = document.getElementById('search-input');
    const container = document.getElementById('results-container');
    const noResults = document.getElementById('no-results');

    // Check for query param
    const urlParams = new URLSearchParams(window.location.search);
    const query = urlParams.get('q');
    if (query) {
        input.value = query;
        performSearch(query);
    }

    form.addEventListener('submit', (e) => {
        e.preventDefault();
        const searchTerm = input.value.trim();
        if (searchTerm) {
            // Update URL without reloading
            const newUrl = `${window.location.pathname}?q=${encodeURIComponent(searchTerm)}`;
            window.history.pushState({ path: newUrl }, '', newUrl);
            performSearch(searchTerm);
        }
    });

    async function performSearch(query) {
        showLoading('results-container');
        noResults.classList.add('hidden');

        try {
            const data = await api.search(query);

            if (data.results && data.results.length > 0) {
                // Filter out people, only show movie and tv
                const filtered = data.results.filter(item => item.media_type === 'movie' || item.media_type === 'tv');

                if (filtered.length === 0) {
                    container.innerHTML = '';
                    noResults.classList.remove('hidden');
                } else {
                    container.innerHTML = filtered.map(item => renderMediaCard(item)).join('');
                }
            } else {
                container.innerHTML = '';
                noResults.classList.remove('hidden');
            }
        } catch (error) {
            console.error('Search failed:', error);
            container.innerHTML = '<p class="text-red-500 text-center col-span-full">Search failed. Please try again.</p>';
        }
    }
});
