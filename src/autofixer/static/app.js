document.addEventListener('DOMContentLoaded', () => {
    const codeInput      = document.getElementById('code-input');
    const codeOutput     = document.getElementById('code-output');
    const runBtn         = document.getElementById('run-btn');
    const clearBtn       = document.getElementById('clear-btn');
    const copyBtn        = document.getElementById('copy-btn');
    const downloadBtn    = document.getElementById('download-btn');
    const downloadLogBtn = document.getElementById('download-log-btn');
    const fileUpload     = document.getElementById('file-upload');
    const modelSelect    = document.getElementById('model-select');
    const loaderModal    = document.getElementById('loader-modal');

    const errorsTableBody        = document.querySelector('#errors-table tbody');
    const optimizationsTableBody = document.querySelector('#optimizations-table tbody');
    const tabButtons             = document.querySelectorAll('.tab-btn');
    const tabContents            = document.querySelectorAll('.tab-content');

    let currentFileName = 'code.py';
    let lastResult      = null;  // Stores the last analysis result for log download

    // ── File Upload ────────────────────────────────────────────────────────
    fileUpload.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            currentFileName = file.name;
            const reader = new FileReader();
            reader.onload = (event) => { codeInput.value = event.target.result; };
            reader.readAsText(file);
        }
    });

    // ── Clear Code ─────────────────────────────────────────────────────────
    clearBtn.addEventListener('click', () => {
        codeInput.value  = '';
        currentFileName  = 'code.py';
        fileUpload.value = '';
    });

    // ── Copy Fixed Code ────────────────────────────────────────────────────
    copyBtn.addEventListener('click', () => {
        const codeText = codeOutput.textContent;
        const placeholder = '# Fixed code will appear here after running analysis...';
        if (codeText && codeText !== placeholder) {
            navigator.clipboard.writeText(codeText);
            const orig = copyBtn.innerHTML;
            copyBtn.innerHTML = '<i class="fa-solid fa-check"></i> Copied!';
            copyBtn.style.borderColor = 'var(--success)';
            copyBtn.style.color = 'var(--success)';
            setTimeout(() => {
                copyBtn.innerHTML = orig;
                copyBtn.style.borderColor = '';
                copyBtn.style.color = '';
            }, 2000);
        }
    });

    // ── Download Fixed .py ─────────────────────────────────────────────────
    downloadBtn.addEventListener('click', () => {
        const codeText = codeOutput.textContent;
        const placeholder = '# Fixed code will appear here after running analysis...';
        if (codeText && codeText !== placeholder) {
            const blob = new Blob([codeText], { type: 'text/plain' });
            const url  = URL.createObjectURL(blob);
            const a    = document.createElement('a');

            const nameParts  = currentFileName.split('.');
            const ext        = nameParts.pop();
            const baseName   = nameParts.join('.');
            const outputName = `${baseName || 'code'}_fixed.${ext || 'py'}`;

            a.href = url;
            a.download = outputName;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }
    });

    // ── Download Log Report ────────────────────────────────────────────────
    downloadLogBtn.addEventListener('click', () => {
        if (!lastResult) {
            alert('Run an analysis first to generate a log report.');
            return;
        }

        const now  = new Date();
        const ts   = now.toLocaleString();
        const sep  = '='.repeat(80);
        const sep2 = '-'.repeat(30);

        let log = '';
        log += sep + '\n';
        log += 'PYTHON CODE ANALYZER & OPTIMIZER REPORT\n';
        log += `Timestamp : ${ts}\n`;
        log += `Source    : ${currentFileName}\n`;
        log += sep + '\n\n';

        // Errors
        log += '1. IDENTIFIED ERRORS & FIXES\n';
        log += sep2 + '\n';
        if (lastResult.errors && lastResult.errors.length > 0) {
            lastResult.errors.forEach(err => {
                const lineStr = err.line ? `Line ${err.line}: ` : '';
                const sev     = `[${(err.severity || 'ERROR').toUpperCase()}] `;
                log += `- ${sev}${lineStr}${err.description || ''}\n`;
                log += `  Fix: ${err.fix || ''}\n\n`;
            });
        } else {
            log += 'No bugs or syntax errors were identified.\n\n';
        }

        // Optimizations
        log += '2. OPTIMIZATION ADVICE\n';
        log += sep2 + '\n';
        if (lastResult.optimizations && lastResult.optimizations.length > 0) {
            lastResult.optimizations.forEach(opt => {
                log += `- Suggestion : ${opt.description || ''}\n`;
                log += `  Rationale  : ${opt.rationale || ''}\n`;
                if (opt.complexity_before && opt.complexity_after) {
                    log += `  Complexity : ${opt.complexity_before} -> ${opt.complexity_after}\n`;
                }
                log += '\n';
            });
        } else {
            log += 'No optimization opportunities identified.\n\n';
        }

        log += sep + '\n';

        const blob = new Blob([log], { type: 'text/plain' });
        const url  = URL.createObjectURL(blob);
        const a    = document.createElement('a');

        const nameParts = currentFileName.split('.');
        nameParts.pop();
        const baseName = nameParts.join('.') || 'code';
        a.href     = url;
        a.download = `${baseName}_analysis_log.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    });

    // ── Tab Switching ──────────────────────────────────────────────────────
    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            tabButtons.forEach(b  => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById(btn.getAttribute('data-tab')).classList.add('active');
        });
    });

    // ── Run Analysis ───────────────────────────────────────────────────────
    runBtn.addEventListener('click', async () => {
        const code = codeInput.value;
        if (!code.trim()) {
            alert('Please enter or upload some Python code first.');
            return;
        }

        loaderModal.style.display = 'flex';

        try {
            const response = await fetch('/api/analyze', {
                method  : 'POST',
                headers : { 'Content-Type': 'application/json' },
                body    : JSON.stringify({ code, model: modelSelect.value })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Server error during analysis');
            }

            const data = await response.json();
            lastResult = data;
            renderResults(data);

            // Auto-switch to analysis tab after run
            tabButtons.forEach(b  => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            document.querySelector('[data-tab="fixed-code-tab"]').classList.add('active');
            document.getElementById('fixed-code-tab').classList.add('active');

        } catch (error) {
            alert(`Analysis failed: ${error.message}`);
        } finally {
            loaderModal.style.display = 'none';
        }
    });

    // ── Render Results ─────────────────────────────────────────────────────
    function renderResults(data) {
        // Fixed code
        codeOutput.textContent = data.fixed_code || '# No changes were required.';

        // Errors table
        errorsTableBody.innerHTML = '';
        if (data.errors && data.errors.length > 0) {
            data.errors.forEach(err => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td style="font-weight:600;color:var(--text-secondary);">${err.line || 'N/A'}</td>
                    <td><span class="badge ${getSeverityClass(err.severity)}">${(err.severity || 'ERROR').toUpperCase()}</span></td>
                    <td>${err.description || ''}</td>
                    <td style="color:var(--success);font-family:var(--font-mono);font-size:0.75rem;">${err.fix || ''}</td>
                `;
                errorsTableBody.appendChild(tr);
            });
        } else {
            errorsTableBody.innerHTML = `
                <tr>
                    <td colspan="4" class="empty-state" style="color:var(--success);">
                        <i class="fa-solid fa-circle-check"></i> No syntax bugs or logical errors found!
                    </td>
                </tr>`;
        }

        // Optimizations table
        optimizationsTableBody.innerHTML = '';
        if (data.optimizations && data.optimizations.length > 0) {
            data.optimizations.forEach(opt => {
                const cx = (opt.complexity_before && opt.complexity_after)
                    ? `<code style="color:var(--danger);">${opt.complexity_before}</code> &rarr; <code style="color:var(--success);">${opt.complexity_after}</code>`
                    : '<span style="color:var(--text-muted);">N/A</span>';
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td style="font-weight:600;color:var(--accent-cyan);">${opt.description || ''}</td>
                    <td>${opt.rationale || ''}</td>
                    <td style="white-space:nowrap;">${cx}</td>
                `;
                optimizationsTableBody.appendChild(tr);
            });
        } else {
            optimizationsTableBody.innerHTML = `
                <tr>
                    <td colspan="3" class="empty-state">
                        No optimization suggestions available. Your code is already highly optimized.
                    </td>
                </tr>`;
        }
    }

    function getSeverityClass(severity) {
        if (!severity) return 'badge-danger';
        const s = severity.toLowerCase();
        if (s.includes('critical') || s.includes('bug') || s.includes('error')) return 'badge-danger';
        if (s.includes('warn') || s.includes('style') || s.includes('performance')) return 'badge-warning';
        return 'badge-info';
    }
});
