/**
 * TalentSync JavaScript functionality for the admin dashboard.
 * Handles tab filtering, report popups, and candidate actions.
 */

// Initialize when DOM is fully loaded
document.addEventListener('DOMContentLoaded', () => {
    // Setup tab functionality for filtering candidates
    setupTabs();
    // Setup popup close functionality
    setupPopupClose();
});

/**
 * Setup tab functionality to filter candidates by status.
 */
function setupTabs() {
    const tabs = document.querySelectorAll('.tabs .tab');
    const tableRows = document.querySelectorAll('#candidates-table tbody tr');

    if (!tabs.length || !tableRows.length) {
        console.warn('Tabs or table rows not found. Tab functionality disabled.');
        return;
    }

    tabs.forEach(tab => {
        tab.addEventListener('click', (e) => {
            e.preventDefault();

            // Remove active class from all tabs and add to the clicked one
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');

            const status = tab.getAttribute('data-status');

            // Filter table rows based on status
            tableRows.forEach(row => {
                const rowStatus = row.getAttribute('data-status');
                if (status === 'profiles' || rowStatus === status) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    });

    // Trigger click on the first tab to initialize
    tabs[0].click();
}

/**
 * Setup the close functionality for the report popup.
 */
function setupPopupClose() {
    const popup = document.getElementById('report-popup');
    const closeButton = document.querySelector('#report-popup .close-popup');

    if (!popup || !closeButton) {
        console.warn('Report popup or close button not found. Popup close functionality disabled.');
        return;
    }

    closeButton.addEventListener('click', () => {
        popup.style.display = 'none';
    });

    // Close popup when clicking outside the content
    popup.addEventListener('click', (e) => {
        if (e.target === popup) {
            popup.style.display = 'none';
        }
    });
}

/**
 * Show the report popup for a candidate and fetch report data.
 * @param {number} candidateId - The ID of the candidate to fetch the report for.
 */
function showReportPopup(candidateId) {
    const popup = document.getElementById('report-popup');
    const notification = document.getElementById('report-notification');
    const overallScore = document.getElementById('overall-score');
    const matchingSkills = document.getElementById('matching-skills');
    const lackingSkills = document.getElementById('lacking-skills');
    const fitReasoning = document.getElementById('fit-reasoning');
    const projectRelevance = document.getElementById('project-relevance');
    const canvas = document.getElementById('radar-chart');
    let radarChart = null;

    if (!popup || !notification || !canvas) {
        console.error('Required popup elements not found.');
        return;
    }

    // Show popup and reset previous content
    popup.style.display = 'block';
    notification.style.display = 'none';
    notification.className = 'notification'; // Reset classes
    overallScore.textContent = 'Loading...';
    matchingSkills.textContent = '';
    lackingSkills.textContent = '';
    fitReasoning.textContent = '';
    projectRelevance.textContent = '';

    // Destroy existing chart if it exists
    if (Chart.getChart(canvas)) {
        Chart.getChart(canvas).destroy();
    }

    // Fetch report data
    fetch(`/admin/report/${candidateId}`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            throw new Error(data.error + (data.details ? `: ${data.details}` : ''));
        }

        // Populate report details
        overallScore.textContent = `${data.score}%`;
        matchingSkills.textContent = data.matching_skills.join(', ') || 'None';
        lackingSkills.textContent = data.lacking_skills.join(', ') || 'None';
        fitReasoning.textContent = data.fit_reasoning;
        projectRelevance.textContent = data.project_relevance;

        // Display cache notification if applicable
        if (data.cached) {
            notification.textContent = 'This report was loaded from cache.';
            notification.classList.add('info');
            notification.style.display = 'block';
        }

        // Render radar chart
        radarChart = new Chart(canvas, {
            type: 'radar',
            data: {
                labels: data.radar_data.labels,
                datasets: [{
                    label: 'Skill Match Percentage',
                    data: data.radar_data.percentages,
                    backgroundColor: 'rgba(52, 152, 219, 0.2)',
                    borderColor: '#3498db',
                    borderWidth: 2,
                    pointBackgroundColor: '#3498db',
                    pointBorderColor: '#fff',
                    pointHoverBackgroundColor: '#fff',
                    pointHoverBorderColor: '#3498db'
                }]
            },
            options: {
                scales: {
                    r: {
                        beginAtZero: true,
                        min: 0,
                        max: 100,
                        ticks: {
                            stepSize: 20,
                            callback: value => `${value}%`
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    }
                }
            }
        });
    })
    .catch(error => {
        console.error('Error fetching report:', error);
        notification.textContent = `Failed to load report: ${error.message}`;
        notification.classList.add('error');
        notification.style.display = 'block';
        overallScore.textContent = 'N/A';
    });
}

/**
 * Handle candidate actions (shortlist, hold, reject) and update the table.
 * @param {number} candidateId - The ID of the candidate to perform the action on.
 * @param {string} action - The action to perform (accept, hold, reject).
 */
function handleAction(candidateId, action) {
    if (!action) {
        return; // No action selected
    }

    const row = document.querySelector(`#candidates-table tbody tr[data-id="${candidateId}"]`);
    const notification = document.createElement('div');
    notification.className = 'notification';
    document.querySelector('.main-content').prepend(notification);

    fetch(`/admin/action/${candidateId}/${action}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            throw new Error(data.error + (data.details ? `: ${data.details}` : ''));
        }

        // Update row status
        let newStatus = 'profiles';
        if (action === 'accept') {
            newStatus = 'shortlisted';
        } else if (action === 'hold') {
            newStatus = 'withheld';
        } else if (action === 'reject') {
            newStatus = 'rejected';
        }

        const currentTab = document.querySelector('.tabs .tab.active');
        const currentStatus = currentTab.getAttribute('data-status');

        // Update row's data-status attribute
        row.setAttribute('data-status', newStatus);

        // Hide row if it doesn't match the current tab
        if (currentStatus !== 'profiles' && currentStatus !== newStatus) {
            row.style.display = 'none';
        }

        // Show success notification
        notification.textContent = data.message;
        notification.classList.add('success');
        setTimeout(() => notification.remove(), 3000);
    })
    .catch(error => {
        console.error('Error performing action:', error);
        notification.textContent = `Failed to perform action: ${error.message}`;
        notification.classList.add('error');
        setTimeout(() => notification.remove(), 3000);
    });
    



}