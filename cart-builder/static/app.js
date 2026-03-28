// Cart Builder GUI — Frontend Logic

const API = '';
let currentEditId = null;

// --- DOM refs ---
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const fileGrid = document.getElementById('file-grid');
const pattern0 = document.getElementById('pattern0-manifest');
const cartNameInput = document.getElementById('cart-name');
const buildBtn = document.getElementById('build-btn');
const progressBar = document.getElementById('progress-bar');
const progressFill = document.getElementById('progress-fill');
const progressText = document.getElementById('progress-text');
const searchPanel = document.getElementById('search-panel');
const searchInput = document.getElementById('search-input');
const searchBtn = document.getElementById('search-btn');
const searchResults = document.getElementById('search-results');
const deploySection = document.getElementById('deploy-section');
const deployBtn = document.getElementById('deploy-btn');
const deployStatus = document.getElementById('deploy-status');
const modalOverlay = document.getElementById('modal-overlay');
const modalFileName = document.getElementById('modal-file-name');
const modalOwner = document.getElementById('modal-owner');
const modalDesc = document.getElementById('modal-desc');
const modalTags = document.getElementById('modal-tags');
const statusFiles = document.getElementById('status-files');
const statusChunks = document.getElementById('status-chunks');

// --- File type icons ---
const ICONS = {
    pdf: '\u{1F4D1}', docx: '\u{1F4C4}', doc: '\u{1F4C4}',
    xlsx: '\u{1F4CA}', xls: '\u{1F4CA}',
    md: '\u{1F4DD}', txt: '\u{1F4C3}', rtf: '\u{1F4C4}',
};

function getIcon(type) {
    return ICONS[type] || '\u{1F4C1}';
}

function formatSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

// --- Drop zone ---
dropZone.addEventListener('click', () => fileInput.click());

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    if (e.dataTransfer.files.length) uploadFiles(e.dataTransfer.files);
});

fileInput.addEventListener('change', () => {
    if (fileInput.files.length) uploadFiles(fileInput.files);
    fileInput.value = '';
});

// --- Upload ---
async function uploadFiles(fileList) {
    const form = new FormData();
    for (const f of fileList) form.append('files[]', f);

    dropZone.querySelector('h2').textContent = 'Uploading...';
    try {
        const resp = await fetch(API + '/upload', { method: 'POST', body: form });
        const data = await resp.json();
        if (data.files) {
            data.files.forEach(f => addFileCard(f, false));
            refreshPattern0();
        }
    } catch (err) {
        alert('Upload failed: ' + err.message);
    }
    dropZone.querySelector('h2').textContent = 'Drop files here or click to browse';
}

