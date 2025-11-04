/** @odoo-module **/

import { Component, useState, useRef, onMounted, onWillUnmount } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { _t } from "@web/core/l10n/translation";

/**
 * MessageSearchBar - Componente OWL puro para búsqueda de mensajes
 *
 * Este es un componente independiente que puede ser usado en lugar del patch.
 * Implementa la misma funcionalidad pero como un componente OWL nativo.
 *
 * Para usar este componente en lugar del patch:
 * 1. Importar este componente en el lugar deseado
 * 2. Registrarlo en el registry de componentes
 * 3. Usarlo en templates donde se necesite búsqueda
 */
export class MessageSearchBar extends Component {
    static template = "search_filter_messages.MessageSearchBar";
    static props = {
        threadView: Object,
        channelId: { type: Number, optional: true },
    };

    setup() {
        this.rpc = useService("rpc");
        this.notification = useService("notification");

        // Estado del componente
        this.state = useState({
            searchTerm: "",
            isDropdownOpen: false,
            focusedIndex: 0,
            activeSearch: null,
            isSearching: false,
            searchResults: [],
        });

        // Referencias a elementos DOM
        this.inputRef = useRef("searchInput");
        this.dropdownRef = useRef("searchDropdown");

        // Configuración de tipos de búsqueda
        this.searchTypes = [
            { key: "content", label: _t("Content"), icon: "fa-file-text-o" },
            { key: "subject", label: _t("Subject"), icon: "fa-envelope-o" },
            { key: "author", label: _t("Author"), icon: "fa-user-o" },
        ];

        // Cache de búsquedas
        this.searchCache = new Map();

        // Configuración
        this.MIN_SEARCH_LENGTH = 2;
        this.MAX_RESULTS = 100;
        this.DEBOUNCE_DELAY = 300;

        // Timer para debouncing
        this.debounceTimer = null;

        // Bind de métodos
        this.handleKeydown = this.handleKeydown.bind(this);
        this.handleClickOutside = this.handleClickOutside.bind(this);

        onMounted(() => {
            document.addEventListener("keydown", this.handleKeydown);
            document.addEventListener("click", this.handleClickOutside);
        });

        onWillUnmount(() => {
            document.removeEventListener("keydown", this.handleKeydown);
            document.removeEventListener("click", this.handleClickOutside);
            if (this.debounceTimer) {
                clearTimeout(this.debounceTimer);
            }
        });
    }

    /**
     * Maneja el input de búsqueda con debouncing
     */
    onSearchInput(ev) {
        const value = ev.target.value.trim();
        this.state.searchTerm = value;

        // Clear previous timer
        if (this.debounceTimer) {
            clearTimeout(this.debounceTimer);
        }

        if (value.length === 0) {
            this.clearSearch();
        } else if (value.length >= this.MIN_SEARCH_LENGTH) {
            this.state.isDropdownOpen = true;
            // Debounce para auto-búsqueda (opcional)
            this.debounceTimer = setTimeout(() => {
                // Aquí podrías implementar auto-búsqueda si lo deseas
            }, this.DEBOUNCE_DELAY);
        } else {
            this.state.isDropdownOpen = false;
        }
    }

    /**
     * Maneja eventos de teclado
     */
    handleKeydown(ev) {
        if (!this.state.isDropdownOpen) return;

        switch (ev.key) {
            case "ArrowDown":
                ev.preventDefault();
                this.navigateDropdown(1);
                break;
            case "ArrowUp":
                ev.preventDefault();
                this.navigateDropdown(-1);
                break;
            case "Enter":
                ev.preventDefault();
                this.executeSearch();
                break;
            case "Escape":
                ev.preventDefault();
                this.clearSearch();
                break;
        }
    }

    /**
     * Navega por el dropdown con las flechas
     */
    navigateDropdown(direction) {
        const newIndex = this.state.focusedIndex + direction;
        const maxIndex = this.searchTypes.length - 1;

        if (newIndex < 0) {
            this.state.focusedIndex = maxIndex;
        } else if (newIndex > maxIndex) {
            this.state.focusedIndex = 0;
        } else {
            this.state.focusedIndex = newIndex;
        }
    }

