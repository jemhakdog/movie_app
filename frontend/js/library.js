import { api } from './api.js';
import { renderNavbar, renderMediaCard, showLoading } from './main.js';

document.addEventListener('DOMContentLoaded', async () => {
    renderNavbar();

    if (!api.isAuthenticated()) {
        window.location.href = 'login.html';
        return;
    }

    const container = document.getElementById('library-container');
    const emptyState = document.getElementById('empty-state');

    showLoading('library-container');

    try {
        const watchlist = await api.getWatchlist();

        if (watchlist && watchlist.length > 0) {
            container.innerHTML = watchlist.map(item => {
                // Watchlist items might have slightly different structure or need mapping
                // The renderMediaCard expects { title, poster_path, release_date, id, media_type }
                // Watchlist items from API (WatchlistItemRead) have these fields directly.
                return renderMediaCard(item);
            }).join('');
        } else {
            container.innerHTML = '';
            emptyState.classList.remove('hidden');
        }
    } catch (error) {
        console.error('Failed to load watchlist:', error);
        container.innerHTML = '<p class="text-red-500 text-center col-span-full">Failed to load library.</p>';
    }
});