// --- File cards ---
function addFileCard(file, fromCart) {
    const card = document.createElement('div');
    card.className = 'file-card' + (fromCart ? ' from-cart' : '') + (file._removed ? ' removed' : '');
    card.dataset.id = file.id;
    const badge = fromCart ? '<span class="cart-badge">in cart</span>' : '<span class="cart-badge new-badge">new</span>';
    const safeName = file.name.replace(/'/g, "\\'").replace(/\\/g, '\\\\');
    card.innerHTML = `
        <button class="delete-btn" onclick="removeFile('${file.id}')" title="Remove">\u00D7</button>
        <div class="file-icon">${getIcon(file.type)}</div>
        <div class="file-name">${file.name} ${badge}</div>
        <div class="file-meta">${file.type.toUpperCase()} \u2022 ${formatSize(file.size)} \u2022 ${file.chunks} chunks</div>
        <div class="file-preview">${file.preview}</div>
        <div class="file-card-actions">
            <button class="edit-btn" onclick="openMetadata('${file.id}', '${safeName}')">Metadata</button>
            <button class="edit-btn" onclick="replaceFile('${file.id}')">Replace</button>
        </div>
    `;
    fileGrid.appendChild(card);
    updateStatus();
}

// Hidden file input for replace
const replaceInput = document.createElement('input');
replaceInput.type = 'file';
replaceInput.accept = '.pdf,.docx,.doc,.xlsx,.xls,.md,.txt,.rtf';
replaceInput.hidden = true;
document.body.appendChild(replaceInput);
let replacingFileId = null;

function replaceFile(fileId) {
    replacingFileId = fileId;
    replaceInput.click();
}

replaceInput.addEventListener('change', async () => {
    if (!replaceInput.files.length || !replacingFileId) return;
    const form = new FormData();
    form.append('files[]', replaceInput.files[0]);
    form.append('replace_id', replacingFileId);

    try {
        const resp = await fetch(API + '/replace', { method: 'POST', body: form });
        const data = await resp.json();
        if (data.file) {
            // Remove old card, add new one
            const oldCard = document.querySelector(`.file-card[data-id="${replacingFileId}"]`);
            if (oldCard) oldCard.remove();
            addFileCard(data.file, false);
            refreshPattern0();
        }
    } catch (err) {
        alert('Replace failed: ' + err.message);
    }
    replaceInput.value = '';
    replacingFileId = null;
});

function removeFile(fileId) {
    const card = document.querySelector(`.file-card[data-id="${fileId}"]`);
    if (!card) return;

    if (card.classList.contains('removed')) {
        // Undo removal
        card.classList.remove('removed');
        fetch(API + '/restore/' + fileId, { method: 'POST' });
    } else {
        // Mark as removed (strikethrough, but keep visible so they can undo)
        card.classList.add('removed');
        fetch(API + '/remove/' + fileId, { method: 'POST' });
    }
    refreshPattern0();
    updateStatus();
}


// --- Metadata modal ---
function openMetadata(fileId, fileName) {
    currentEditId = fileId;
    modalFileName.textContent = fileName;
    modalOwner.value = '';
    modalDesc.value = '';
    modalTags.value = '';
    modalOverlay.classList.add('active');
}

function closeModal() {
    modalOverlay.classList.remove('active');
    currentEditId = null;
}

async function saveMetadata() {
    if (!currentEditId) return;
    await fetch(API + '/metadata', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            file_id: currentEditId,
            owner: modalOwner.value,
            description: modalDesc.value,
            tags: modalTags.value.split(',').map(t => t.trim()).filter(Boolean),
        }),
    });
    closeModal();
    refreshPattern0();
}

modalOverlay.addEventListener('click', (e) => {
    if (e.target === modalOverlay) closeModal();
});

// --- Pattern 0 ---
async function refreshPattern0() {
    const name = cartNameInput.value || 'hackathon-cart';
    const resp = await fetch(API + '/pattern0?name=' + encodeURIComponent(name));
    const data = await resp.json();
    let manifest = `Cart: ${data.cart_name}\n`;
    manifest += `Files: ${data.file_count} | Chunks: ${data.total_chunks}\n`;
    manifest += `Created: ${data.created}\n\n`;
    data.files.forEach(f => {
        manifest += `  ${f.name} (${f.chunks} chunks)`;
        if (f.owner) manifest += ` [${f.owner}]`;
        manifest += '\n';
    });
    pattern0.textContent = manifest;
    updateStatus();
}

// --- Build ---
buildBtn.addEventListener('click', async () => {
    const name = cartNameInput.value || 'hackathon-cart';
    buildBtn.disabled = true;
    buildBtn.textContent = 'Building...';
    progressBar.classList.add('active');
    progressText.classList.add('active');
    searchPanel.classList.remove('active');
    deploySection.classList.remove('active');

    await fetch(API + '/build', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cart_name: name }),
    });

    pollBuild();
});

async function pollBuild() {
    const resp = await fetch(API + '/build/status');
    const state = await resp.json();

    progressFill.style.width = (state.progress * 100) + '%';
    progressText.textContent = `${state.chunks_done}/${state.chunks_total} chunks \u2022 ${(state.elapsed_ms / 1000).toFixed(1)}s`;

    if (state.status === 'building') {
        setTimeout(pollBuild, 500);
    } else if (state.status === 'done') {
        buildBtn.textContent = 'Cart Built!';
        progressText.textContent += ` \u2022 ${state.cart_size_mb} MB`;
        refreshCarts();
        searchPanel.classList.add('active');
        deploySection.classList.add('active');
        setTimeout(() => {
            buildBtn.disabled = false;
            buildBtn.textContent = 'Rebuild Cart';
        }, 3000);
    } else if (state.status === 'error') {
        buildBtn.textContent = 'Build Failed';
        progressText.textContent = 'Error: ' + state.error;
        buildBtn.disabled = false;
        setTimeout(() => { buildBtn.textContent = 'Build Cart'; }, 3000);
    }
}

