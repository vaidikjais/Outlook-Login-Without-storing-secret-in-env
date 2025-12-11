/**
 * Frontend JavaScript for Microsoft OAuth2 Demo
 * Handles email fetching and display
 */

// Wait for DOM to be fully loaded
document.addEventListener("DOMContentLoaded", function () {
  console.log("Page loaded");

  // Get references to DOM elements
  const fetchEmailsBtn = document.getElementById("fetch-emails-btn");
  const emailsSection = document.getElementById("emails-section");
  const emailsContainer = document.getElementById("emails-container");
  const loading = document.getElementById("loading");
  const errorMessage = document.getElementById("error-message");
  const errorText = document.getElementById("error-text");

  // Only add event listener if button exists (user is logged in)
  if (fetchEmailsBtn) {
    fetchEmailsBtn.addEventListener("click", fetchEmails);
  }

  /**
   * Fetch emails from the backend and display them
   */
  async function fetchEmails() {
    try {
      // Show loading indicator
      showLoading();
      hideError();

      // Call backend API to fetch emails
      const response = await fetch("/emails", {
        method: "GET",
        credentials: "include", // Include cookies
        headers: {
          Accept: "application/json",
        },
      });

      // Hide loading indicator
      hideLoading();

      // Check if request was successful
      if (!response.ok) {
        if (response.status === 401) {
          showError("You are not logged in. Please log in again.");
          setTimeout(() => {
            window.location.href = "/auth/login";
          }, 2000);
          return;
        }

        const errorData = await response.json();
        showError(errorData.detail || "Failed to fetch emails");
        return;
      }

      // Parse JSON response
      const data = await response.json();
      const emails = data.emails || [];

      // Display emails
      displayEmails(emails);
    } catch (error) {
      hideLoading();
      console.error("Error fetching emails:", error);
      showError("Network error. Please check your connection and try again.");
    }
  }

  /**
   * Display emails in the UI
   * @param {Array} emails - Array of email objects
   */
  function displayEmails(emails) {
    // Clear previous content
    emailsContainer.innerHTML = "";

    // Show the emails section
    emailsSection.style.display = "block";

    // Check if there are any emails
    if (!emails || emails.length === 0) {
      emailsContainer.innerHTML =
        '<p class="no-emails">No emails found in your mailbox.</p>';
      return;
    }

    // Create email items
    emails.forEach((email, index) => {
      const emailItem = createEmailItem(email, index + 1);
      emailsContainer.appendChild(emailItem);
    });
  }

  /**
   * Create an email item element
   * @param {Object} email - Email object with subject, from, receivedDateTime
   * @param {number} index - Email index (1-based)
   * @returns {HTMLElement} Email item element
   */
  function createEmailItem(email, index) {
    const emailDiv = document.createElement("div");
    emailDiv.className = "email-item";

    // Format the received date/time
    const receivedDate = formatDateTime(email.receivedDateTime);

    // Build email HTML
    emailDiv.innerHTML = `
            <div class="email-header">
                <span class="email-number">#${index}</span>
                ${
                  email.hasAttachments
                    ? '<span class="email-attachment">📎</span>'
                    : ""
                }
                ${!email.isRead ? '<span class="email-unread">●</span>' : ""}
            </div>
            <div class="email-subject">${escapeHtml(email.subject)}</div>
            <div class="email-from">
                <strong>${escapeHtml(email.from.name)}</strong>
                <span class="email-address">&lt;${escapeHtml(
                  email.from.email
                )}&gt;</span>
            </div>
            <div class="email-date">${receivedDate}</div>
        `;

    return emailDiv;
  }

  /**
   * Format ISO datetime string to readable format
   * @param {string} isoString - ISO 8601 datetime string
   * @returns {string} Formatted date string
   */
  function formatDateTime(isoString) {
    if (!isoString) return "Unknown date";

    try {
      const date = new Date(isoString);

      // Check if date is today
      const today = new Date();
      const isToday = date.toDateString() === today.toDateString();

      if (isToday) {
        // Show time only for today's emails
        return (
          "Today at " +
          date.toLocaleTimeString("en-US", {
            hour: "2-digit",
            minute: "2-digit",
          })
        );
      } else {
        // Show full date and time for older emails
        return date.toLocaleString("en-US", {
          month: "short",
          day: "numeric",
          year:
            date.getFullYear() !== today.getFullYear() ? "numeric" : undefined,
          hour: "2-digit",
          minute: "2-digit",
        });
      }
    } catch (e) {
      console.error("Error formatting date:", e);
      return isoString;
    }
  }

  /**
   * Escape HTML to prevent XSS attacks
   * @param {string} text - Text to escape
   * @returns {string} Escaped text
   */
  function escapeHtml(text) {
    if (!text) return "";
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  /**
   * Show loading indicator
   */
  function showLoading() {
    if (loading) {
      loading.style.display = "flex";
    }
  }

  /**
   * Hide loading indicator
   */
  function hideLoading() {
    if (loading) {
      loading.style.display = "none";
    }
  }

  /**
   * Show error message
   * @param {string} message - Error message to display
   */
  function showError(message) {
    if (errorMessage && errorText) {
      errorText.textContent = message;
      errorMessage.style.display = "block";

      // Auto-hide after 5 seconds
      setTimeout(hideError, 5000);
    }
  }

  /**
   * Hide error message
   */
  function hideError() {
    if (errorMessage) {
      errorMessage.style.display = "none";
    }
  }
});
