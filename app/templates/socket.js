const socket = io({
    transports: ['websocket'],
    auth: {
        token: localStorage.getItem('access_token')
    }
});

socket.on('connect', () => {
    console.log('✅ WebSocket connected');
});

socket.on('connected', (data) => {
    console.log('Connected as:', data);
});

socket.on('new_request', (data) => {
    console.log('📋 New request:', data);
    showToast(data.message, 'info');
    playNotificationSound();
});

socket.on('ml_status_update', (data) => {
    console.log('🤖 ML status:', data);
    updateMLProgress(data.progress);
});

socket.on('error', (data) => {
    console.error('Socket error:', data);
});

function showToast(message, type = 'success') {
    const toastContainer = document.querySelector('.toast-container');
    const toastId = 'toast-' + Date.now();
    const bgClass = type === 'success' ? 'bg-success' : (type === 'error' ? 'bg-danger' : 'bg-info');
    
    const toastHtml = `
        <div id="${toastId}" class="toast align-items-center text-white ${bgClass} border-0 mb-2" role="alert">
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, { delay: 3000 });
    toast.show();
}

function updateMLProgress(progress) {
    const progressBar = document.querySelector('.ml-progress-bar');
    if (progressBar) {
        progressBar.style.width = `${progress}%`;
        progressBar.setAttribute('aria-valuenow', progress);
    }
}

function playNotificationSound() {
    const audio = new Audio('/static/notification.mp3');
    audio.play();
}