// --- Search ---
searchBtn.addEventListener('click', doSearch);
searchInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') doSearch();
});

async function doSearch() {
    const query = searchInput.value.trim();
    if (!query) return;
    searchBtn.disabled = true;
    searchBtn.textContent = 'Searching...';

    try {
        const resp = await fetch(API + '/search', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query, top_k: 5 }),
        });
        const data = await resp.json();
        renderResults(data.results || []);
    } catch (err) {
        searchResults.innerHTML = '<div class="search-result"><div class="result-text">Search failed: ' + err.message + '</div></div>';
    }
    searchBtn.disabled = false;
    searchBtn.textContent = 'Search';
}

function renderResults(results) {
    if (!results.length) {
        searchResults.innerHTML = '<div class="search-result"><div class="result-text">No results found.</div></div>';
        return;
    }
    searchResults.innerHTML = results.map(r => `
        <div class="search-result">
            <div class="result-header">
                <span class="result-source">#${r.rank} \u2014 ${r.source}</span>
                <span class="result-score">${(r.score * 100).toFixed(1)}%</span>
            </div>
            <div class="result-text" onclick="toggleExpand(this)">${escapeHtml(r.text)}</div>
            <div class="expand-hint" onclick="toggleExpand(this.previousElementSibling)">Click to expand</div>
        </div>
    `).join('');
}

// --- Deploy ---
deployBtn.addEventListener('click', async () => {
    deployBtn.disabled = true;
    deployBtn.textContent = 'Deploying...';
    deployStatus.className = 'deploy-status';
    deployStatus.textContent = '';

    try {
        const resp = await fetch(API + '/deploy', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ target: '137.184.227.79:8040' }),
        });
        const data = await resp.json();
        if (data.deployed) {
            deployStatus.className = 'deploy-status success';
            deployStatus.textContent = 'Deployed! Cart: ' + data.cart_name;
        } else {
            deployStatus.className = 'deploy-status error';
            deployStatus.textContent = 'Failed: ' + data.error;
        }
    } catch (err) {
        deployStatus.className = 'deploy-status error';
        deployStatus.textContent = 'Deploy error: ' + err.message;
    }
    deployBtn.disabled = false;
    deployBtn.textContent = 'Upload to Server';
});

// --- Status bar ---
function updateStatus() {
    const cards = document.querySelectorAll('.file-card');
    statusFiles.textContent = cards.length + ' files';
    // We'll update chunks from pattern0 refresh
    fetch(API + '/pattern0?name=' + encodeURIComponent(cartNameInput.value || 'hackathon-cart'))
        .then(r => r.json())
        .then(d => { statusChunks.textContent = d.total_chunks + ' chunks'; });
}

