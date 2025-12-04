import { api } from './api.js';

document.getElementById('register-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const username = document.getElementById('username').value;
    const email = document.getElementById('email').value;
    const fullName = document.getElementById('full_name').value;
    const password = document.getElementById('password').value;
    const errorEl = document.getElementById('error-message');
    const submitBtn = e.target.querySelector('button[type="submit"]');

    try {
        errorEl.classList.add('hidden');
        submitBtn.disabled = true;
        submitBtn.textContent = 'Creating Account...';

        await api.register({
            username,
            email,
            full_name: fullName || null,
            password
        });

        // Auto login after registration or redirect to login
        // Let's redirect to login for simplicity and clarity
        alert('Account created successfully! Please sign in.');
        window.location.href = 'login.html';

    } catch (error) {
        errorEl.textContent = error.message || 'Registration failed. Please try again.';
        errorEl.classList.remove('hidden');
        submitBtn.disabled = false;
        submitBtn.textContent = 'Sign Up';
    }
});
