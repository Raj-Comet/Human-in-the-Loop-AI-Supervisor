// Initialize Bootstrap modal
const responseModal = new bootstrap.Modal(document.getElementById('responseModal'));

// Refresh data every 30 seconds
setInterval(loadData, 30000);

// Load initial data
document.addEventListener('DOMContentLoaded', loadData);

// Handle call simulation
document.getElementById('callForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const phone = document.getElementById('customerPhone').value;
    const question = document.getElementById('question').value;
    
    try {
        const response = await fetch('/api/call', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `customer_phone=${encodeURIComponent(phone)}&question=${encodeURIComponent(question)}`
        });
        
        const result = await response.json();
        alert(result.response);
        loadData();
        
        // Clear form
        e.target.reset();
    } catch (error) {
        console.error('Error:', error);
        alert('Error processing call');
    }
});

// Handle supervisor response
document.getElementById('responseForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const requestId = document.getElementById('requestId').value;
    const answer = document.getElementById('answer').value;
    
    try {
        const response = await fetch('/api/resolve', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `request_id=${requestId}&answer=${encodeURIComponent(answer)}`
        });
        
        const result = await response.json();
        if (result.status === 'success') {
            responseModal.hide();
            loadData();
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error submitting response');
    }
});

// Load help requests and knowledge base
async function loadData() {
    await loadHelpRequests();
    await loadKnowledgeBase();
}

async function loadHelpRequests() {
    try {
        const response = await fetch('/api/requests');
        const requests = await response.json();
        
        const container = document.getElementById('helpRequests');
        container.innerHTML = `
            <table class="table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Phone</th>
                        <th>Question</th>
                        <th>Status</th>
                        <th>Created</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>
                    ${requests.map(request => `
                        <tr>
                            <td>${request.id}</td>
                            <td>${request.customer_phone}</td>
                            <td>${request.question}</td>
                            <td class="status-${request.status}">${request.status}</td>
                            <td>${new Date(request.created_at).toLocaleString()}</td>
                            <td>
                                ${request.status === 'pending' ? 
                                    `<button class="btn btn-sm btn-primary" onclick="showResponseModal(${request.id})">
                                        Respond
                                    </button>` : 
                                    request.supervisor_response || ''}
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (error) {
        console.error('Error loading requests:', error);
    }
}

async function loadKnowledgeBase() {
    try {
        const response = await fetch('/api/knowledge');
        const knowledge = await response.json();
        
        const container = document.getElementById('knowledgeBase');
        container.innerHTML = `
            <table class="table">
                <thead>
                    <tr>
                        <th>Question</th>
                        <th>Answer</th>
                        <th>Last Updated</th>
                    </tr>
                </thead>
                <tbody>
                    ${knowledge.map(item => `
                        <tr>
                            <td>${item.question}</td>
                            <td>${item.answer}</td>
                            <td>${new Date(item.updated_at).toLocaleString()}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (error) {
        console.error('Error loading knowledge base:', error);
    }
}

function showResponseModal(requestId) {
    document.getElementById('requestId').value = requestId;
    document.getElementById('answer').value = '';
    responseModal.show();
}