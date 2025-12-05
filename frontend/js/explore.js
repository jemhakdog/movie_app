import { api } from './api.js';
import { renderNavbar, renderMediaCard, showLoading } from './main.js';

document.addEventListener('DOMContentLoaded', async () => {
    renderNavbar();

    // Load initial genres
    await loadGenres();

    // Set up filter change event listeners
    setupFilterListeners();

    // Load initial content
    await loadExploreContent();
});

async function loadGenres() {
    try {
        // Get movie genres
        const movieGenresResponse = await api.request('/api/v1/content/discovery/genres?media_type=movie');
        const movieGenres = movieGenresResponse.genres || [];

        // Get TV genres
        const tvGenresResponse = await api.request('/api/v1/content/discovery/genres?media_type=tv');
        const tvGenres = tvGenresResponse.genres || [];

        // Combine genres, removing duplicates
        const allGenres = [...new Map([...movieGenres, ...tvGenres].map(item => [item.id, item])).values()];
        const genreSelect = document.getElementById('genre');

        // Add genres to the select element
        allGenres.forEach(genre => {
            const option = document.createElement('option');
            option.value = genre.id;
            option.textContent = genre.name;
            genreSelect.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading genres:', error);
    }
}

function setupFilterListeners() {
    document.getElementById('apply-filters').addEventListener('click', async () => {
        await loadExploreContent();
    });

    // Listen for Enter key in year input
    document.getElementById('year').addEventListener('keypress', async (e) => {
        if (e.key === 'Enter') {
            await loadExploreContent();
        }
    });

    // Listen for Enter key in rating inputs
    document.getElementById('min-rating').addEventListener('keypress', async (e) => {
        if (e.key === 'Enter') {
            await loadExploreContent();
        }
    });

    document.getElementById('max-rating').addEventListener('keypress', async (e) => {
        if (e.key === 'Enter') {
            await loadExploreContent();
        }
    });

    document.getElementById('min-votes').addEventListener('keypress', async (e) => {
        if (e.key === 'Enter') {
            await loadExploreContent();
        }
    });

    // Apply filters when media type changes
    document.getElementById('media-type').addEventListener('change', async () => {
        // Update genre list based on media type
        await updateGenreList();
        await loadExploreContent();
    });
}

async function updateGenreList() {
    try {
        const mediaType = document.getElementById('media-type').value;
        const genreResponse = await api.request(`/api/v1/content/discovery/genres?media_type=${mediaType}`);
        const genres = genreResponse.genres || [];
        const genreSelect = document.getElementById('genre');

        // Clear existing options except the first one
        while (genreSelect.children.length > 1) {
            genreSelect.removeChild(genreSelect.lastChild);
        }

        // Add genres to the select element
        genres.forEach(genre => {
            const option = document.createElement('option');
            option.value = genre.id;
            option.textContent = genre.name;
            genreSelect.appendChild(option);
        });
    } catch (error) {
        console.error('Error updating genre list:', error);
    }
}

async function loadExploreContent(page = 1) {
    const mediaType = document.getElementById('media-type').value;
    const genreId = document.getElementById('genre').value;
    const year = document.getElementById('year').value;
    const sortBy = document.getElementById('sort-by').value;
    const minRating = document.getElementById('min-rating').value;
    const maxRating = document.getElementById('max-rating').value;
    const minVotes = document.getElementById('min-votes').value;

    // Show loading
    showLoading('results-container');

    try {
        const filters = {
            mediaType,
            genreId: genreId || undefined,
            year: year || undefined,
            sortBy,
            page,
            voteAverageGte: minRating ? parseFloat(minRating) : undefined,
            voteAverageLte: maxRating ? parseFloat(maxRating) : undefined,
            voteCountGte: minVotes ? parseInt(minVotes) : undefined
        };

        const response = await api.exploreContent(filters);
        renderResults(response.results || []);
        updateResultsCount(response.total_results);
        renderPagination(response.page, response.total_pages);
    } catch (error) {
        console.error('Error loading explore content:', error);
        document.getElementById('results-container').innerHTML =
            '<p class="text-gray-500 text-center py-10">Failed to load content. Please try again later.</p>';
    }
}

function renderResults(results) {
    const container = document.getElementById('results-container');
    
    if (!results || results.length === 0) {
        container.innerHTML = '<p class="text-gray-500 text-center py-10">No content found matching your filters.</p>';
        return;
    }

    container.innerHTML = results.map(item => renderMediaCard(item)).join('');
}

function updateResultsCount(total) {
    const countElement = document.getElementById('results-count');
    if (countElement) {
        countElement.textContent = `${total} result${total !== 1 ? 's' : ''}`;
    }
}

function renderPagination(currentPage, totalPages) {
    const paginationElement = document.getElementById('pagination');
    
    if (totalPages <= 1) {
        paginationElement.innerHTML = '';
        return;
    }
    
    let paginationHtml = '';
    
    // Previous button
    if (currentPage > 1) {
        paginationHtml += `<button class="filter-button" data-page="${currentPage - 1}">Previous</button>`;
    }
    
    // First page
    if (currentPage > 3) {
        paginationHtml += `<button class="filter-button" data-page="1">1</button>`;
        if (currentPage > 4) {
            paginationHtml += `<span class="px-4 py-2 text-gray-500">...</span>`;
        }
    }
    
    // Pages around current page
    for (let i = Math.max(1, currentPage - 2); i <= Math.min(totalPages, currentPage + 2); i++) {
        if (i === currentPage) {
            paginationHtml += `<button class="filter-button active" data-page="${i}">${i}</button>`;
        } else {
            paginationHtml += `<button class="filter-button" data-page="${i}">${i}</button>`;
        }
    }
    
    // Last page
    if (currentPage < totalPages - 2) {
        if (currentPage < totalPages - 3) {
            paginationHtml += `<span class="px-4 py-2 text-gray-500">...</span>`;
        }
        paginationHtml += `<button class="filter-button" data-page="${totalPages}">${totalPages}</button>`;
    }
    
    // Next button
    if (currentPage < totalPages) {
        paginationHtml += `<button class="filter-button" data-page="${currentPage + 1}">Next</button>`;
    }
    
    paginationElement.innerHTML = paginationHtml;
    
    // Add event listeners to pagination buttons
    document.querySelectorAll('#pagination button').forEach(button => {
        button.addEventListener('click', async () => {
            const page = parseInt(button.getAttribute('data-page'));
            await loadExploreContent(page);
        });
    });
}