function toggleExpand(el) {
    el.classList.toggle('expanded');
    const hint = el.nextElementSibling;
    if (hint && hint.classList.contains('expand-hint')) {
        hint.textContent = el.classList.contains('expanded') ? 'Click to collapse' : 'Click to expand';
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// --- My Carts ---
const cartsList = document.getElementById('carts-list');
const breadcrumbEl = document.getElementById('my-carts-breadcrumb');
const folderInput = document.getElementById('folder-input');
let currentPath = '';  // empty = show saved folders overview
let allFolders = [];

function esc(s) {
    return s.replace(/\\/g, '\\\\').replace(/'/g, "\\'");
}

async function refreshCarts() {
    const url = currentPath
        ? API + '/carts?path=' + encodeURIComponent(currentPath)
        : API + '/carts';
    const resp = await fetch(url);
    const data = await resp.json();
    allFolders = data.folders || [];

    renderBreadcrumb(data.current_path || '');
    renderCartsList(data.carts || [], data.subdirs || [], data.docs || []);
}

function renderBreadcrumb(fullPath) {
    if (!fullPath) {
        breadcrumbEl.innerHTML = '<span class="breadcrumb-root breadcrumb-active">My Carts</span>';
        return;
    }

    // Split path into clickable segments
    // e.g. C:\hackathon-2026-03-29\cart-builder\built_carts
    let parts = [];
    // Handle drive letter on Windows
    let remaining = fullPath;
    const driveMatch = remaining.match(/^([A-Z]:\\)/i);
    if (driveMatch) {
        parts.push({ name: driveMatch[1], path: driveMatch[1] });
        remaining = remaining.slice(driveMatch[1].length);
    }
    const segments = remaining.split(/[\\/]/).filter(Boolean);
    for (let i = 0; i < segments.length; i++) {
        const partPath = (parts.length > 0 ? parts[0].path : '') + segments.slice(0, i + 1).join('\\');
        parts.push({ name: segments[i], path: partPath });
    }

    let html = `<span class="breadcrumb-root" onclick="navigateTo('')">My Carts</span>`;
    for (const p of parts) {
        html += `<span class="breadcrumb-sep">\u203A</span>`;
        html += `<span class="breadcrumb-segment" onclick="navigateTo('${esc(p.path)}')">${p.name}</span>`;
    }
    breadcrumbEl.innerHTML = html;
}

function renderCartsList(carts, subdirs, docs) {
    let html = '';

    // At root: show saved folders as navigable starred items
    if (!currentPath && allFolders.length) {
        html += allFolders.map(f => `
            <div class="cart-item subdir-item" onclick="navigateTo('${esc(f)}')">
                <div class="cart-info">
                    <span class="folder-icon">\u{2B50}</span>
                    <span class="subdir-name">${f}</span>
                </div>
                <div class="cart-actions">
                    <button class="btn-small" onclick="event.stopPropagation(); removeSavedFolder('${esc(f)}')">\u00D7</button>
                </div>
            </div>
        `).join('');
    }

    // Show subdirectories
    if (subdirs.length) {
        html += subdirs.map(d => `
            <div class="cart-item subdir-item" onclick="navigateTo('${esc(d.path)}')">
                <div class="cart-info">
                    <span class="folder-icon">\u{1F4C1}</span>
                    <span class="subdir-name">${d.name}</span>
                </div>
            </div>
        `).join('');
    }

    // Show carts
    if (carts.length) {
        html += carts.map(c => `
            <div class="cart-item">
                <div class="cart-info">
                    <span class="cart-name" ondblclick="loadCartForSearch('${esc(c.path)}')">${c.name}</span>
                    <span class="cart-meta">${c.passages} passages \u2022 ${c.size_mb} MB \u2022 ${c.modified}</span>
                </div>
                <div class="cart-actions">
                    <button class="btn-small" onclick="loadCartForSearch('${esc(c.path)}')">Open</button>
                </div>
            </div>
        `).join('');
    }

    // Show ingestable documents
    if (docs && docs.length) {
        html += docs.map(d => `
            <div class="cart-item doc-item">
                <div class="cart-info">
                    <span class="folder-icon">${getIcon(d.type)}</span>
                    <span class="doc-name">${d.name}</span>
                    <span class="cart-meta">${d.type.toUpperCase()} \u2022 ${formatSize(d.size)}</span>
                </div>
                <div class="cart-actions">
                    <button class="btn-small btn-add-doc" onclick="ingestDoc('${esc(d.path)}')">+ Add to cart</button>
                </div>
            </div>
        `).join('');
    }

    if (!html) {
        html = '<span class="no-carts">No carts, folders, or documents here.</span>';
    }

    cartsList.innerHTML = html;
}

async function ingestDoc(path) {
    const resp = await fetch(API + '/ingest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path }),
    });
    const data = await resp.json();
    if (data.error) {
        alert('Ingest failed: ' + data.error);
        return;
    }
    addFileCard(data.file, false);
    refreshPattern0();
    // Scroll up to show the new card
    fileGrid.scrollIntoView({ behavior: 'smooth' });
}

function navigateTo(path) {
    currentPath = path;
    refreshCarts();
}

async function addFolder() {
    const folder = folderInput.value.trim();
    if (!folder) return;
    const resp = await fetch(API + '/cart_folders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ folder }),
    });
    const data = await resp.json();
    if (data.error) {
        alert(data.error);
        return;
    }
    folderInput.value = '';
    currentPath = folder;
    refreshCarts();
}

async function removeSavedFolder(folder) {
    await fetch(API + '/cart_folders', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ folder }),
    });
    refreshCarts();
}

