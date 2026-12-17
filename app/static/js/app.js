"use strict";

/**
 * Контроллер фронтенда: состояние, обработчики и оркестрация загрузки.
 *
 * Доменные константы — в constants.js,
 * HTTP — в api.js,
 * рендеринг — в ui.js.
 *
 * @module js/app
 */
import {API_USERS, EMAIL_MAX_LENGTH, NAME_MAX_LENGTH} from "./constants.js";
import {request} from "./api.js";
import {
    clearAlert,
    renderDetails,
    renderDetailsError,
    renderDetailsLoading,
    renderTableMessage,
    renderUsers,
    resetFormState,
    setFieldError,
    showAlert,
    showFormError,
} from "./ui.js";

const els = {};
const state = {
    detailsModal: null,
    addModal: null,
    isSubmitting: false,
    isAddModalOpen: false,
    usersRequestId: 0,
    detailsRequestId: 0,
};

/**
 * Загрузить список пользователей и отрисовать таблицу.
 *
 * Ответы устаревших запросов (если запросы шли параллельно) игнорируются.
 *
 * @returns {Promise<boolean>} true, если именно этот запрос обновил таблицу.
 */
async function loadUsers() {
    const requestId = ++state.usersRequestId;
    renderTableMessage(els.tableBody, "Загрузка…");
    try {
        const users = await request(API_USERS, {
            headers: {Accept: "application/json"},
        });
        if (requestId !== state.usersRequestId) {
            return false;
        }
        renderUsers(els.tableBody, Array.isArray(users) ? users : []);
        return true;
    } catch (error) {
        if (requestId !== state.usersRequestId) {
            return false;
        }
        renderTableMessage(
            els.tableBody,
            error.message || "Не удалось загрузить пользователей.",
            "text-danger"
        );
        showAlert(els.alerts, "danger", error.message);
        return false;
    }
}

/**
 * Открыть модальное окно с деталями пользователя.
 *
 * @param {number} userId - идентификатор пользователя.
 * @returns {Promise<void>}
 */
async function openUserDetails(userId) {
    const requestId = ++state.detailsRequestId;
    renderDetailsLoading(els.detailsBody);
    state.detailsModal.show();

    try {
        const user = await request(`${API_USERS}/${encodeURIComponent(userId)}`, {
            headers: {Accept: "application/json"},
        });
        if (requestId !== state.detailsRequestId) {
            return;
        }
        renderDetails(els.detailsBody, user);
    } catch (error) {
        if (requestId !== state.detailsRequestId) {
            return;
        }
        renderDetailsError(
            els.detailsBody,
            error.status === 404
                ? "Пользователь не найден. Возможно, запись удалена."
                : error.message
        );
        if (error.status === 404) {
            await loadUsers();
        }
    }
}

/**
 * Обработать клик по строке таблицы (делегирование событий).
 *
 * @param {MouseEvent} event - событие клика на теле таблицы.
 * @returns {void}
 */
function onTableInteraction(event) {
    const row = event.target.closest("tr.user-row");
    if (!row) {
        return;
    }
    const userId = Number(row.dataset.id);
    if (Number.isFinite(userId)) {
        openUserDetails(userId);
    }
}

/**
 * Переключить состояние отправки формы.
 *
 * @param {boolean} value - true на время запроса, false после завершения.
 * @returns {void}
 */
function setSubmitting(value) {
    state.isSubmitting = value;
    els.submitButton.disabled = value;
    els.spinner.classList.toggle("d-none", !value);
    els.submitText.textContent = value ? "Добавление…" : "Добавить";
}

/**
 * Обработать отправку формы создания пользователя.
 *
 * Выполняет клиентскую валидацию, отправляет POST-запрос, обновляет список
 * и показывает результат.
 *
 * @param {Event} event - событие submit формы.
 * @returns {Promise<void>}
 */
