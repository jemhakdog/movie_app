import { api } from './api.js';
import { renderNavbar, renderMediaCard } from './main.js';

let currentMediaId = null;
let currentMediaType = null;
let allSeasonsData = null;

document.addEventListener('DOMContentLoaded', async () => {
    renderNavbar();

    const urlParams = new URLSearchParams(window.location.search);
    const id = urlParams.get('id');
    const type = urlParams.get('type') || 'movie';

    if (!id) {
        window.location.href = 'index.html';
        return;
    }

    currentMediaId = id;
    currentMediaType = type;

    try {
        const response = type === 'movie'
            ? await api.getMovieDetails(id)
            : await api.getTVDetails(id);

        // Handle the nested structure where movie details are in the "details" key
        const details = type === 'movie' && response.details ? response.details : response;
        // For movie type, we also need to add cast and similar data in the expected format
        if (type === 'movie' && response.details) {
            details.credits = { cast: response.cast || [] };
            details.similar = { results: response.similar_movies || [] };
        }

        renderDetails(details, type, id);
    } catch (error) {
        console.error('Error fetching details:', error);
        document.getElementById('details-container').innerHTML = `
            <div class="text-center w-full py-20">
                <h2 class="text-2xl font-bold text-red-500 mb-4">Error Loading Content</h2>
                <p class="text-gray-400">${error.message}</p>
                <a href="index.html" class="inline-block mt-6 bg-gray-800 px-6 py-2 rounded hover:bg-gray-700">Go Home</a>
            </div>
        `;
    }
});

function renderDetails(data, type, id) {
    const container = document.getElementById('details-container');
    const backdrop = document.getElementById('backdrop');

    // Set Backdrop
    if (data.backdrop_path) {
        backdrop.style.backgroundImage = `url('https://image.tmdb.org/t/p/original${data.backdrop_path}')`;
    }

    const title = data.title || data.name;
    const releaseDate = data.release_date || data.first_air_date;
    const runtime = data.runtime ? `${Math.floor(data.runtime / 60)}h ${data.runtime % 60}m` : (data.episode_run_time ? `${data.episode_run_time[0]}m` : 'N/A');
    const posterPath = data.poster_path
        ? `https://image.tmdb.org/t/p/w500${data.poster_path}`
        : 'https://via.placeholder.com/500x750?text=No+Image';
    const genres = data.genres ? data.genres.map(g => g.name).join(', ') : '';
    const rating = data.vote_average ? data.vote_average.toFixed(1) : 'N/A';

    container.innerHTML = `
        <div class="w-full md:w-1/3 lg:w-1/4 flex-shrink-0">
            <img src="${posterPath}" alt="${title}" class="w-full rounded-lg shadow-2xl border border-gray-800">
        </div>
        <div class="flex-grow pt-4 md:pt-0">
            <h1 class="text-4xl md:text-5xl font-bold mb-2 text-white">${title}</h1>
            
            <div class="flex flex-wrap items-center gap-4 text-sm text-gray-300 mb-6">
                ${releaseDate ? `<span>${releaseDate.split('-')[0]}</span>` : ''}
                <span class="w-1 h-1 bg-gray-500 rounded-full"></span>
                <span>${runtime}</span>
                <span class="w-1 h-1 bg-gray-500 rounded-full"></span>
                <span class="flex items-center text-yellow-400">
                    <svg class="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/></svg>
                    ${rating}
                </span>
            </div>

            <div class="flex flex-wrap gap-2 mb-6">
                ${data.genres ? data.genres.map(g => `<span class="px-3 py-1 bg-gray-800 rounded-full text-xs text-gray-300">${g.name}</span>`).join('') : ''}
            </div>

            <p class="text-lg text-gray-300 leading-relaxed mb-8 max-w-3xl">${data.overview}</p>

            <div class="flex gap-4">
                <button id="play-btn" class="px-6 py-3 bg-red-600 hover:bg-red-700 text-white rounded font-semibold flex items-center transition">
                    <svg class="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20"><path d="M6.3 2.841A1.5 1.5 0 004 4.11V15.89a1.5 1.5 0 002.3 1.269l9.344-5.89a1.5 1.5 0 000-2.538L6.3 2.84z"/></svg>
                    Play
                </button>
                <button id="add-watchlist-btn" class="px-6 py-3 bg-gray-800 hover:bg-gray-700 text-white rounded font-semibold flex items-center transition">
                    <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path></svg>
                    Add to Watchlist
                </button>
            </div>
        </div>
    `;

    // Setup Play Button
    const playBtn = document.getElementById('play-btn');
    playBtn.addEventListener('click', async () => {
        if (type === 'movie') {
            openMoviePlayer(id);
        } else {
            await openTVPlayer(id);
        }
    });

    // Setup Watchlist Button
    const watchlistBtn = document.getElementById('add-watchlist-btn');
    watchlistBtn.addEventListener('click', async () => {
        if (!api.isAuthenticated()) {
            window.location.href = 'login.html';
            return;
        }

        try {
            watchlistBtn.disabled = true;
            await api.addToWatchlist({
                media_id: data.id,
                media_type: type,
                title: title,
                poster_path: data.poster_path,
                overview: data.overview,
                release_date: releaseDate
            });
            watchlistBtn.innerHTML = `
                <svg class="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"></path></svg>
                Added to Watchlist
            `;
            watchlistBtn.classList.remove('bg-gray-800', 'hover:bg-gray-700');
            watchlistBtn.classList.add('bg-green-600', 'hover:bg-green-700');
        } catch (error) {
            console.error('Failed to add to watchlist', error);
            alert('Failed to add to watchlist. It might already be there.');
            watchlistBtn.disabled = false;
        }
    });

    // Render Cast
    if (data.credits && data.credits.cast && data.credits.cast.length > 0) {
        const castSection = document.getElementById('cast-section');
        const castContainer = document.getElementById('cast-container');
        castSection.classList.remove('hidden');

        castContainer.innerHTML = data.credits.cast.slice(0, 12).map(person => `
            <div class="bg-gray-900 rounded-lg overflow-hidden">
                <img src="${person.profile_path ? 'https://image.tmdb.org/t/p/w185' + person.profile_path : 'https://via.placeholder.com/185x278?text=No+Image'}" 
                     alt="${person.name}" class="w-full h-48 object-cover">
                <div class="p-3">
                    <h3 class="font-bold text-sm truncate">${person.name}</h3>
                    <p class="text-xs text-gray-400 truncate">${person.character}</p>
                </div>
            </div>
        `).join('');
    }

    // Render Similar
    const similar = data.similar || data.recommendations;
    if (similar && similar.results && similar.results.length > 0) {
        const similarSection = document.getElementById('similar-section');
        const similarContainer = document.getElementById('similar-container');
        similarSection.classList.remove('hidden');

        similarContainer.innerHTML = similar.results.slice(0, 10).map(item => renderMediaCard(item)).join('');
    }
}

