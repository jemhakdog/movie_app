const API_BASE_URL = 'http://localhost:8001';

class ApiClient {
    constructor() {
        this.token = localStorage.getItem('access_token');
    }

    setToken(token) {
        this.token = token;
        localStorage.setItem('access_token', token);
    }

    clearToken() {
        this.token = null;
        localStorage.removeItem('access_token');
    }

    isAuthenticated() {
        return !!this.token;
    }

    async request(endpoint, options = {}) {
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers,
        };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        const config = {
            ...options,
            headers,
        };

        try {
            const response = await fetch(`${API_BASE_URL}${endpoint}`, config);

            if (response.status === 401) {
                this.clearToken();
                window.location.href = '/login.html';
                throw new Error('Unauthorized');
            }

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.detail || 'API request failed');
            }

            // Return null for 204 No Content
            if (response.status === 204) {
                return null;
            }

            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // Auth
    async login(username, password) {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);

        const response = await this.request('/api/v1/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData,
        });
        this.setToken(response.access_token);
        return response;
    }

    async register(userData) {
        return await this.request('/api/v1/auth/register', {
            method: 'POST',
            body: JSON.stringify(userData),
        });
    }

    async getMe() {
        return await this.request('/api/v1/auth/me');
    }

    // Content
    async getTrending(mediaType = 'all', timeWindow = 'day') {
        return await this.request(`/api/v1/content/discovery/trending?media_type=${mediaType}&time_window=${timeWindow}`);
    }

    async getPopularMovies() {
        return await this.request('/api/v1/content/discovery/movies/popular');
    }

    async getTopRatedMovies() {
        return await this.request('/api/v1/content/discovery/movies/top-rated');
    }

    async getPopularTV() {
        return await this.request('/api/v1/content/discovery/tv/popular');
    }

    async exploreContent(filters) {
        const params = new URLSearchParams();

        params.append('media_type', filters.mediaType || 'all');
        params.append('page', filters.page || 1);
        params.append('sort_by', filters.sortBy || 'popularity.desc');

        if (filters.genreId) params.append('genre_id', filters.genreId);
        if (filters.year) params.append('year', filters.year);
        if (filters.language) params.append('language', filters.language);
        if (filters.voteAverageGte !== undefined && filters.voteAverageGte !== null) params.append('vote_average_gte', filters.voteAverageGte);
        if (filters.voteAverageLte !== undefined && filters.voteAverageLte !== null) params.append('vote_average_lte', filters.voteAverageLte);
        if (filters.voteCountGte !== undefined && filters.voteCountGte !== null) params.append('vote_count_gte', filters.voteCountGte);

        return await this.request(`/api/v1/content/discovery/explore?${params.toString()}`);
    }

    // Media Details
    async getMovieDetails(movieId) {
        return await this.request(`/api/v1/media/movies/${movieId}`);
    }

    async getTVDetails(tvId) {
        return await this.request(`/api/v1/media/tv/${tvId}`);
    }

    async getAllSeasonsAndEpisodes(tvId) {
        return await this.request(`/api/v1/media/tv/${tvId}/all-seasons`);
    }

    async getMovieSimilar(movieId) {
        return await this.request(`/api/v1/media/movies/${movieId}/similar`);
    }

    async getMovieCredits(movieId) {
        return await this.request(`/api/v1/media/movies/${movieId}/credits`);
    }

    // Search
    async search(query) {
        return await this.request(`/api/v1/search/?query=${encodeURIComponent(query)}`);
    }

    // Library
    async getWatchlist() {
        return await this.request('/api/v1/library/watchlist');
    }

    async addToWatchlist(item) {
        return await this.request('/api/v1/library/watchlist', {
            method: 'POST',
            body: JSON.stringify(item),
        });
    }

    async removeFromWatchlist(itemId) {
        return await this.request(`/api/v1/library/watchlist/${itemId}`, {
            method: 'DELETE',
        });
    }
}

export const api = new ApiClient();
