"use strict";

/**
 * Функции рендеринга DOM для списка пользователей, деталей и формы.
 *
 * @module js/ui
 */

/**
 * Пользователь, полученный от API.
 *
 * @typedef {Object} User
 * @property {number} id - идентификатор пользователя.
 * @property {string} name - имя пользователя.
 * @property {string} email - email пользователя.
 */

/**
 * Кэшированные DOM-элементы формы добавления пользователя.
 *
 * @typedef {Object} FormElements
 * @property {HTMLFormElement} addForm - форма добавления.
 * @property {HTMLElement} formAlert - контейнер общего алерта формы.
 * @property {HTMLInputElement} nameInput - поле имени.
 * @property {HTMLElement} nameError - элемент ошибки поля имени.
 * @property {HTMLInputElement} emailInput - поле email.
 * @property {HTMLElement} emailError - элемент ошибки поля email.
 */

/**
 * Показать закрываемый алерт в контейнере, заменив его содержимое.
 *
 * @param {HTMLElement} container - контейнер для алерта.
 * @param {string} type - тип алерта Bootstrap (success, danger,
 *     warning, info).
 * @param {string} message - текст сообщения.
 * @returns {void}
 */
export function showAlert(container, type, message) {
    const wrapper = document.createElement("div");
    wrapper.className = `alert alert-${type} alert-dismissible fade show`;
    wrapper.setAttribute("role", "alert");
    wrapper.textContent = message;

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "btn-close";
    closeBtn.setAttribute("data-bs-dismiss", "alert");
    closeBtn.setAttribute("aria-label", "Закрыть");
    wrapper.append(closeBtn);

    container.replaceChildren(wrapper);
}

/**
 * Очистить контейнер алертов.
 *
 * @param {HTMLElement} container - контейнер, который нужно очистить.
 * @returns {void}
 */
export function clearAlert(container) {
    container.replaceChildren();
}

/**
 * Отрисовать в таблице одну строку-сообщение на всю ширину.
 *
 * @param {HTMLElement} tableBody - тело таблицы (tbody).
 * @param {string} message - текст сообщения.
 * @param {string} [cssClass="text-muted"] - CSS-классы для ячейки.
 * @returns {void}
 */
export function renderTableMessage(tableBody, message, cssClass = "text-muted") {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 3;
    cell.className = `text-center py-4 ${cssClass}`;
    cell.textContent = message;
    row.append(cell);
    tableBody.replaceChildren(row);
}

/**
 * Создать строку таблицы для одного пользователя.
 *
 * @param {User} user - данные пользователя.
 * @returns {HTMLTableRowElement} строка с ячейками id, имени и email.
 */
function createUserRow(user) {
    const row = document.createElement("tr");
    row.className = "user-row";
    row.dataset.id = String(user.id);

    const idCell = document.createElement("td");
    idCell.textContent = String(user.id);

    const nameCell = document.createElement("td");
    const nameButton = document.createElement("button");
    nameButton.type = "button";
    nameButton.className = "btn btn-link p-0 align-baseline";
    nameButton.textContent = String(user.name);
    nameButton.setAttribute("aria-label", `Подробная информация: ${user.name}`);
    nameCell.append(nameButton);

    const emailCell = document.createElement("td");
    emailCell.textContent = String(user.email);

    row.append(idCell, nameCell, emailCell);
    return row;
}

/**
 * Отрисовать список пользователей или сообщение о пустом списке.
 *
 * @param {HTMLElement} tableBody - тело таблицы (tbody).
 * @param {Array<User>} users - список пользователей.
 * @returns {void}
 */
export function renderUsers(tableBody, users) {
    if (!users.length) {
        renderTableMessage(tableBody, "Пользователей пока нет. Добавьте первого.");
        return;
    }
    const fragment = document.createDocumentFragment();
    users.forEach((user) => fragment.append(createUserRow(user)));
    tableBody.replaceChildren(fragment);
}

/**
 * Показать в модальном окне состояние загрузки деталей.
 *
 * @param {HTMLElement} detailsBody - тело модального окна деталей.
 * @returns {void}
 */
export function renderDetailsLoading(detailsBody) {
    const loading = document.createElement("p");
    loading.className = "text-muted mb-0";
    loading.textContent = "Загрузка…";
    detailsBody.replaceChildren(loading);
}

/**
 * Отрисовать детальную информацию о пользователе.
 *
 * @param {HTMLElement} detailsBody - тело модального окна деталей.
 * @param {User} user - данные пользователя.
 * @returns {void}
 */
export function renderDetails(detailsBody, user) {
    const dl = document.createElement("dl");
    dl.className = "row mb-0";

    const rows = [
        ["ID", user.id],
        ["Имя", user.name],
        ["Email", user.email],
    ];
    rows.forEach(([label, value]) => {
        const dt = document.createElement("dt");
        dt.className = "col-sm-3 fw-semibold";
        dt.textContent = label;

        const dd = document.createElement("dd");
        dd.className = "col-sm-9";
        dd.textContent = String(value);

        dl.append(dt, dd);
    });
    detailsBody.replaceChildren(dl);
}

/**
 * Показать ошибку загрузки деталей в модальном окне.
 *
 * @param {HTMLElement} detailsBody - тело модального окна деталей.
 * @param {string} message - текст ошибки.
 * @returns {void}
 */
export function renderDetailsError(detailsBody, message) {
    const alert = document.createElement("div");
    alert.className = "alert alert-danger mb-0";
    alert.setAttribute("role", "alert");
    alert.textContent = message;
    detailsBody.replaceChildren(alert);
}

/**
 * Установить или сбросить ошибку поля формы.
 *
 * @param {HTMLElement} input - поле ввода.
 * @param {HTMLElement} errorEl - элемент для текста ошибки.
 * @param {string} message - текст ошибки; пустая строка сбрасывает ошибку.
 * @returns {void}
 */
export function setFieldError(input, errorEl, message) {
    if (message) {
        input.classList.add("is-invalid");
        errorEl.textContent = message;
    } else {
        input.classList.remove("is-invalid");
        errorEl.textContent = "";
    }
}

/**
 * Сбросить форму добавления пользователя и все её ошибки.
 *
 * @param {FormElements} els - DOM-элементы формы.
 * @returns {void}
 */
export function resetFormState(els) {
    els.addForm.reset();
    els.formAlert.replaceChildren();
    setFieldError(els.nameInput, els.nameError, "");
    setFieldError(els.emailInput, els.emailError, "");
}

/**
 * Показать общую ошибку формы и ошибки отдельных полей.
 *
 * @param {FormElements} els - DOM-элементы формы.
 * @param {string} message - общее сообщение об ошибке.
 * @param {Object<string, string>} [fields={}] - ошибки по именам полей
 *     (name, email).
 * @returns {void}
 */
export function showFormError(els, message, fields = {}) {
    const alert = document.createElement("div");
    alert.className = "alert alert-danger py-2";
    alert.setAttribute("role", "alert");
    alert.textContent = message;
    els.formAlert.replaceChildren(alert);

    setFieldError(els.nameInput, els.nameError, fields.name);
    setFieldError(els.emailInput, els.emailError, fields.email);
}