function openMoviePlayer(movieId) {
    const modal = document.getElementById('video-modal');
    const player = document.getElementById('video-player');
    const episodeSelector = document.getElementById('episode-selector');

    // Hide episode selector for movies
    episodeSelector.classList.add('hidden');

    // Set iframe source to Vidking movie embed
    player.src = `https://www.vidking.net/embed/movie/${movieId}`;

    // Show modal
    modal.classList.remove('hidden');
}

async function openTVPlayer(tvId) {
    const modal = document.getElementById('video-modal');
    const episodeSelector = document.getElementById('episode-selector');

    // Show episode selector for TV shows
    episodeSelector.classList.remove('hidden');

    try {
        // Fetch all seasons and episodes
        const data = await api.getAllSeasonsAndEpisodes(tvId);
        allSeasonsData = data;

        // Populate season selector
        const seasonSelect = document.getElementById('season-select');
        seasonSelect.innerHTML = data.seasons.map(season =>
            `<option value="${season.season_number}">${season.name}</option>`
        ).join('');

        // Render episodes for first season
        renderEpisodes(0);

        // Add season change listener
        seasonSelect.addEventListener('change', (e) => {
            const selectedSeasonIndex = data.seasons.findIndex(s => s.season_number == e.target.value);
            renderEpisodes(selectedSeasonIndex);
        });

        // Show modal
        modal.classList.remove('hidden');
    } catch (error) {
        console.error('Error loading TV show data:', error);
        alert('Failed to load seasons and episodes');
    }
}

function renderEpisodes(seasonIndex) {
    const episodeList = document.getElementById('episode-list');
    const season = allSeasonsData.seasons[seasonIndex];

    episodeList.innerHTML = season.episodes.map(episode => `
        <button class="episode-btn px-4 py-2 bg-gray-800 hover:bg-red-600 text-white rounded transition" 
                data-season="${season.season_number}" 
                data-episode="${episode.episode_number}">
            E${episode.episode_number}
        </button>
    `).join('');

    // Add click listeners to episode buttons
    document.querySelectorAll('.episode-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const seasonNum = e.target.dataset.season;
            const episodeNum = e.target.dataset.episode;
            playEpisode(seasonNum, episodeNum);
        });
    });
}

function playEpisode(seasonNum, episodeNum) {
    const player = document.getElementById('video-player');
    player.src = `https://www.vidking.net/embed/tv/${currentMediaId}/${seasonNum}/${episodeNum}`;
}

// Setup close modal button
document.addEventListener('DOMContentLoaded', () => {
    const closeBtn = document.getElementById('close-modal');
    const modal = document.getElementById('video-modal');
    const player = document.getElementById('video-player');

    closeBtn.addEventListener('click', () => {
        modal.classList.add('hidden');
        player.src = ''; // Stop playback
    });
});
