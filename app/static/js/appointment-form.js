// ── 1. Búsqueda de paciente en tiempo real ────────────────
const searchInput   = document.getElementById('patientSearch');
const resultsDiv    = document.getElementById('patientResults');
const selectedDiv   = document.getElementById('selectedPatient');
const patientSelect = document.getElementById('patient_id');
let searchTimeout;

// Fuente de datos — pacientes precargados desde Jinja2
// (Se inyectan como JSON en el template para evitar AJAX extra)
const ALL_PATIENTS = JSON.parse(
  document.getElementById('patientsJson').textContent
);

function showResults(term) {
  const filtered = term.length === 0
    ? ALL_PATIENTS.slice(0, 8)   // muestra los primeros 8 al hacer foco
    : ALL_PATIENTS.filter(p =>
        p.name.toLowerCase().includes(term) ||
        p.phone.includes(term)
      ).slice(0, 8);

  resultsDiv.innerHTML = filtered.length
    ? filtered.map(p => `
        <button type="button" class="list-group-item list-group-item-action py-2 px-3"
                onclick="selectPatient(${p.id}, '${p.name.replace(/'/g, "\\'")}')"
                style="cursor:pointer">
          <div class="d-flex align-items-center gap-2">
            <div class="rounded-circle d-flex align-items-center justify-content-center"
                 style="width:32px;height:32px;background:#e2f4f1;color:#0F6E56;font-size:13px;font-weight:600;flex-shrink:0">
              ${p.name.charAt(0).toUpperCase()}
            </div>
            <div>
              <div class="fw-medium text-dark" style="font-size:14px">${p.name}</div>
              <div class="text-muted" style="font-size:12px">${p.phone || 'Sin teléfono'}</div>
            </div>
          </div>
        </button>`).join('')
    : '<div class="list-group-item text-muted py-3 text-center"><i class="ti ti-user-off me-1"></i>Sin resultados</div>';
  resultsDiv.style.display = 'block';
}

searchInput.addEventListener('focus', () => {
  showResults(searchInput.value.trim().toLowerCase());
});

searchInput.addEventListener('input', () => {
  clearTimeout(searchTimeout);
  searchTimeout = setTimeout(() => {
    showResults(searchInput.value.trim().toLowerCase());
  }, 150);
});

// Cerrar al hacer clic fuera
document.addEventListener('click', (e) => {
  if (!searchInput.contains(e.target) && !resultsDiv.contains(e.target)) {
    resultsDiv.style.display = 'none';
  }
});

function selectPatient(id, name) {
  patientSelect.value = id;
  searchInput.style.display  = 'none';
  resultsDiv.style.display   = 'none';
  selectedDiv.classList.remove('d-none');
  document.getElementById('selectedName').textContent = name;
}

function clearPatient() {
  patientSelect.value = '';
  searchInput.style.display  = 'block';
  searchInput.value          = '';
  selectedDiv.classList.add('d-none');
}

// ── 2. Preview de hora de fin ─────────────────────────────
const dtInput  = document.getElementById('dateTimeInput');
const durSel   = document.getElementById('durationSelect');
const preview  = document.getElementById('endTimePreview');

function updateEndTime() {
  if (!dtInput.value) { preview.textContent = ''; return; }
  const start = new Date(dtInput.value);
  const end   = new Date(start.getTime() + durSel.value * 60000);
  preview.textContent = `Finaliza: ${end.toLocaleTimeString('es', {hour:'2-digit',minute:'2-digit'})}`;
}

dtInput.addEventListener('change', updateEndTime);
durSel.addEventListener('change', updateEndTime);

// ── 3. Duración sugerida según tratamiento ────────────────
const TREATMENT_DURATION = {
  consulta_general: 30, limpieza: 45, extraccion: 60,
  endodoncia: 90, ortodoncia: 60, implante: 120,
  blanqueamiento: 90, radiografia: 15, otro: 30
};

document.getElementById('treatmentSelect').addEventListener('change', (e) => {
  const suggested = TREATMENT_DURATION[e.target.value];
  if (suggested) durSel.value = suggested;
  updateEndTime();
});