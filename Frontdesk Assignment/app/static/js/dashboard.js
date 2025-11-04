/**
 * Frontend functionality for the Salon AI Assistant Dashboard
 */

class DashboardUI {
    constructor() {
        this.setupEventListeners();
        this.startPolling();
    }

    setupEventListeners() {
        // Handle request responses
        document.querySelectorAll('.respond-form').forEach(form => {
            form.addEventListener('submit', this.handleResponse.bind(this));
        });

        // Handle request filters
        document.getElementById('status-filter')?.addEventListener('change', this.filterRequests.bind(this));
        document.getElementById('priority-filter')?.addEventListener('change', this.filterRequests.bind(this));
    }

    startPolling() {
        // Poll for updates every 30 seconds
        setInterval(this.updateDashboard.bind(this), 30000);
    }

    async updateDashboard() {
        try {
            const response = await fetch('/api/v1/analytics');
            const data = await response.json();
            
            // Update statistics
            this.updateStats(data);
            
            // Update request list
            await this.refreshRequests();
            
        } catch (error) {
            console.error('Error updating dashboard:', error);
        }
    }

    updateStats(data) {
        // Update dashboard statistics
        document.getElementById('activeRequestsCount').textContent = data.total_requests || 0;
        document.getElementById('responseRate').textContent = `${Math.round(data.resolution_rate)}%`;
        document.getElementById('avgResponseTime').textContent = 
            `${Math.round(data.avg_response_time / 60)}m`;
        document.getElementById('kbEntries').textContent = data.kb_entries || 0;
    }

    async refreshRequests() {
        try {
            const response = await fetch('/api/v1/requests');
            const data = await response.json();
            
            const requestsList = document.getElementById('requests-list');
            if (!requestsList) return;

            requestsList.innerHTML = data.requests.map(request => this.createRequestHtml(request)).join('');
        } catch (error) {
            console.error('Error refreshing requests:', error);
        }
    }

    createRequestHtml(request) {
        return `
            <div class="card request-card mb-3" data-id="${request.id}">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start">
                        <h5 class="card-title">
                            <span class="priority-indicator">
                                ${'⭐'.repeat(request.priority)}
                            </span>
                            Request #${request.id}
                        </h5>
                        <span class="status-badge status-${request.status.toLowerCase()}">
                            ${request.status}
                        </span>
                    </div>
                    <p class="card-text">${request.question}</p>
                    <div class="d-flex justify-content-between align-items-center">
                        <small class="text-muted">
                            From: ${request.customer_phone}
                        </small>
                        <small class="text-muted">
                            ${this.formatDate(request.created_at)}
                        </small>
                    </div>
                </div>
            </div>
        `;
    }

    formatDate(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleString();
    }

    async handleResponse(event) {
        event.preventDefault();
        const form = event.target;
        const requestId = form.dataset.requestId;
        const answer = form.querySelector('textarea').value;

        try {
            const response = await fetch(`/api/v1/requests/${requestId}/respond`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ answer }),
            });

            if (response.ok) {
                await this.refreshRequests();
                form.reset();
            } else {
                throw new Error('Failed to submit response');
            }
        } catch (error) {
            console.error('Error submitting response:', error);
            alert('Failed to submit response. Please try again.');
        }
    }

    async filterRequests() {
        const status = document.getElementById('status-filter').value;
        const priority = document.getElementById('priority-filter').value;
        
        try {
            const params = new URLSearchParams();
            if (status) params.append('status', status);
            if (priority) params.append('priority', priority);
            
            const response = await fetch(`/api/v1/requests?${params}`);
            const data = await response.json();
            
            const requestsList = document.getElementById('requests-list');
            requestsList.innerHTML = data.requests.map(request => 
                this.createRequestHtml(request)).join('');
        } catch (error) {
            console.error('Error filtering requests:', error);
        }
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new DashboardUI();
});