// Folder browser for adding new saved folders
const folderBrowser = document.getElementById('folder-browser');
const browserPath = document.getElementById('browser-path');
const browserList = document.getElementById('browser-list');

async function openBrowse() {
    folderBrowser.classList.toggle('active');
    if (folderBrowser.classList.contains('active')) {
        browseFolderTo('');
    }
}

async function browseFolderTo(path) {
    const resp = await fetch(API + '/browse?path=' + encodeURIComponent(path));
    const data = await resp.json();
    if (data.error) return;

    if (data.is_root) {
        browserPath.innerHTML = '<span>Select a drive:</span>';
        browserList.innerHTML = data.dirs.map(d =>
            `<div class="browser-item" onclick="browseFolderTo('${esc(d)}')">\u{1F4C1} ${d}</div>`
        ).join('');
    } else {
        browserPath.innerHTML = `<span>${data.path}</span><span class="browser-select" onclick="selectBrowsedFolder('${esc(data.path)}')">Save this folder</span>`;
        let items = '';
        if (data.parent !== null) {
            items += `<div class="browser-item parent-dir" onclick="browseFolderTo('${esc(data.parent)}')">\u2190 ..</div>`;
        }
        items += data.dirs.map(d => {
            const full = data.path + '\\' + d;
            return `<div class="browser-item" onclick="browseFolderTo('${esc(full)}')">\u{1F4C1} ${d}</div>`;
        }).join('');
        browserList.innerHTML = items || '<div class="browser-item" style="color:var(--text-dim)">(empty)</div>';
    }
}

function selectBrowsedFolder(folder) {
    folderInput.value = folder;
    folderBrowser.classList.remove('active');
    addFolder();
}

let loadedCartName = null;

async function loadCartForSearch(cartPath) {
    const resp = await fetch(API + '/load_cart', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cart_path: cartPath }),
    });
    const data = await resp.json();
    if (!data.ok) return;

    // Clear existing file cards and repopulate from cart
    fileGrid.innerHTML = '';
    loadedCartName = data.cart_name;
    cartNameInput.value = data.cart_name;

    // Show a banner indicating we're editing an existing cart
    showCartBanner(data.cart_name, data.total_passages);

    // Add file cards for each source in the cart
    data.files.forEach(f => {
        addFileCard(f, true);
    });

    // Update build button to reflect editing mode
    buildBtn.textContent = 'Update Cart';
    buildBtn.disabled = false;

    refreshPattern0();
    searchPanel.classList.add('active');
    searchInput.focus();
}

function showCartBanner(name, passages) {
    let banner = document.getElementById('cart-banner');
    if (!banner) {
        banner = document.createElement('div');
        banner.id = 'cart-banner';
        dropZone.parentNode.insertBefore(banner, dropZone);
    }
    banner.className = 'cart-banner active';
    banner.innerHTML = `Editing cart: <strong>${name}</strong> (${passages} passages) &mdash; <span class="banner-hint">Drop more files to add, or click \u00D7 on a file to remove it</span> <button class="btn-small banner-close" onclick="closeCart()">Close cart</button>`;
}

function closeCart() {
    loadedCartName = null;
    fileGrid.innerHTML = '';
    const banner = document.getElementById('cart-banner');
    if (banner) banner.classList.remove('active');
    cartNameInput.value = 'hackathon-demo';
    buildBtn.textContent = 'Build Cart';
    buildBtn.disabled = false;
    searchPanel.classList.remove('active');
    refreshPattern0();
    updateStatus();
}

// Init
cartNameInput.addEventListener('input', refreshPattern0);
refreshCarts();
