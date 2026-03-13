// Authentication related functions

/**
 * Handles user logout
 * Redirects to the logout route which will clear the session
 * and redirect to the login page
 */
function logout() {
    // Show a confirmation dialog before logging out
    if (confirm('Are you sure you want to logout?')) {
        // Redirect to the logout route
        window.location.href = '/logout';
    }
    // If user cancels, do nothing
    return false;
}

// Make the function globally available
window.logout = logout;
