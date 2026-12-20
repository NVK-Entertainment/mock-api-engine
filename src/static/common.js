window.App = (() => {
  'use strict';

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

  const el = (tag, props = {}, text) => {
    const node = Object.assign(document.createElement(tag), props);
    if (text !== undefined) node.textContent = text;
    return node;
  };

  function toast(text, kind = 'success') {
    const el = document.createElement('div');
    el.className = `alert alert-${kind === 'error' ? 'danger' : 'dark'} shadow-sm py-2 px-3 mb-2`;
    el.textContent = text;
    $('#toasts').append(el);
    setTimeout(() => el.remove(), kind === 'error' ? 6000 : 2500);
  }

  function flash(text) {
    try { sessionStorage.setItem('flash', text); } catch { /* хранилище недоступно */ }
  }
  function reload() { window.__leaving = true; location.reload(); }
  function go(url) { window.__leaving = true; location.assign(url); }

  function formatDetail(detail) {
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail)) {
      return detail.map((d) => {
        const loc = (d.loc || []).filter((p) => p !== 'body').join('.');
        return loc ? `${loc}: ${d.msg}` : d.msg;
      }).join('; ');
    }
    return null;
  }

  class ApiError extends Error {
    constructor(status, message) {
      super(message);
      this.status = status;
    }
  }

  async function api(method, url, body) {
    let res;
    try {
      res = await fetch(url, {
        method,
        headers: body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
        body: body !== undefined ? JSON.stringify(body) : undefined,
      });
    } catch {
      throw new ApiError(0, 'Нет связи с сервером. Проверьте, что бэкенд запущен.');
    }
    if (!res.ok) {
      let message = `Ошибка ${res.status}`;
      try { message = formatDetail((await res.json()).detail) || message; } catch { /* тело не JSON */ }
      throw new ApiError(res.status, message);
    }
    return res.status === 204 ? null : res.json();
  }

  try {
    const msg = sessionStorage.getItem('flash');
    if (msg) { sessionStorage.removeItem('flash'); toast(msg); }
  } catch { /* ignore */ }

  // ---------- общее модальное окно (#actionModal) ----------

  const modalEl = $('#actionModal');
  const modal = modalEl ? bootstrap.Modal.getOrCreateInstance(modalEl) : null;
  const form = $('#actionForm');
  const body = $('#actionBody');
  const confirmBtn = $('#actionConfirm');
  let current = null;

  /**
   * title, confirm — тексты; danger — красная кнопка;
   * build(body) наполняет тело окна и возвращает { valid(), run() }.
   */
  function openActionModal({ title, confirm, danger, build }) {
    $('#actionModalTitle').textContent = title;
    confirmBtn.textContent = confirm;
    confirmBtn.className = `btn ${danger ? 'btn-danger' : 'btn-primary'}`;
    body.replaceChildren();
    current = build(body);
    const sync = () => { confirmBtn.disabled = !current.valid(); };
    body.oninput = body.onchange = sync;
    sync();
    modal.show();
  }

  if (modalEl) {
    modalEl.addEventListener('shown.bs.modal', () => {
      const first = $('input, select', body);
      if (first) first.focus();
    });

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!current || confirmBtn.disabled) return;
      confirmBtn.disabled = true;
      try {
        await current.run();
      } catch (err) {
        toast(err.message, 'error');
        confirmBtn.disabled = !current.valid();
      }
    });
  }

  function textField(label, value, hint) {
    const input = el('input', { className: 'form-control', id: 'modal-field', value: value || '', maxLength: 32 });
    body.append(el('label', { className: 'form-label small fw-semibold text-body-secondary', htmlFor: 'modal-field' }, label), input);
    if (hint) body.append(el('div', { className: 'form-text' }, hint));
    return input;
  }

  // ---------- импорт из JSON ----------

  async function importFile(file) {
    const data = new FormData();
    data.append('file', file);
    let res;
    try {
      res = await fetch('/api/v1/management/file/import', { method: 'POST', body: data });
    } catch {
      throw new ApiError(0, 'Нет связи с сервером. Проверьте, что бэкенд запущен.');
    }
    if (!res.ok) {
      let message = `Ошибка ${res.status}`;
      try { message = formatDetail((await res.json()).detail) || message; } catch { /* тело не JSON */ }
      throw new ApiError(res.status, message);
    }
    return res.json(); // ImportReport
  }

  function reportSummary(report) {
    const parts = [];
    if (report.created_projects.length) parts.push(`проектов создано: ${report.created_projects.length}`);
    if (report.created_endpoints.length) parts.push(`эндпоинтов создано: ${report.created_endpoints.length}`);
    if (report.skipped_endpoints.length) parts.push(`пропущено как уже существующие: ${report.skipped_endpoints.length}`);
    return parts.length ? parts.join(', ') : 'в файле не нашлось новых данных';
  }

  // Подключает выбор файла (input[type=file]) к загрузке на бэкенд и отчёту об импорте.
  function bindImportInput(input) {
    if (!input) return;
    input.addEventListener('change', async () => {
      const file = input.files[0];
      input.value = '';
      if (!file) return;
      try {
        const report = await importFile(file);
        const skipped = report.skipped_endpoints || [];
        if (!skipped.length) {
          flash(`Импорт завершён: ${reportSummary(report)}`);
          reload();
          return;
        }
        openActionModal({
          title: 'Импорт завершён', confirm: 'Ок',
          build: (body) => {
            body.append(el('p', {}, reportSummary(report) + '.'));
            body.append(el('p', { className: 'small text-body-secondary mb-1' }, 'Пропущены (такой эндпоинт уже есть):'));
            const ul = el('ul', { className: 'small mb-0' });
            skipped.forEach((s) => ul.append(el('li', {}, `${s.method} ${s.path}${s.project_name ? ' · ' + s.project_name : ' · Глобальные'}`)));
            body.append(ul);
            return { valid: () => true, run: async () => reload() };
          },
        });
      } catch (err) {
        toast(err instanceof ApiError ? err.message : 'Не удалось импортировать файл', 'error');
      }
    });
  }

  return { $, $$, el, toast, flash, reload, go, api, ApiError, openActionModal, textField, bindImportInput };
})();
