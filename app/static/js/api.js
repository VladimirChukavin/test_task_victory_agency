"use strict";

/**
 * HTTP-слой для работы с API пользователей.
 *
 * @module js/api
 */

/**
 * Ошибка запроса к API: экземпляр Error с дополнительными полями.
 *
 * @typedef {Error} ApiError
 * @property {number} status - HTTP-статус ответа; 0 при сетевой ошибке.
 * @property {string} code - код ошибки (network_error, http_error
 *     или код из тела ответа).
 * @property {Object<string, string>} fields - ошибки валидации по полям
 *     формы; пустой объект, если их нет.
 */

/**
 * Разобрать ответ API.
 *
 * Для успешного ответа возвращает JSON-тело, для неуспешного — бросает
 * Error с полями status, code и fields.
 *
 * @param {Response} response - объект ответа Fetch API.
 * @returns {Promise<Object|Array<Object>|null>} JSON-тело ответа либо null,
 *     если тело не является JSON.
 * @throws {ApiError} если HTTP-статус ответа не успешный.
 */
async function parseResponse(response) {
    const contentType = (
        response.headers.get("Content-Type") || ""
    ).toLowerCase();
    const isJson = contentType.includes("application/json");
    const body = isJson ? await response.json().catch(() => null) : null;

    if (!response.ok) {
        const error = new Error(
            (body && body.message) || `Ошибка сервера (${response.status})`
        );
        error.status = response.status;
        error.code = (body && body.error) || "http_error";
        error.fields = (body && body.fields) || {};
        throw error;
    }
    return body;
}

/**
 * Выполнить запрос к API с единой обработкой сетевых ошибок.
 *
 * @param {string} url - адрес запроса.
 * @param {RequestInit} [options] - параметры fetch (метод, заголовки, тело).
 * @returns {Promise<Object|Array<Object>|null>} разобранное JSON-тело ответа.
 * @throws {ApiError} при сетевой ошибке (code: "network_error",
 *     status: 0) или HTTP-ошибке.
 */
export async function request(url, options) {
    let response;
    try {
        response = await fetch(url, options);
    } catch (cause) {
        const error = new Error("Сервер недоступен. Проверьте подключение.");
        error.code = "network_error";
        error.status = 0;
        error.cause = cause;
        throw error;
    }
    return parseResponse(response);
}