async function submitUser(event) {
    event.preventDefault();
    if (state.isSubmitting) {
        return;
    }

    const name = els.nameInput.value.trim();
    const email = els.emailInput.value.trim();
    els.formAlert.replaceChildren();
    setFieldError(els.nameInput, els.nameError, "");
    setFieldError(els.emailInput, els.emailError, "");

    const localErrors = {};
    if (!name) {
        localErrors.name = "Укажите имя";
    } else if ([...name].length > NAME_MAX_LENGTH) {
        localErrors.name = `Имя не должно превышать ${NAME_MAX_LENGTH} символов`;
    }
    if (!email) {
        localErrors.email = "Укажите email";
    } else if ([...email].length > EMAIL_MAX_LENGTH) {
        localErrors.email = `Email не должен превышать ${EMAIL_MAX_LENGTH} символов`;
    } else if (!els.emailInput.checkValidity()) {
        localErrors.email = "Некорректный email";
    }
    if (Object.keys(localErrors).length) {
        showFormError(els, "Проверьте заполнение полей", localErrors);
        return;
    }

    setSubmitting(true);
    try {
        const created = await request(API_USERS, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                Accept: "application/json",
            },
            body: JSON.stringify({name, email}),
        });

        state.addModal.hide();
        resetFormState(els);
        const refreshed = await loadUsers();
        if (refreshed) {
            showAlert(
                els.alerts,
                "success",
                `Пользователь «${created.name}» успешно добавлен.`
            );
        }
    } catch (error) {
        if (error.status === 409) {
            showFormError(els, error.message, {
                email: error.fields.email || "Этот email уже используется",
            });
        } else if (error.status === 400) {
            showFormError(
                els,
                error.message || "Проверьте заполнение полей",
                error.fields
            );
        } else {
            showFormError(els, error.message);
        }
    } finally {
        setSubmitting(false);
        if (!state.isAddModalOpen) {
            resetFormState(els);
        }
    }
}

/**
 * Найти и закэшировать DOM-элементы приложения.
 *
 * @returns {void}
 */
function cacheElements() {
    els.alerts = document.getElementById("alerts");
    els.tableBody = document.getElementById("usersTableBody");
    els.refreshButton = document.getElementById("refreshUsersBtn");
    els.addButton = document.getElementById("addUserBtn");

    els.detailsBody = document.getElementById("userDetailsBody");
    els.detailsModalEl = document.getElementById("userDetailsModal");

    els.addForm = document.getElementById("addUserForm");
    els.addModalEl = document.getElementById("addUserModal");
    els.formAlert = document.getElementById("formAlert");
    els.nameInput = document.getElementById("userName");
    els.nameError = document.getElementById("userNameError");
    els.emailInput = document.getElementById("userEmail");
    els.emailError = document.getElementById("userEmailError");
    els.submitButton = document.getElementById("addUserSubmit");
    els.submitText = document.getElementById("addUserSubmitText");
    els.spinner = document.getElementById("addUserSpinner");
}

/**
 * Навесить обработчики событий на кэшированные элементы и модальные окна.
 *
 * @returns {void}
 */
function bindEvents() {
    els.tableBody.addEventListener("click", onTableInteraction);
    els.refreshButton.addEventListener("click", () => {
        clearAlert(els.alerts);
        loadUsers();
    });
    els.addForm.addEventListener("submit", submitUser);

    els.addModalEl.addEventListener("show.bs.modal", () => {
        state.isAddModalOpen = true;
    });
    els.addModalEl.addEventListener("shown.bs.modal", () => {
        els.nameInput.focus();
    });
    els.addModalEl.addEventListener("hidden.bs.modal", () => {
        state.isAddModalOpen = false;
        if (!state.isSubmitting) {
            resetFormState(els);
        }
        els.addButton.focus();
    });
    els.detailsModalEl.addEventListener("hidden.bs.modal", () => {
        state.detailsRequestId += 1;
        els.detailsBody.replaceChildren();
    });
}

/**
 * Инициализировать приложение после загрузки DOM.
 *
 * @returns {void}
 */
function init() {
    if (typeof bootstrap === "undefined") {
        document.getElementById("alerts").innerHTML =
            '<div class="alert alert-warning" role="alert">' +
            "Не удалось загрузить Bootstrap. Проверьте подключение к интернету.</div>";
        return;
    }

    cacheElements();
    state.detailsModal = new bootstrap.Modal(els.detailsModalEl);
    state.addModal = new bootstrap.Modal(els.addModalEl);
    bindEvents();
    loadUsers();
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
} else {
    init();
}
