(function (global) {
    'use strict';

    const SHOT_TYPES = {
        leaf: {
            id: 'leaf',
            label: 'Лист',
            hints: [
                'Держите камеру на расстоянии 15–25 см',
                'Лист должен занимать 60–80% кадра',
                'Избегайте тени и бликов',
            ],
            referenceSvg: `<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
                <rect fill="#e8f5e9" width="120" height="120" rx="12"/>
                <ellipse cx="60" cy="62" rx="38" ry="28" fill="#66bb6a"/>
                <path d="M60 34 Q72 50 60 90 Q48 50 60 34" fill="#2e7d32" opacity="0.5"/>
                <text x="60" y="108" text-anchor="middle" font-size="9" fill="#2e7d32">Эталон: лист</text>
            </svg>`,
            frameInset: { top: 0.18, left: 0.12, right: 0.12, bottom: 0.18 },
        },
        plant: {
            id: 'plant',
            label: 'Всё растение',
            hints: [
                'Снимайте целиком от горшка до верхушки',
                'Растение по центру, фон однотонный',
                'Держите телефон вертикально',
            ],
            referenceSvg: `<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
                <rect fill="#e8f5e9" width="120" height="120" rx="12"/>
                <rect x="52" y="88" width="16" height="14" fill="#8d6e63" rx="2"/>
                <path d="M60 88 Q45 70 48 45 Q55 20 60 18 Q65 20 72 45 Q75 70 60 88" fill="#43a047"/>
                <ellipse cx="42" cy="40" rx="14" ry="10" fill="#66bb6a" transform="rotate(-25 42 40)"/>
                <ellipse cx="78" cy="42" rx="14" ry="10" fill="#66bb6a" transform="rotate(25 78 42)"/>
                <text x="60" y="108" text-anchor="middle" font-size="9" fill="#2e7d32">Эталон: куст</text>
            </svg>`,
            frameInset: { top: 0.08, left: 0.15, right: 0.15, bottom: 0.08 },
        },
        symptom: {
            id: 'symptom',
            label: 'Поражение',
            hints: [
                'Сфокусируйтесь на пятнах / налёте / увядании',
                'Снимите здоровую и больную зону рядом',
                'Максимально резкий кадр в зоне дефекта',
            ],
            referenceSvg: `<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
                <rect fill="#e8f5e9" width="120" height="120" rx="12"/>
                <ellipse cx="60" cy="58" rx="40" ry="32" fill="#81c784"/>
                <circle cx="48" cy="52" r="8" fill="#c62828" opacity="0.7"/>
                <circle cx="68" cy="60" r="6" fill="#6d4c41" opacity="0.6"/>
                <circle cx="55" cy="68" r="5" fill="#ffeb3b" opacity="0.5"/>
                <text x="60" y="108" text-anchor="middle" font-size="9" fill="#2e7d32">Эталон: дефект</text>
            </svg>`,
            frameInset: { top: 0.22, left: 0.18, right: 0.18, bottom: 0.22 },
        },
    };

    let modalEl = null;
    let stream = null;
    let videoEl = null;
    let alignTimer = null;
    let capturedCanvas = null;
    let currentShotType = 'leaf';
    let cropState = null;
    let options = {};

    // ИИ-переменные
    let model = null;
    let isModelLoading = false;
    let modelLoaded = false;
    let lastDetectionResult = { hasPlant: false, confidence: 0, label: '' };

    function svgToDataUrl(svg) {
        return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg.trim());
    }

    function showStep(name) {
        modalEl.querySelectorAll('.plant-cam-step').forEach((s) => s.classList.remove('active'));
        const step = modalEl.querySelector(`[data-step="${name}"]`);
        if (step) step.classList.add('active');
    }

    function stopCamera() {
        if (alignTimer) {
            clearInterval(alignTimer);
            alignTimer = null;
        }
        if (stream) {
            stream.getTracks().forEach((t) => t.stop());
            stream = null;
        }
        if (videoEl) videoEl.srcObject = null;
    }

    // ================= ИИ-ДЕТЕКЦИЯ РАСТЕНИЙ =================

    /**
     * Загрузка модели MobileNet из TensorFlow Hub
     */
    async function loadModel() {
        if (modelLoaded) return true;
        if (isModelLoading) return false;

        isModelLoading = true;

        // Показываем индикатор загрузки
        const statusEl = modalEl?.querySelector('.plant-cam-ai-status');
        if (statusEl) {
            statusEl.style.display = 'block';
            statusEl.innerHTML = '🤖 Загрузка ИИ-детектора MobileNet...';
            statusEl.style.color = '#2e7d32';
        }

        try {
            // Проверяем доступность TensorFlow.js
            if (typeof tf === 'undefined') {
                throw new Error('TensorFlow.js не загружен. Добавьте скрипт tensorflow.js на страницу.');
            }

            // Загружаем MobileNet модель из TF Hub
            model = await tf.loadGraphModel(
                'https://tfhub.dev/google/tfjs-model/mobilenet_v2_100_224/classification/3/default/1',
                { fromTFHub: true }
            );

            modelLoaded = true;
            if (statusEl) {
                statusEl.innerHTML = '✅ ИИ-детектор готов';
                setTimeout(() => {
                    if (statusEl) statusEl.style.display = 'none';
                }, 2000);
            }
            console.log('MobileNet модель загружена успешно');
            return true;
        } catch (error) {
            console.error('Ошибка загрузки модели:', error);
            if (statusEl) {
                statusEl.innerHTML = '⚠️ ИИ-детектор недоступен, используется базовый анализ';
                statusEl.style.color = '#ef6c00';
                setTimeout(() => {
                    if (statusEl) statusEl.style.display = 'none';
                }, 3000);
            }
            modelLoaded = false;
            return false;
        } finally {
            isModelLoading = false;
        }
    }

    /**
     * Детекция растения с помощью MobileNet
     * Классы растений в ImageNet: 970-990 (цветы, деревья, листья, фрукты)
     */
    async function detectPlantWithAI(video) {
        if (!modelLoaded || !model || !video || video.readyState < 2) {
            return { hasPlant: null, confidence: 0, label: '', plantClasses: [] };
        }

        try {
            // Подготовка изображения
            const imgTensor = tf.browser.fromPixels(video)
                .resizeNearestNeighbor([224, 224])
                .toFloat()
                .div(tf.scalar(255))
                .expandDims();

            // Получаем предсказания
            const predictions = await model.predict(imgTensor).data();
            tf.dispose(imgTensor);

            // Классы растений в ImageNet (примерный диапазон, можно расширить)
            const plantClassRanges = [
                { start: 970, end: 990, label: 'растение' },      // Основные растения
                { start: 920, end: 940, label: 'лист' },           // Листья
                { start: 940, end: 960, label: 'цветок' },         // Цветы
                { start: 960, end: 970, label: 'дерево' },         // Деревья
                { start: 900, end: 920, label: 'фрукт' },          // Фрукты/овощи
            ];

            let bestScore = 0;
            let bestLabel = '';
            let detectedClasses = [];

            // Поиск наилучшего совпадения среди классов растений
            for (let range of plantClassRanges) {
                for (let i = range.start; i <= range.end && i < predictions.length; i++) {
                    const score = predictions[i];
                    if (score > 0.1) { // Порог детекции
                        detectedClasses.push({ classId: i, score, label: range.label });
                        if (score > bestScore) {
                            bestScore = score;
                            bestLabel = range.label;
                        }
                    }
                }
            }

            // Также проверяем популярные классы растений по конкретным индексам
            const specificPlantClasses = {
                985: 'роза', 986: 'тюльпан', 987: 'подсолнух', 988: 'лилия',
                989: 'орхидея', 990: 'кактус', 970: 'трава', 971: 'куст',
                972: 'пальма', 973: 'папоротник', 974: 'мох', 975: 'камыш'
            };

            for (let [idx, label] of Object.entries(specificPlantClasses)) {
                const score = predictions[parseInt(idx)] || 0;
                if (score > 0.15) {
                    detectedClasses.push({ classId: parseInt(idx), score, label });
                    if (score > bestScore) {
                        bestScore = score;
                        bestLabel = label;
                    }
                }
            }

            const hasPlant = bestScore > 0.2;
            const confidence = Math.round(bestScore * 100);

            if (hasPlant) {
                console.log(`🌱 ИИ: обнаружено "${bestLabel}" с уверенностью ${confidence}%`);
            } else if (bestScore > 0.05) {
                console.log(`🌿 ИИ: возможно растение, уверенность ${confidence}%`);
            }

            return {
                hasPlant: hasPlant,
                confidence: bestScore,
                confidencePercent: confidence,
                label: bestLabel || (hasPlant ? 'растение' : ''),
                plantClasses: detectedClasses
            };

        } catch (error) {
            console.error('Ошибка ИИ-детекции:', error);
            return { hasPlant: null, confidence: 0, confidencePercent: 0, label: '', plantClasses: [] };
        }
    }

    /**
     * Базовый анализ по цвету (зеленый) как запасной вариант
     */
    function detectPlantByColor(video) {
        if (!video || video.readyState < 2) return { hasPlant: false, percentage: 0 };

        const c = document.createElement('canvas');
        const w = 80;
        const h = 60;
        c.width = w;
        c.height = h;
        const ctx = c.getContext('2d');

        const vw = video.videoWidth;
        const vh = video.videoHeight;
        if (!vw || !vh) return { hasPlant: false, percentage: 0 };

        const inset = SHOT_TYPES[currentShotType].frameInset;
        const sx = vw * inset.left;
        const sy = vh * inset.top;
        const sw = vw * (1 - inset.left - inset.right);
        const sh = vh * (1 - inset.top - inset.bottom);

        ctx.drawImage(video, sx, sy, sw, sh, 0, 0, w, h);
        const data = ctx.getImageData(0, 0, w, h).data;

        let plantPixels = 0;
        let totalAnalyzed = 0;

        for (let i = 0; i < data.length; i += 8) {
            const r = data[i];
            const g = data[i + 1];
            const b = data[i + 2];

            // Зеленый диапазон: G преобладает над R и B
            const isGreen = (g > r + 15 && g > b + 15 && g > 40);

            if (isGreen) plantPixels++;
            totalAnalyzed++;
        }

        const percentage = totalAnalyzed > 0 ? (plantPixels / totalAnalyzed) * 100 : 0;
        return { hasPlant: percentage > 15, percentage: Math.round(percentage) };
    }

    // ================= Функции качества кадра =================

    function computeAlignmentScore(video) {
        if (!video || video.readyState < 2) return 0;

        const c = document.createElement('canvas');
        const w = 80;
        const h = 60;
        c.width = w;
        c.height = h;
        const ctx = c.getContext('2d');
        const vw = video.videoWidth;
        const vh = video.videoHeight;
        if (!vw || !vh) return 0;
        const inset = SHOT_TYPES[currentShotType].frameInset;
        const sx = vw * inset.left;
        const sy = vh * inset.top;
        const sw = vw * (1 - inset.left - inset.right);
        const sh = vh * (1 - inset.top - inset.bottom);
        ctx.drawImage(video, sx, sy, sw, sh, 0, 0, w, h);
        const data = ctx.getImageData(0, 0, w, h).data;
        let sum = 0;
        let sumSq = 0;
        let lap = 0;
        const gray = new Float32Array(w * h);
        for (let i = 0, p = 0; i < data.length; i += 4, p++) {
            const g = 0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2];
            gray[p] = g;
            sum += g;
            sumSq += g * g;
        }
        const n = gray.length;
        const mean = sum / n;
        const variance = sumSq / n - mean * mean;
        for (let y = 1; y < h - 1; y++) {
            for (let x = 1; x < w - 1; x++) {
                const i = y * w + x;
                lap += Math.abs(4 * gray[i] - gray[i - 1] - gray[i + 1] - gray[i - w] - gray[i + w]);
            }
        }
        const sharpness = lap / (n * 255);
        const brightness = mean / 255;
        let score = 0;
        if (brightness >= 0.25 && brightness <= 0.85) score += 40;
        else if (brightness >= 0.15 && brightness <= 0.95) score += 20;
        if (variance > 400) score += 25;
        if (sharpness > 0.08) score += 35;
        else if (sharpness > 0.04) score += 15;
        return Math.min(100, Math.round(score));
    }

    async function updateAlignmentUI(score) {
        const fill = modalEl.querySelector('.plant-cam-align-fill');
        const label = modalEl.querySelector('.plant-cam-align-label');
        const aiStatus = modalEl.querySelector('.plant-cam-ai-status');
        const arFrame = modalEl.querySelector('.plant-cam-ar-frame');

        if (!fill || !label) return;

        // Получаем ИИ-детекцию
        let aiResult = { hasPlant: null, confidencePercent: 0, label: '' };
        let colorResult = { hasPlant: false, percentage: 0 };

        if (modelLoaded && videoEl) {
            aiResult = await detectPlantWithAI(videoEl);
            lastDetectionResult = aiResult;
        }

        if (videoEl && !modelLoaded) {
            colorResult = detectPlantByColor(videoEl);
        }

        // Определяем наличие растения
        let hasPlant = false;
        let plantInfo = '';

        if (modelLoaded && aiResult.hasPlant === true) {
            hasPlant = true;
            plantInfo = `🤖 ${aiResult.label || 'Растение'} (${aiResult.confidencePercent}%)`;
        } else if (!modelLoaded && colorResult.hasPlant) {
            hasPlant = true;
            plantInfo = `🌱 Растение (${colorResult.percentage}%)`;
        } else if (modelLoaded && aiResult.hasPlant === false && aiResult.confidencePercent > 0) {
            hasPlant = false;
            plantInfo = `❌ Растение не обнаружено (уверенность ${aiResult.confidencePercent}%)`;
        } else if (!modelLoaded && !colorResult.hasPlant) {
            hasPlant = false;
            plantInfo = `❌ Растение не обнаружено`;
        }

        // Обновляем UI в зависимости от наличия растения
        fill.style.width = score + '%';

        if (!hasPlant && (modelLoaded || (!modelLoaded && videoEl))) {
            label.innerHTML = `⚠️ ${plantInfo}<br>Наведите камеру на растение`;
            label.style.color = '#c62828';
            fill.style.backgroundColor = '#c62828';
            if (arFrame) {
                arFrame.style.borderColor = '#c62828';
                arFrame.style.boxShadow = '0 0 0 2px rgba(198, 40, 40, 0.3)';
            }
        } else if (score >= 70) {
            label.innerHTML = `✓ Отличный ракурс — можно снимать<br>${plantInfo}`;
            label.style.color = '#2e7d32';
            fill.style.backgroundColor = '#2e7d32';
            if (arFrame) arFrame.style.borderColor = '#2e7d32';
        } else if (score >= 45) {
            label.innerHTML = `≈ Почти готово — подстройте расстояние и свет<br>${plantInfo}`;
            label.style.color = '#ef6c00';
            fill.style.backgroundColor = '#ef6c00';
            if (arFrame) arFrame.style.borderColor = '#ff9800';
        } else {
            label.innerHTML = `↻ Приблизьте объект или улучшите освещение<br>${plantInfo}`;
            label.style.color = '#ef6c00';
            fill.style.backgroundColor = '#ef6c00';
            if (arFrame) arFrame.style.borderColor = '#ff9800';
        }

        // Обновляем статус ИИ
        if (aiStatus && modelLoaded && aiResult.hasPlant !== null) {
            aiStatus.style.display = 'block';
            if (aiResult.hasPlant === true) {
                aiStatus.innerHTML = `🧠 MobileNet: ${aiResult.label || 'растение'} (${aiResult.confidencePercent}%)`;
                aiStatus.style.color = '#2e7d32';
            } else if (aiResult.hasPlant === false) {
                aiStatus.innerHTML = `🧠 MobileNet: растение не найдено`;
                aiStatus.style.color = '#c62828';
            }
        } else if (aiStatus && !modelLoaded) {
            aiStatus.style.display = 'block';
            aiStatus.innerHTML = `🎨 Анализ цвета: ${colorResult.hasPlant ? 'растение ' + colorResult.percentage + '%' : 'растение не найдено'}`;
            aiStatus.style.color = colorResult.hasPlant ? '#2e7d32' : '#ef6c00';
        }
    }

    // ================= Основные функции камеры =================

    async function startCamera() {
        stopCamera();
        const constraints = {
            audio: false,
            video: {
                facingMode: { ideal: 'environment' },
                width: { ideal: 1920 },
                height: { ideal: 1080 },
            },
        };
        try {
            stream = await navigator.mediaDevices.getUserMedia(constraints);
        } catch (e) {
            try {
                stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
            } catch (e2) {
                alert('Не удалось открыть камеру. Разрешите доступ или используйте «Загрузить фото».');
                return false;
            }
        }
        videoEl = modalEl.querySelector('#plantCamVideo');
        videoEl.srcObject = stream;
        await videoEl.play();

        // Загружаем ИИ-модель в фоне
        loadModel();

        if (alignTimer) clearInterval(alignTimer);
        alignTimer = setInterval(async () => {
            const score = computeAlignmentScore(videoEl);
            await updateAlignmentUI(score);
        }, 400);
        return true;
    }

    function applyShotTypeUI(typeId) {
        currentShotType = typeId;
        const cfg = SHOT_TYPES[typeId];
        const ghost = modalEl.querySelector('.plant-cam-ar-ghost');
        if (ghost) ghost.src = svgToDataUrl(cfg.referenceSvg);

        const hintEl = modalEl.querySelector('.plant-cam-ar-hint');
        if (hintEl) hintEl.textContent = cfg.hints[0];

        modalEl.querySelectorAll('.plant-cam-shot-btn').forEach((btn) => {
            btn.classList.toggle('active', btn.dataset.shot === typeId);
        });

        const refImg = modalEl.querySelector('#plantCamRefImage');
        if (refImg) refImg.src = svgToDataUrl(cfg.referenceSvg);

        const tips = modalEl.querySelector('.plant-cam-tips');
        if (tips) {
            tips.innerHTML = cfg.hints.map((h) => `<li><i class="fas fa-check-circle"></i><span>${h}</span></li>`).join('');
        }

        let hintIdx = 0;
        if (window._plantCamHintInterval) clearInterval(window._plantCamHintInterval);
        window._plantCamHintInterval = setInterval(() => {
            hintIdx = (hintIdx + 1) % cfg.hints.length;
            if (hintEl) hintEl.textContent = cfg.hints[hintIdx];
        }, 3500);
    }

    async function captureFrame() {
        if (!videoEl) return;

        // Проверяем наличие растения через ИИ или цвет
        let hasPlant = false;
        let confidenceMsg = '';

        if (modelLoaded) {
            const aiResult = await detectPlantWithAI(videoEl);
            hasPlant = aiResult.hasPlant === true;
            confidenceMsg = `\nУверенность ИИ: ${aiResult.confidencePercent}%`;
            if (aiResult.label) confidenceMsg += ` (${aiResult.label})`;
        } else {
            const colorResult = detectPlantByColor(videoEl);
            hasPlant = colorResult.hasPlant;
            confidenceMsg = `\nРастение занимает ${colorResult.percentage}% кадра`;
        }

        if (!hasPlant) {
            if (!confirm(`❌ Растение не обнаружено в кадре!${confidenceMsg}\n\nНаправьте камеру на лист или стебель растения.`)){
                return;
            }

        }

        const score = computeAlignmentScore(videoEl);
        if (score < 35) {
            if (!confirm(`⚠️ Качество кадра низкое (${score}%).\nРастение обнаружено, но кадр может быть нечётким.\n\nВсё равно снять?`)) {
                return;
            }
        }


        const vw = videoEl.videoWidth;
        const vh = videoEl.videoHeight;
        capturedCanvas = document.createElement('canvas');
        capturedCanvas.width = vw;
        capturedCanvas.height = vh;
        const ctx = capturedCanvas.getContext('2d');
        ctx.drawImage(videoEl, 0, 0);
        stopCamera();
        initCropStep();
        showStep('crop');
    }

    function initCropStep() {
        const wrap = modalEl.querySelector('.plant-cam-crop-wrap');
        const preview = modalEl.querySelector('#plantCamCropPreview');
        const box = modalEl.querySelector('.plant-cam-crop-box');
        if (!wrap || !preview || !box || !capturedCanvas) return;

        const maxSize = 480;
        const scale = Math.min(maxSize / capturedCanvas.width, maxSize / capturedCanvas.height, 1);
        preview.width = Math.round(capturedCanvas.width * scale);
        preview.height = Math.round(capturedCanvas.height * scale);
        const pctx = preview.getContext('2d');
        pctx.drawImage(capturedCanvas, 0, 0, preview.width, preview.height);

        const size = Math.min(preview.width, preview.height) * 0.75;
        cropState = {
            preview,
            scale,
            x: (preview.width - size) / 2,
            y: (preview.height - size) / 2,
            w: size,
            h: size,
            dragging: false,
            resizing: null,
            startX: 0,
            startY: 0,
        };
        updateCropBox();

        const onMove = (clientX, clientY) => {
            if (!cropState.dragging && !cropState.resizing) return;
            const rect = preview.getBoundingClientRect();
            const mx = ((clientX - rect.left) / rect.width) * preview.width;
            const my = ((clientY - rect.top) / rect.height) * preview.height;
            const dx = mx - cropState.startX;
            const dy = my - cropState.startY;
            if (cropState.resizing) {
                const r = cropState.resizing;
                if (r.includes('e')) cropState.w = Math.max(40, cropState.ow + dx);
                if (r.includes('s')) cropState.h = Math.max(40, cropState.oh + dy);
                if (r.includes('w')) {
                    cropState.w = Math.max(40, cropState.ow - dx);
                    cropState.x = cropState.ox + dx;
                }
                if (r.includes('n')) {
                    cropState.h = Math.max(40, cropState.oh - dy);
                    cropState.y = cropState.oy + dy;
                }
            } else {
                cropState.x = Math.max(0, Math.min(preview.width - cropState.w, cropState.ox + dx));
                cropState.y = Math.max(0, Math.min(preview.height - cropState.h, cropState.oy + dy));
            }
            updateCropBox();
        };

        const end = () => {
            cropState.dragging = false;
            cropState.resizing = null;
        };

        const pointerDown = (clientX, clientY, target) => {
            if (target.classList.contains('plant-cam-crop-handle')) return;
            cropState.dragging = true;
            cropState.ox = cropState.x;
            cropState.oy = cropState.y;
            const rect = preview.getBoundingClientRect();
            cropState.startX = ((clientX - rect.left) / rect.width) * preview.width;
            cropState.startY = ((clientY - rect.top) / rect.height) * preview.height;
        };

        box.onmousedown = (e) => {
            if (e.target.classList.contains('plant-cam-crop-handle')) return;
            pointerDown(e.clientX, e.clientY, e.target);
        };
        box.ontouchstart = (e) => {
            const t = e.touches[0];
            pointerDown(t.clientX, t.clientY, e.target);
        };

        box.querySelectorAll('.plant-cam-crop-handle').forEach((h) => {
            const startResize = (clientX, clientY) => {
                cropState.resizing = h.dataset.handle;
                cropState.ow = cropState.w;
                cropState.oh = cropState.h;
                cropState.ox = cropState.x;
                cropState.oy = cropState.y;
                const rect = preview.getBoundingClientRect();
                cropState.startX = ((clientX - rect.left) / rect.width) * preview.width;
                cropState.startY = ((clientY - rect.top) / rect.height) * preview.height;
            };
            h.onmousedown = (e) => {
                e.stopPropagation();
                startResize(e.clientX, e.clientY);
            };
            h.ontouchstart = (e) => {
                e.stopPropagation();
                const t = e.touches[0];
                startResize(t.clientX, t.clientY);
            };
        });

        window.addEventListener('mousemove', (e) => onMove(e.clientX, e.clientY));
        window.addEventListener('mouseup', end);
        window.addEventListener('touchend', end);
        box.addEventListener('touchmove', (e) => {
            e.preventDefault();
            const t = e.touches[0];
            onMove(t.clientX, t.clientY);
        }, { passive: false });

        const compareStrip = modalEl.querySelector('#plantCamCropCompare');
        if (compareStrip) {
            const cfg = SHOT_TYPES[currentShotType];
            compareStrip.innerHTML = `
                <div class="plant-cam-ref-card"><span>Эталон</span><img src="${svgToDataUrl(cfg.referenceSvg)}" alt=""></div>
                <div class="plant-cam-ref-card"><span>Ваш кадр</span><canvas id="plantCamCropThumb" style="max-height:100px;width:100%;border-radius:12px;"></canvas></div>`;
            const thumb = modalEl.querySelector('#plantCamCropThumb');
            if (thumb) {
                thumb.width = 120;
                thumb.height = 120;
                thumb.getContext('2d').drawImage(preview, 0, 0, preview.width, preview.height, 0, 0, 120, 120);
            }
        }
    }

    function updateCropBox() {
        const box = modalEl.querySelector('.plant-cam-crop-box');
        const preview = cropState.preview;
        if (!box || !preview) return;
        const rect = preview.getBoundingClientRect();
        const wrap = modalEl.querySelector('.plant-cam-crop-wrap');
        const wrapRect = wrap.getBoundingClientRect();
        const sx = rect.width / preview.width;
        const sy = rect.height / preview.height;
        box.style.left = (rect.left - wrapRect.left + cropState.x * sx) + 'px';
        box.style.top = (rect.top - wrapRect.top + cropState.y * sy) + 'px';
        box.style.width = cropState.w * sx + 'px';
        box.style.height = cropState.h * sy + 'px';
    }

    function exportCroppedImage(sourceCanvas, sx, sy, sw, sh) {
        const maxDim = 2048;
        const longest = Math.max(sw, sh, 1);
        const ratio = longest > maxDim ? maxDim / longest : 1;
        const outW = Math.max(1, Math.round(sw * ratio));
        const outH = Math.max(1, Math.round(sh * ratio));
        const out = document.createElement('canvas');
        out.width = outW;
        out.height = outH;
        const ctx = out.getContext('2d');
        ctx.imageSmoothingEnabled = true;
        ctx.imageSmoothingQuality = 'high';
        ctx.drawImage(sourceCanvas, sx, sy, sw, sh, 0, 0, outW, outH);
        return out;
    }

    function getProcessedBlob(callback) {
        if (!cropState || !capturedCanvas) {
            callback(null);
            return;
        }
        const factor = 1 / cropState.scale;
        const sx = Math.max(0, Math.round(cropState.x * factor));
        const sy = Math.max(0, Math.round(cropState.y * factor));
        const sw = Math.min(capturedCanvas.width - sx, Math.round(cropState.w * factor));
        const sh = Math.min(capturedCanvas.height - sy, Math.round(cropState.h * factor));
        if (sw < 32 || sh < 32) {
            callback(null);
            return;
        }
        const exported = exportCroppedImage(capturedCanvas, sx, sy, sw, sh);
        exported.toBlob(
            (blob) => callback(blob),
            'image/jpeg',
            0.95
        );
    }

    // ================= Биндинг событий =================

    function bindModalEvents() {
        modalEl.querySelectorAll('.plant-cam-shot-btn').forEach((btn) => {
            btn.addEventListener('click', () => applyShotTypeUI(btn.dataset.shot));
        });

        modalEl.querySelector('#plantCamGhostOpacity')?.addEventListener('input', (e) => {
            const ghost = modalEl.querySelector('.plant-cam-ar-ghost');
            if (ghost) ghost.style.opacity = e.target.value / 100;
        });

        modalEl.querySelector('#plantCamBtnNextGuide')?.addEventListener('click', async () => {
            showStep('camera');
            await startCamera();
        });

        modalEl.querySelector('#plantCamBtnCapture')?.addEventListener('click', () => {
            captureFrame();
        });

        modalEl.querySelector('#plantCamBtnRetake')?.addEventListener('click', async () => {
            showStep('camera');
            await startCamera();
        });

        modalEl.querySelector('#plantCamBtnUpload')?.addEventListener('click', () => {
            const btn = modalEl.querySelector('#plantCamBtnUpload');
            btn.disabled = true;
            btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Загрузка...';
            getProcessedBlob(async (blob) => {
                if (!blob) {
                    alert('Не удалось обработать фото. Попробуйте переснять.');
                    btn.disabled = false;
                    btn.innerHTML = '<i class="fas fa-check me-2"></i>Добавить фото';
                    return;
                }
                const isMain = modalEl.querySelector('#plantCamSetMain')?.checked;
                try {
                    const result = await options.upload(blob, isMain);
                    bootstrap.Modal.getInstance(modalEl).hide();
                    if (options.onSuccess) options.onSuccess(result);
                } catch (err) {
                    alert(err.message || 'Ошибка загрузки');
                }
                btn.disabled = false;
                btn.innerHTML = '<i class="fas fa-check me-2"></i>Добавить фото';
            });
        });

        modalEl.addEventListener('hidden.bs.modal', () => {
            stopCamera();
            if (window._plantCamHintInterval) clearInterval(window._plantCamHintInterval);
        });
    }

    function addAIStatusIndicator() {
        const cameraStep = modalEl.querySelector('[data-step="camera"]');
        if (cameraStep && !modalEl.querySelector('.plant-cam-ai-status')) {
            const statusDiv = document.createElement('div');
            statusDiv.className = 'plant-cam-ai-status';
            statusDiv.style.cssText = 'font-size: 11px; text-align: center; margin-top: 8px; padding: 4px; background: rgba(0,0,0,0.05); border-radius: 8px; display: none;';
            const alignBar = cameraStep.querySelector('.plant-cam-align-bar');
            if (alignBar) {
                alignBar.insertAdjacentElement('afterend', statusDiv);
            }
        }
    }

    // ================= Инициализация модального окна =================

    function ensureModal() {
        if (modalEl) return modalEl;
        const html = `
        <div class="modal fade plant-cam-modal" id="plantCameraModal" tabindex="-1">
            <div class="modal-dialog modal-dialog-centered modal-dialog-scrollable">
                <div class="modal-content">
                    <div class="modal-header border-0 pb-0">
                        <h5 class="modal-title"><i class="fas fa-camera-retro text-success me-2"></i>Сделать фото</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body pt-2">
                        <div class="plant-cam-step active" data-step="guide">
                            <p class="text-muted small mb-2">Выберите тип кадра — покажем эталон и подскажем лучший ракурс.</p>
                            <div class="plant-cam-shot-types">
                                ${Object.values(SHOT_TYPES).map((t) => `
                                    <button type="button" class="plant-cam-shot-btn${t.id === 'leaf' ? ' active' : ''}" data-shot="${t.id}">
                                        <img src="${svgToDataUrl(t.referenceSvg)}" alt="${t.label}">
                                        <small>${t.label}</small>
                                    </button>
                                `).join('')}
                            </div>
                            <div class="plant-cam-ref-compare">
                                <div class="plant-cam-ref-card">
                                    <span>Эталон</span>
                                    <img id="plantCamRefImage" src="${svgToDataUrl(SHOT_TYPES.leaf.referenceSvg)}" alt="Эталон">
                                </div>
                                <div class="plant-cam-ref-card">
                                    <span>Ваше фото</span>
                                    <div class="text-muted py-4 small">Сравнение после съёмки</div>
                                </div>
                            </div>
                            <ul class="plant-cam-tips"></ul>
                            <button type="button" class="btn btn-premium w-100 mt-3" id="plantCamBtnNextGuide">
                                <i class="fas fa-camera me-2"></i>Открыть камеру
                            </button>
                        </div>
                        <div class="plant-cam-step" data-step="camera">
                            <div class="plant-cam-viewport">
                                <video id="plantCamVideo" autoplay playsinline muted></video>
                                <div class="plant-cam-ar-overlay">
                                    <div class="plant-cam-ar-frame"></div>
                                    <div class="plant-cam-ar-corner tl"></div>
                                    <div class="plant-cam-ar-corner tr"></div>
                                    <div class="plant-cam-ar-corner bl"></div>
                                    <div class="plant-cam-ar-corner br"></div>
                                    <img class="plant-cam-ar-ghost" src="" alt="">
                                    <div class="plant-cam-ar-hint"></div>
                                </div>
                            </div>
                            <div class="plant-cam-opacity-row">
                                <span>Наложение эталона</span>
                                <input type="range" id="plantCamGhostOpacity" min="0" max="60" value="30">
                            </div>
                            <div class="plant-cam-align-bar"><div class="plant-cam-align-fill"></div></div>
                            <div class="plant-cam-align-label text-muted">Наведите камеру на объект</div>
                            <div class="plant-cam-ai-status" style="display: none;"></div>
                            <button type="button" class="btn btn-premium w-100 mt-3" id="plantCamBtnCapture">
                                <i class="fas fa-circle me-2"></i>Снять
                            </button>
                        </div>
                        <div class="plant-cam-step" data-step="crop">
                            <p class="small text-muted mb-2">Обрежьте кадр и примените нормализацию (свет/контраст) для диагностики.</p>
                            <div id="plantCamCropCompare" class="plant-cam-ref-compare mb-3"></div>
                            <div class="plant-cam-crop-wrap">
                                <canvas id="plantCamCropPreview"></canvas>
                                <div class="plant-cam-crop-box">
                                    <div class="plant-cam-crop-handle nw" data-handle="nw"></div>
                                    <div class="plant-cam-crop-handle ne" data-handle="ne"></div>
                                    <div class="plant-cam-crop-handle sw" data-handle="sw"></div>
                                    <div class="plant-cam-crop-handle se" data-handle="se"></div>
                                </div>
                            </div>
                            <div class="form-check mt-3">
                                <input class="form-check-input" type="checkbox" id="plantCamSetMain">
                                <label class="form-check-label" for="plantCamSetMain">Сделать главным фото</label>
                            </div>
                            <div class="d-flex gap-2 mt-3">
                                <button type="button" class="btn btn-outline-secondary flex-grow-1" id="plantCamBtnRetake">Переснять</button>
                                <button type="button" class="btn btn-premium flex-grow-1" id="plantCamBtnUpload">
                                    <i class="fas fa-check me-2"></i>Добавить фото
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>`;
        document.body.insertAdjacentHTML('beforeend', html);
        modalEl = document.getElementById('plantCameraModal');
        bindModalEvents();
        applyShotTypeUI('leaf');
        return modalEl;
    }

    const PlantPhotoCapture = {
        open(opts) {
            options = opts || {};
            ensureModal();
            showStep('guide');
            applyShotTypeUI('leaf');
            modalEl.querySelector('#plantCamSetMain').checked = !!opts.setMainDefault;
            new bootstrap.Modal(modalEl).show();
        },
    };

    global.PlantPhotoCapture = PlantPhotoCapture;
})(window);