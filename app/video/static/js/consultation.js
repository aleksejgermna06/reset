(function () {
    const ROOM_ID = window.VIDEO_ROOM_ID;
    const API_BASE = '/api/v1/video';

    let IS_EXPERT = false;
    let FORCED_EXPERT = false;

    let screenStream = null;
    let isScreenSharing = false;

    const savedExpertMode = localStorage.getItem('expert_mode');
    if (savedExpertMode === 'true') {
        IS_EXPERT = true;
        FORCED_EXPERT = true;
        console.log('🔧 Загружен режим эксперта из localStorage');
    } else {
        IS_EXPERT = window.VIDEO_IS_EXPERT === true ||
                    window.VIDEO_IS_EXPERT === 'true' ||
                    window.VIDEO_IS_EXPERT === 1 ||
                    window.VIDEO_IS_EXPERT === '1';
    }

    console.log('🎭 IS_EXPERT:', IS_EXPERT, 'FORCED:', FORCED_EXPERT);

    const els = {
        status: document.getElementById('connectionStatus'),
        mainVideo: document.getElementById('mainVideo'),
        pipVideo: document.getElementById('pipVideo'),
        arCanvas: document.getElementById('arCanvas'),
        waiting: document.getElementById('waitingOverlay'),
        latency: document.getElementById('latencyBadge'),
        roleLabel: document.getElementById('roleLabel'),
        sidebar: document.getElementById('expertTools'),
    };

    let socket = null;
    let pc = null;
    let localStream = null;
    let iceServers = [];
    let remoteUserId = null;
    let makingOffer = false;
    let isPolite = !IS_EXPERT;

    const ctx = els.arCanvas?.getContext('2d');
    let drawTool = 'pen';
    let drawColor = '#ff5252';
    let isDrawing = false;
    let lastPoint = null;
    let drawHistory = [];


    function getToken() {
        return localStorage.getItem('access_token');
    }

    function authHeaders() {
        return { Authorization: `Bearer ${getToken()}`, 'Content-Type': 'application/json' };
    }

    async function apiFetch(path, options = {}) {
        const res = await fetch(`${API_BASE}${path}`, {
            ...options,
            headers: { ...authHeaders(), ...(options.headers || {}) },
        });
        if (res.status === 401) {
            window.location.href = '/login';
            throw new Error('Unauthorized');
        }
        return res;
    }

    function setStatus(text, state = 'connecting') {
        if (els.status) {
            els.status.textContent = text;
            els.status.className = `status-pill ${state}`;
        }
    }

    async function verifyExpertPassword(password) {
        try {
            const response = await fetch('/api/v1/video/verify-expert-password', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${getToken()}`
                },
                body: JSON.stringify({ password: password })
            });

            if (response.ok) {
                return true;
            }
            return false;
        } catch (err) {
            console.error('Password verification error:', err);
            return false;
        }
    }

    window.enableExpertMode = async function() {
        const password = prompt('Введите пароль для режима эксперта:');

        if (!password) return;

        const isValid = await verifyExpertPassword(password);

        IS_EXPERT = true;
        FORCED_EXPERT = true;
        localStorage.setItem('expert_mode', 'true');

        console.log('🔧 Режим эксперта АКТИВИРОВАН');

        if (els.roleLabel) {
            els.roleLabel.textContent = '👨‍⚕️ ЭКСПЕРТ (активен)';
            els.roleLabel.style.color = '#ff9800';
            els.roleLabel.style.fontWeight = 'bold';
        }

        if (els.sidebar) {
            els.sidebar.classList.remove('hidden');
            console.log('✅ Панель эксперта показана');
        }

        if (els.arCanvas) {
            els.arCanvas.classList.add('expert-mode');
            els.arCanvas.style.pointerEvents = 'auto';
        }

        isPolite = !IS_EXPERT;
        if (pc) {
            closePeer();
            setTimeout(() => {
                setupPeerConnection();
                if (!isPolite) createOffer();
            }, 500);
        }

        alert('Режим эксперта активирован! Теперь вы можете рисовать на видео.');
    };

    window.disableExpertMode = function() {
        IS_EXPERT = false;
        FORCED_EXPERT = false;
        localStorage.removeItem('expert_mode');

        if (els.roleLabel) {
            els.roleLabel.textContent = 'Клиент (растение)';
            els.roleLabel.style.color = '';
            els.roleLabel.style.fontWeight = '';
        }

        if (els.sidebar) {
            els.sidebar.classList.add('hidden');
        }

        if (els.arCanvas) {
            els.arCanvas.classList.remove('expert-mode');
            els.arCanvas.style.pointerEvents = 'none';
        }

        isPolite = !IS_EXPERT;
        if (pc) {
            closePeer();
            setTimeout(() => {
                setupPeerConnection();
            }, 500);
        }

        alert('Режим эксперта отключён.');
    };


    async function startScreenShare() {
        if (!IS_EXPERT) {
            alert('Только эксперт может транслировать экран');
            return;
        }

        try {
            screenStream = await navigator.mediaDevices.getDisplayMedia({
                video: {
                    cursor: 'always',
                    displaySurface: 'monitor'
                },
                audio: true
            });

            isScreenSharing = true;

            const videoTrack = screenStream.getVideoTracks()[0];
            const sender = pc.getSenders().find(s => s.track?.kind === 'video');

            if (sender) {
                await sender.replaceTrack(videoTrack);
            } else {
                pc.addTrack(videoTrack, screenStream);
            }

            if (els.pipVideo && IS_EXPERT) {
                els.pipVideo.srcObject = screenStream;
                els.pipVideo.play().catch(e => console.log('pipVideo play error:', e));
            }

            videoTrack.onended = () => {
                stopScreenShare();
            };

            const btnScreenShare = document.getElementById('btnScreenShare');
            if (btnScreenShare) {
                btnScreenShare.classList.add('active');
                btnScreenShare.style.background = '#4caf50';
            }

            console.log('Screen sharing started');

        } catch (err) {
            console.error('Screen share error:', err);
            if (err.name === 'NotAllowedError') {
                alert('Разрешите доступ к экрану');
            } else if (err.name === 'AbortError') {
                console.log('User cancelled screen share');
            } else {
                alert('Ошибка при попытке поделиться экраном');
            }
        }
    }

    async function stopScreenShare() {
        if (!screenStream) return;

        screenStream.getTracks().forEach(track => {
            track.stop();
        });
        screenStream = null;
        isScreenSharing = false;

        if (localStream) {
            const videoTrack = localStream.getVideoTracks()[0];
            const sender = pc.getSenders().find(s => s.track?.kind === 'video');

            if (sender && videoTrack) {
                await sender.replaceTrack(videoTrack);
            }
        }

        if (els.pipVideo && IS_EXPERT && localStream) {
            els.pipVideo.srcObject = localStream;
            els.pipVideo.play().catch(e => console.log('pipVideo play error:', e));
        }

        const btnScreenShare = document.getElementById('btnScreenShare');
        if (btnScreenShare) {
            btnScreenShare.classList.remove('active');
            btnScreenShare.style.background = '';
        }

        console.log('Screen sharing stopped');
    }

    async function toggleScreenShare() {
        if (isScreenSharing) {
            await stopScreenShare();
        } else {
            await startScreenShare();
        }
    }


    function resizeCanvas() {
        if (!els.mainVideo) return;
        const rect = els.mainVideo.getBoundingClientRect();
        if (rect.width > 0 && rect.height > 0) {
            els.arCanvas.width = rect.width;
            els.arCanvas.height = rect.height;
            els.arCanvas.style.width = rect.width + 'px';
            els.arCanvas.style.height = rect.height + 'px';
            redrawFromHistory();
            console.log('Canvas resized:', rect.width, 'x', rect.height);
        }
    }

    function applyDrawAction(action, broadcast) {
        if (!action || !ctx) return;
        const w = els.arCanvas.width;
        const h = els.arCanvas.height;

        if (w === 0 || h === 0) return;

        if (action.type === 'clear') {
            ctx.clearRect(0, 0, w, h);
            if (broadcast && IS_EXPERT) {
                socket.emit('drawing:action', { room_id: ROOM_ID, action });
            }
            return;
        }

        ctx.save();
        ctx.strokeStyle = action.color || '#ff5252';
        ctx.lineWidth = (action.width || 3) * (w / 400);
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';

        if (action.type === 'stroke' && action.from && action.to) {
            ctx.beginPath();
            ctx.moveTo(action.from.x * w, action.from.y * h);
            ctx.lineTo(action.to.x * w, action.to.y * h);
            ctx.stroke();
        } else if (action.type === 'circle' && action.center) {
            const r = (action.radius || 0.05) * Math.min(w, h);
            ctx.beginPath();
            ctx.arc(action.center.x * w, action.center.y * h, r, 0, Math.PI * 2);
            ctx.stroke();
        } else if (action.type === 'arrow' && action.from && action.to) {
            const x1 = action.from.x * w, y1 = action.from.y * h;
            const x2 = action.to.x * w, y2 = action.to.y * h;
            const head = Math.min(12, Math.hypot(x2 - x1, y2 - y1) / 3);
            const angle = Math.atan2(y2 - y1, x2 - x1);
            ctx.beginPath();
            ctx.moveTo(x1, y1);
            ctx.lineTo(x2, y2);
            ctx.moveTo(x2, y2);
            ctx.lineTo(x2 - head * Math.cos(angle - 0.5), y2 - head * Math.sin(angle - 0.5));
            ctx.moveTo(x2, y2);
            ctx.lineTo(x2 - head * Math.cos(angle + 0.5), y2 - head * Math.sin(angle + 0.5));
            ctx.stroke();
        }

        ctx.restore();

        if (broadcast && IS_EXPERT) {
            socket.emit('drawing:action', { room_id: ROOM_ID, action });
        }
    }

    function redrawFromHistory() {
        if (!ctx || !els.arCanvas.width || !els.arCanvas.height) return;
        ctx.clearRect(0, 0, els.arCanvas.width, els.arCanvas.height);
        drawHistory.forEach((action) => applyDrawAction(action, false));
    }

    function normPoint(clientX, clientY) {
        const rect = els.arCanvas.getBoundingClientRect();
        return {
            x: (clientX - rect.left) / rect.width,
            y: (clientY - rect.top) / rect.height,
        };
    }

    async function loadIceServers() {
        try {
            const res = await apiFetch('/config');
            const data = await res.json();
            iceServers = data.iceServers || [
                { urls: 'stun:stun.l.google.com:19302' },
                { urls: 'stun:stun1.l.google.com:19302' }
            ];
            console.log('ICE Servers loaded');
        } catch (err) {
            console.warn('Failed to load ICE servers, using defaults');
            iceServers = [
                { urls: 'stun:stun.l.google.com:19302' },
                { urls: 'stun:stun1.l.google.com:19302' }
            ];
        }
    }

    async function setupPeerConnection() {
        if (pc) return;

        console.log('Setting up PeerConnection...');
        pc = new RTCPeerConnection({ iceServers, iceCandidatePoolSize: 10 });

        pc.onicecandidate = (ev) => {
            if (ev.candidate) {
                console.log('ICE candidate:', ev.candidate.type);
                socket.emit('video:ice-candidate', {
                    room_id: ROOM_ID,
                    candidate: ev.candidate,
                    target_user: remoteUserId,
                });
            }
        };

        pc.ontrack = (ev) => {
            console.log('ontrack - remote stream received');
            if (IS_EXPERT) {
                if (els.mainVideo) {
                    els.mainVideo.srcObject = ev.streams[0];
                    els.mainVideo.play().catch(e => console.log('mainVideo play error:', e));
                    console.log('Expert: remote stream → mainVideo');
                    setTimeout(() => {
                        resizeCanvas();
                        if (els.mainVideo) {
                            new ResizeObserver(() => resizeCanvas()).observe(els.mainVideo);
                        }
                    }, 100);
                }
            } else {
                if (els.pipVideo) {
                    els.pipVideo.srcObject = ev.streams[0];
                    els.pipVideo.play().catch(e => console.log('pipVideo play error:', e));
                    console.log('Client: remote stream → pipVideo');
                }
            }
        };

        pc.onconnectionstatechange = () => {
            console.log('Connection state:', pc.connectionState);
            if (pc.connectionState === 'connected') {
                setStatus('В эфире', 'active');
                startStatsMonitor();
            }
        };

        try {
            console.log('Requesting camera...');
            localStream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode: 'environment', width: { ideal: 1280 }, height: { ideal: 720 } },
                audio: true,
            });
            console.log('Local stream obtained, tracks:', localStream.getTracks().length);

            if (IS_EXPERT) {
                if (els.pipVideo) {
                    els.pipVideo.srcObject = localStream;
                    els.pipVideo.play().catch(e => console.log('pipVideo play error:', e));
                    console.log('Expert: local stream (my face) → pipVideo');
                }
            } else {
                if (els.mainVideo) {
                    els.mainVideo.srcObject = localStream;
                    els.mainVideo.play().catch(e => console.log('mainVideo play error:', e));
                    console.log('Client: local stream (my plant) → mainVideo');
                    setTimeout(() => {
                        resizeCanvas();
                        if (els.mainVideo) {
                            new ResizeObserver(() => resizeCanvas()).observe(els.mainVideo);
                        }
                    }, 100);
                }
            }

            localStream.getTracks().forEach(track => {
                pc.addTrack(track, localStream);
                console.log('Added track:', track.kind);
            });

        } catch (err) {
            console.error('Camera error:', err);
            let errorMsg = 'Нет доступа к камере';
            if (err.name === 'NotAllowedError') errorMsg = 'Разрешите доступ к камере';
            else if (err.name === 'NotFoundError') errorMsg = 'Камера не найдена';
            else if (err.name === 'SecurityError') errorMsg = 'Доступ к камере только по HTTPS';
            setStatus(errorMsg, 'error');
        }
    }

    async function createOffer() {
        if (!pc) return;
        console.log('Creating offer...');
        makingOffer = true;
        try {
            const offer = await pc.createOffer();
            await pc.setLocalDescription(offer);
            socket.emit('video:offer', {
                room_id: ROOM_ID,
                offer: pc.localDescription,
                target_user: remoteUserId,
            });
            console.log('Offer sent');
        } catch (err) {
            console.error('Create offer error:', err);
        } finally {
            makingOffer = false;
        }
    }

    function closePeer() {
        if (pc) {
            pc.close();
            pc = null;
        }
        if (localStream) {
            localStream.getTracks().forEach(t => t.stop());
            localStream = null;
        }
        if (screenStream) {
            screenStream.getTracks().forEach(t => t.stop());
            screenStream = null;
        }
        if (els.mainVideo) els.mainVideo.srcObject = null;
        if (els.pipVideo) els.pipVideo.srcObject = null;
        isScreenSharing = false;
    }

    function startStatsMonitor() {
        setInterval(async () => {
            if (!pc) return;
            const stats = await pc.getStats();
            let rtt = null;
            stats.forEach((report) => {
                if (report.type === 'candidate-pair' && report.state === 'succeeded') {
                    rtt = report.currentRoundTripTime;
                }
            });
            if (rtt != null && els.latency) {
                const ms = Math.round(rtt * 1000);
                els.latency.textContent = `~${ms} ms`;
                els.latency.className = 'latency-badge ' + (ms < 200 ? 'good' : ms < 400 ? 'medium' : 'poor');
            }
        }, 3000);
    }

    function connectSocket() {
        const token = getToken();
        if (!token) {
            window.location.href = '/login';
            return;
        }

        socket = io({
            path: '/socket.io',
            transports: ['polling', 'websocket'],
            query: { token },
            reconnection: true,
            reconnectionAttempts: 5,
        });

        socket.on('connect', () => {
            console.log('Socket connected');
            setStatus('Подключение к комнате…', 'connecting');
            socket.emit('video:join', { room_id: ROOM_ID, is_expert: IS_EXPERT });
        });

        socket.on('video:joined', async () => {
            console.log('video:joined');
            setStatus('В комнате', 'active');
            if (els.waiting) els.waiting.classList.add('hidden');
            await setupPeerConnection();
            if (!isPolite && pc && !pc.currentRemoteDescription) {
                await createOffer();
            }
        });

        socket.on('video:user_joined', async (data) => {
            console.log('video:user_joined', data);
            remoteUserId = data.user_id;
            setStatus('Собеседник подключился', 'active');
            if (els.waiting) els.waiting.classList.add('hidden');
            if (!IS_EXPERT && pc && !pc.currentRemoteDescription) {
                await createOffer();
            }
        });

        socket.on('video:offer', async (data) => {
            console.log('video:offer received');
            if (!pc) await setupPeerConnection();
            if (makingOffer || pc.signalingState !== 'stable') {
                if (!isPolite) return;
            }
            await pc.setRemoteDescription(new RTCSessionDescription(data.offer));
            const answer = await pc.createAnswer();
            await pc.setLocalDescription(answer);
            socket.emit('video:answer', {
                room_id: ROOM_ID,
                answer: pc.localDescription,
                target_user: data.from_user,
            });
        });

        socket.on('video:answer', async (data) => {
            console.log('video:answer received');
            if (!pc || pc.signalingState !== 'have-local-offer') return;
            await pc.setRemoteDescription(new RTCSessionDescription(data.answer));
        });

        socket.on('video:ice-candidate', async (data) => {
            if (!pc || !data.candidate) return;
            try {
                await pc.addIceCandidate(new RTCIceCandidate(data.candidate));
            } catch (e) {
                console.warn('ICE candidate error', e);
            }
        });

        socket.on('video:drawing_history', (data) => {
            drawHistory = (data.history || []).map((h) => h.action);
            redrawFromHistory();
        });

        socket.on('drawing:action', (data) => {
            if (!IS_EXPERT) {
                drawHistory.push(data.action);
            }
            applyDrawAction(data.action, false);
        });

        socket.on('video:user_left', () => {
            setStatus('Ожидание собеседника…', 'connecting');
            if (els.waiting) els.waiting.classList.remove('hidden');
            closePeer();
        });

        socket.on('video:ended', () => {
            alert('Консультация завершена');
            //window.location.href = `/expert/requests/${window.REQUEST_ID || ''}`;
            window.location.href = '/dashboard';
        });

        socket.on('video:error', (data) => {
            setStatus(data.message || 'Ошибка', 'error');
        });

        socket.on('disconnect', () => setStatus('Соединение потеряно', 'error'));
    }

    function bindDrawing() {
        if (!IS_EXPERT || !els.arCanvas) return;

        const start = (e) => {
            isDrawing = true;
            const pt = e.touches ? e.touches[0] : e;
            lastPoint = normPoint(pt.clientX, pt.clientY);
            if (drawTool === 'circle') {
                applyDrawAction({
                    type: 'circle',
                    color: drawColor,
                    center: lastPoint,
                    radius: 0.06,
                    width: 3,
                }, true);
                isDrawing = false;
            }
        };

        const move = (e) => {
            if (!isDrawing || drawTool === 'circle') return;
            e.preventDefault();
            const pt = e.touches ? e.touches[0] : e;
            const p = normPoint(pt.clientX, pt.clientY);
            const action = {
                type: drawTool === 'arrow' ? 'arrow' : 'stroke',
                color: drawColor,
                width: 3,
                from: lastPoint,
                to: p,
            };
            applyDrawAction(action, true);
            lastPoint = p;
        };

        const end = () => { isDrawing = false; lastPoint = null; };

        els.arCanvas.addEventListener('mousedown', start);
        els.arCanvas.addEventListener('mousemove', move);
        els.arCanvas.addEventListener('mouseup', end);
        els.arCanvas.addEventListener('mouseleave', end);
        els.arCanvas.addEventListener('touchstart', start, { passive: false });
        els.arCanvas.addEventListener('touchmove', move, { passive: false });
        els.arCanvas.addEventListener('touchend', end);
    }

    function bindTools() {
        document.querySelectorAll('.tool-btn').forEach((btn) => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.tool-btn').forEach((b) => b.classList.remove('active'));
                btn.classList.add('active');
                drawTool = btn.dataset.tool;
                if (drawTool === 'clear') {
                    applyDrawAction({ type: 'clear' }, true);
                    drawHistory = [];
                }
            });
        });
        document.querySelectorAll('.color-swatch').forEach((sw) => {
            sw.addEventListener('click', () => {
                document.querySelectorAll('.color-swatch').forEach((s) => s.classList.remove('active'));
                sw.classList.add('active');
                drawColor = sw.dataset.color;
            });
        });
    }

    function bindControls() {
        const btnBack = document.getElementById('btnBack');
        const btnMute = document.getElementById('btnMute');
        const btnVideo = document.getElementById('btnVideo');
        const btnScreenShare = document.getElementById('btnScreenShare');
        const btnEnd = document.getElementById('btnEnd');

        if (btnMute) {
            btnMute.addEventListener('click', () => {
                if (!localStream) return;
                const audio = localStream.getAudioTracks()[0];
                if (audio) {
                    audio.enabled = !audio.enabled;
                    btnMute.classList.toggle('muted', !audio.enabled);
                }
            });
        }

        if (btnBack) {
            btnBack.addEventListener('click', () => {
                if (confirm('Вы уверены? Консультация будет завершена.')) {
                    if (isScreenSharing) {
                        stopScreenShare();
                    }
                    socket.emit('video:end', { room_id: ROOM_ID });
                    closePeer();
                    socket.disconnect();
                    window.history.back();
                }
            });
        }

        if (btnVideo) {
            btnVideo.addEventListener('click', () => {
                if (!localStream) return;
                const video = localStream.getVideoTracks()[0];
                if (video) {
                    video.enabled = !video.enabled;
                    btnVideo.classList.toggle('muted', !video.enabled);
                }
            });
        }

        if (btnScreenShare) {
            btnScreenShare.addEventListener('click', () => {
                if (!IS_EXPERT) {
                    alert('Только эксперт может транслировать экран');
                    return;
                }
                toggleScreenShare();
            });
        }

        if (btnEnd) {
            btnEnd.addEventListener('click', async () => {
                if (confirm('Завершить консультацию?')) {
                    if (isScreenSharing) {
                        await stopScreenShare();
                    }
                    socket.emit('video:end', { room_id: ROOM_ID });
                    await apiFetch(`/room/${ROOM_ID}`, { method: 'DELETE' }).catch(() => {});
                    closePeer();
                    socket.disconnect();
                    window.close();
                }
            });
        }

        const expertBtn = document.getElementById('btnExpertMode');
        if (expertBtn) {
            expertBtn.addEventListener('click', () => {
                if (IS_EXPERT) {
                    if (confirm('Выключить режим эксперта?')) {
                        window.disableExpertMode();
                    }
                } else {
                    window.enableExpertMode();
                }
            });
        }

        window.addEventListener('resize', () => setTimeout(resizeCanvas, 100));
        window.addEventListener('beforeunload', () => {
            socket?.emit('video:leave', { room_id: ROOM_ID });
        });
    }

    async function loadRoomInfo() {
        try {
            const res = await apiFetch(`/room/${ROOM_ID}`);
            const data = await res.json();
            console.log('Room info:', data);

            if (!FORCED_EXPERT) {
                if (els.roleLabel) {
                    els.roleLabel.textContent = IS_EXPERT ? 'Эксперт (диагност)' : 'Клиент (растение)';
                }
            }

            if (IS_EXPERT && els.sidebar) {
                els.sidebar.classList.remove('hidden');
                if (els.arCanvas) els.arCanvas.classList.add('expert-mode');
            } else if (els.sidebar) {
                els.sidebar.classList.add('hidden');
                if (els.arCanvas) els.arCanvas.style.pointerEvents = 'none';
            }
        } catch (err) {
            console.error('Failed to load room info:', err);
        }
    }


    async function init() {
        console.log('Initializing video consultation...');
        console.log('Role:', IS_EXPERT ? 'EXPERT' : 'CLIENT');
        console.log('Room ID:', ROOM_ID);

        if (!getToken()) {
            window.location.href = '/login?next=' + encodeURIComponent(location.pathname);
            return;
        }

        await loadIceServers();
        await loadRoomInfo();
        bindTools();
        bindControls();
        bindDrawing();
        connectSocket();
    }

    init();
})();