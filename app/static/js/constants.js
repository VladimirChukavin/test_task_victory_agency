"use strict";

/**
 * Доменные константы фронтенда.
 *
 * @module js/constants
 */

/**
 * Путь к API пользователей.
 *
 * @constant {string}
 */
export const API_USERS = "/users";

/**
 * Максимальная длина имени пользователя в символах (code points).
 *
 * Совпадает с серверным лимитом NAME_MAX_LENGTH в app/validators.py.
 * Считается по code points, как len() в Python, а не по UTF-16 code units,
 * как HTML-атрибут maxlength.
 *
 * @constant {number}
 */
export const NAME_MAX_LENGTH = 100;

/**
 * Максимальная длина email в символах (code points).
 *
 * Совпадает с серверным лимитом EMAIL_MAX_LENGTH в app/validators.py.
 *
 * @constant {number}
 */
export const EMAIL_MAX_LENGTH = 254;