    /**
     * Ejecuta la búsqueda con el tipo seleccionado
     */
    async executeSearch(searchType = null) {
        const type = searchType || this.searchTypes[this.state.focusedIndex].key;
        const term = this.state.searchTerm;

        if (!this.validateSearch(term)) {
            return;
        }

        this.state.isDropdownOpen = false;
        this.state.isSearching = true;

        // Verificar cache
        const cacheKey = `${type}:${term}`;
        if (this.searchCache.has(cacheKey)) {
            this.applySearchResults(this.searchCache.get(cacheKey), type, term);
            this.state.isSearching = false;
            return;
        }

        try {
            let results = [];

            if (this.props.channelId) {
                // Búsqueda en canal específico
                results = await this.searchInChannel(this.props.channelId, term, type);
            } else {
                // Búsqueda en vista especial
                results = await this.searchInSpecialView(type, term);
            }

            // Guardar en cache
            this.searchCache.set(cacheKey, results);

            // Aplicar resultados
            this.applySearchResults(results, type, term);

        } catch (error) {
            console.error("Error en búsqueda:", error);
            this.notification.add(_t("Error performing search"), {
                type: "danger",
            });
        } finally {
            this.state.isSearching = false;
        }
    }

    /**
     * Valida el término de búsqueda
     */
    validateSearch(term) {
        if (!term || term.length < this.MIN_SEARCH_LENGTH) {
            this.notification.add(
                _t("Search term must be at least %s characters", this.MIN_SEARCH_LENGTH),
                { type: "warning" }
            );
            return false;
        }

        // Validar caracteres peligrosos
        if (/<|>/.test(term)) {
            this.notification.add(_t("Search contains invalid characters"), {
                type: "warning",
            });
            return false;
        }

        return true;
    }

    /**
     * Busca en un canal específico
     */
    async searchInChannel(channelId, term, type) {
        const result = await this.rpc("/web/dataset/call_kw/mail.channel/get_active_channel", {
            model: "mail.channel",
            method: "get_active_channel",
            args: [channelId, term, type],
            kwargs: {},
        });
        return result || [];
    }

    /**
     * Busca en vistas especiales (inbox, starred, etc.)
     */
    async searchInSpecialView(type, term) {
        const domainMap = {
            content: [["body", "ilike", term]],
            subject: [["subject", "ilike", term]],
            author: [["author_id.name", "ilike", term]],
        };

        const result = await this.rpc("/web/dataset/call_kw/mail.message/search_read", {
            model: "mail.message",
            method: "search_read",
            args: [],
            kwargs: {
                domain: domainMap[type],
                fields: ["id"],
                limit: this.MAX_RESULTS,
                order: "date desc",
            },
        });

        return result.map(record => record.id);
    }

    /**
     * Aplica los resultados de búsqueda
     */
    applySearchResults(resultIds, type, term) {
        this.state.searchResults = resultIds;
        this.state.activeSearch = {
            type: type,
            term: term,
            count: resultIds.length,
        };

        // Emitir evento para que otros componentes puedan reaccionar
        this.trigger("search-applied", {
            results: resultIds,
            type: type,
            term: term,
        });

        if (resultIds.length === 0) {
            this.notification.add(_t("No messages found"), {
                type: "info",
            });
        }
    }

    /**
     * Limpia la búsqueda actual
     */
    clearSearch() {
        this.state.searchTerm = "";
        this.state.isDropdownOpen = false;
        this.state.activeSearch = null;
        this.state.searchResults = [];
        this.state.focusedIndex = 0;

        // Limpiar cache
        this.searchCache.clear();

        // Emitir evento
        this.trigger("search-cleared");

        // Limpiar input si existe
        if (this.inputRef.el) {
            this.inputRef.el.value = "";
        }
    }

    /**
     * Maneja clics fuera del componente
     */
    handleClickOutside(ev) {
        if (this.dropdownRef.el && !this.dropdownRef.el.contains(ev.target)) {
            this.state.isDropdownOpen = false;
        }
    }

    /**
     * Selecciona un tipo de búsqueda del dropdown
     */
    selectSearchType(searchType) {
        this.executeSearch(searchType.key);
    }

    /**
     * Obtiene clases CSS para un item del dropdown
     */
    getDropdownItemClass(index) {
        return {
            "o_search_dropdown_item": true,
            "o_selection_focus": index === this.state.focusedIndex,
            "active": index === this.state.focusedIndex,
        };
    }
}