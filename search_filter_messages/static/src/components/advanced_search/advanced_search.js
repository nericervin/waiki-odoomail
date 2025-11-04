/** @odoo-module **/

import { Component, useState, useRef, onMounted } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { _t } from "@web/core/l10n/translation";

/**
 * AdvancedMessageSearch - Componente para búsqueda avanzada con filtros múltiples
 * Waiki Consultores en Sistemas
 */
export class AdvancedMessageSearch extends Component {
    static template = "search_filter_messages.AdvancedMessageSearch";
    static props = {
        channelId: { type: Number, optional: true },
        onSearchApplied: { type: Function, optional: true },
        onSearchCleared: { type: Function, optional: true },
    };

    setup() {
        this.rpc = useService("rpc");
        this.notification = useService("notification");
        this.user = useService("user");

        // Estado del componente
        this.state = useState({
            // Panel principal
            isExpanded: false,
            isSearching: false,
            hasActiveSearch: false,

            // Criterios de búsqueda
            searchText: "",
            searchIn: {
                content: true,
                subject: false,
                author: false,
                attachment: false,
            },
            combineWith: "OR", // OR o AND

            // Filtros de fecha
            dateFilter: null, // null, 'today', 'yesterday', 'this_week', etc.
            customDateFrom: "",
            customDateTo: "",

            // Filtros de autor
            selectedAuthors: [],
            availableAuthors: [],

            // Filtros de adjuntos
            hasAttachments: false,
            attachmentType: null, // null, 'pdf', 'excel', 'word', 'image'
            attachmentSearch: "",
            minFileSize: null,
            maxFileSize: null,

            // Resultados
            results: [],
            resultCount: 0,
            totalAvailable: 0,
            currentView: "messages", // 'messages' o 'attachments'

            // UI
            activeTab: "basic", // 'basic', 'date', 'author', 'attachment'
        });

        // Referencias
        this.searchInputRef = useRef("searchInput");

        // Cache
        this.searchCache = new Map();

        // Configuración
        this.DATE_FILTERS = [
            { key: "today", label: _t("Today"), icon: "fa-calendar-day" },
            { key: "yesterday", label: _t("Yesterday"), icon: "fa-calendar-minus" },
            { key: "this_week", label: _t("This Week"), icon: "fa-calendar-week" },
            { key: "last_week", label: _t("Last Week"), icon: "fa-calendar-alt" },
            { key: "this_month", label: _t("This Month"), icon: "fa-calendar" },
            { key: "last_month", label: _t("Last Month"), icon: "fa-calendar-times" },
            { key: "custom", label: _t("Custom Range"), icon: "fa-calendar-plus" },
        ];

        this.ATTACHMENT_TYPES = [
            { key: "pdf", label: "PDF", icon: "fa-file-pdf" },
            { key: "excel", label: "Excel", icon: "fa-file-excel" },
            { key: "word", label: "Word", icon: "fa-file-word" },
            { key: "image", label: _t("Images"), icon: "fa-file-image" },
            { key: "video", label: _t("Videos"), icon: "fa-file-video" },
            { key: "archive", label: _t("Archives"), icon: "fa-file-archive" },
        ];

        this.FILE_SIZE_UNITS = [
            { key: "B", label: "Bytes", multiplier: 1 },
            { key: "KB", label: "KB", multiplier: 1024 },
            { key: "MB", label: "MB", multiplier: 1024 * 1024 },
            { key: "GB", label: "GB", multiplier: 1024 * 1024 * 1024 },
        ];

        onMounted(() => {
            this.loadAvailableAuthors();
        });
    }

    /**
     * Carga la lista de autores disponibles en el canal
     */
    async loadAvailableAuthors() {
        if (!this.props.channelId) return;

        try {
            const result = await this.rpc("/web/dataset/call_kw", {
                model: "res.partner",
                method: "search_read",
                args: [],
                kwargs: {
                    domain: [["user_ids", "!=", false]],
                    fields: ["id", "name", "email"],
                    limit: 100,
                    order: "name",
                },
            });

            this.state.availableAuthors = result.map(partner => ({
                id: partner.id,
                name: partner.name,
                email: partner.email,
                selected: false,
            }));
        } catch (error) {
            console.error("Error cargando autores:", error);
        }
    }

    /**
     * Alterna la expansión del panel de búsqueda avanzada
     */
    toggleExpanded() {
        this.state.isExpanded = !this.state.isExpanded;
        if (this.state.isExpanded && this.searchInputRef.el) {
            setTimeout(() => this.searchInputRef.el.focus(), 100);
        }
    }

    /**
     * Cambia la pestaña activa
     */
    switchTab(tab) {
        this.state.activeTab = tab;
    }

    /**
     * Actualiza el texto de búsqueda
     */
    onSearchTextChange(ev) {
        this.state.searchText = ev.target.value;
    }

    /**
     * Alterna un campo de búsqueda
     */
    toggleSearchField(field) {
        this.state.searchIn[field] = !this.state.searchIn[field];
    }

    /**
     * Cambia el operador de combinación
     */
    setCombineOperator(operator) {
        this.state.combineWith = operator;
    }

    /**
     * Selecciona un filtro de fecha
     */
    selectDateFilter(filter) {
        this.state.dateFilter = filter;
        if (filter !== "custom") {
            this.state.customDateFrom = "";
            this.state.customDateTo = "";
        }
    }

    /**
     * Alterna la selección de un autor
     */
    toggleAuthor(authorId) {
        const author = this.state.availableAuthors.find(a => a.id === authorId);
        if (author) {
            author.selected = !author.selected;
            if (author.selected) {
                this.state.selectedAuthors.push(authorId);
            } else {
                const index = this.state.selectedAuthors.indexOf(authorId);
                if (index > -1) {
                    this.state.selectedAuthors.splice(index, 1);
                }
            }
        }
    }

    /**
     * Alterna el filtro de adjuntos
     */
    toggleHasAttachments() {
        this.state.hasAttachments = !this.state.hasAttachments;
    }

    /**
     * Selecciona un tipo de archivo
     */
    selectAttachmentType(type) {
        this.state.attachmentType = this.state.attachmentType === type ? null : type;
    }

    /**
     * Ejecuta la búsqueda avanzada
     */
    async executeSearch() {
        // Validar que hay criterios de búsqueda
        if (!this.validateSearch()) {
            return;
        }

        this.state.isSearching = true;

        try {
            // Construir parámetros de búsqueda
            const searchParams = this.buildSearchParams();

            // Verificar cache
            const cacheKey = JSON.stringify(searchParams);
            if (this.searchCache.has(cacheKey)) {
                const cached = this.searchCache.get(cacheKey);
                this.applySearchResults(cached);
                this.state.isSearching = false;
                return;
            }

            // Ejecutar búsqueda según el tipo
            let result;
            if (this.state.currentView === "attachments") {
                result = await this.searchAttachments(searchParams);
            } else {
                result = await this.searchMessages(searchParams);
            }

            // Guardar en cache
            this.searchCache.set(cacheKey, result);

            // Aplicar resultados
            this.applySearchResults(result);

            // Notificar evento
            if (this.props.onSearchApplied) {
                this.props.onSearchApplied(result);
            }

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
     * Valida los criterios de búsqueda
     */
    validateSearch() {
        // Verificar que hay texto o filtros activos
        const hasText = this.state.searchText.length >= 2;
        const hasDateFilter = this.state.dateFilter !== null;
        const hasAuthors = this.state.selectedAuthors.length > 0;
        const hasAttachmentFilter = this.state.hasAttachments || this.state.attachmentSearch;

        if (!hasText && !hasDateFilter && !hasAuthors && !hasAttachmentFilter) {
            this.notification.add(_t("Please enter search criteria"), {
                type: "warning",
            });
            return false;
        }

        // Verificar que hay al menos un campo seleccionado si hay texto
        if (hasText) {
            const hasFieldSelected = Object.values(this.state.searchIn).some(v => v);
            if (!hasFieldSelected) {
                this.notification.add(_t("Please select at least one field to search in"), {
                    type: "warning",
                });
                return false;
            }
        }

        // Validar rango de fechas personalizado
        if (this.state.dateFilter === "custom") {
            if (!this.state.customDateFrom || !this.state.customDateTo) {
                this.notification.add(_t("Please select both start and end dates"), {
                    type: "warning",
                });
                return false;
            }
            if (this.state.customDateFrom > this.state.customDateTo) {
                this.notification.add(_t("Start date must be before end date"), {
                    type: "warning",
                });
                return false;
            }
        }

        return true;
    }

    /**
     * Construye los parámetros de búsqueda
     */
    buildSearchParams() {
        const params = {
            text: this.state.searchText,
            search_in: Object.keys(this.state.searchIn).filter(k => this.state.searchIn[k]),
            combine_with: this.state.combineWith,
            limit: 100,
        };

        // Agregar filtros de fecha
        if (this.state.dateFilter) {
            params.date_filter = this.state.dateFilter;
            if (this.state.dateFilter === "custom") {
                params.date_from = this.state.customDateFrom;
                params.date_to = this.state.customDateTo;
            }
        }

        // Agregar filtros de autor
        if (this.state.selectedAuthors.length > 0) {
            params.author_ids = this.state.selectedAuthors;
        }

        // Agregar filtros de adjuntos
        if (this.state.hasAttachments) {
            params.has_attachments = true;
        }
        if (this.state.attachmentType) {
            params.attachment_type = this.state.attachmentType;
        }
        if (this.state.attachmentSearch) {
            params.filename = this.state.attachmentSearch;
        }
        if (this.state.minFileSize) {
            params.size_min = this.state.minFileSize;
        }
        if (this.state.maxFileSize) {
            params.size_max = this.state.maxFileSize;
        }

        return params;
    }

    /**
     * Busca mensajes con los parámetros dados
     */
    async searchMessages(params) {
        const result = await this.rpc("/web/dataset/call_kw/mail.channel/advanced_search_messages", {
            model: "mail.channel",
            method: "advanced_search_messages",
            args: [this.props.channelId || false, params],
            kwargs: {},
        });
        return result;
    }

    /**
     * Busca archivos adjuntos
     */
    async searchAttachments(params) {
        const result = await this.rpc("/web/dataset/call_kw/mail.channel/search_in_attachments", {
            model: "mail.channel",
            method: "search_in_attachments",
            args: [this.props.channelId || false, params],
            kwargs: {},
        });
        return result;
    }

    /**
     * Aplica los resultados de búsqueda
     */
    applySearchResults(result) {
        if (this.state.currentView === "attachments") {
            this.state.results = result.attachments || [];
            this.state.resultCount = result.count || 0;
        } else {
            this.state.results = result.results || [];
            this.state.resultCount = result.count || 0;
            this.state.totalAvailable = result.total_available || 0;
        }

        this.state.hasActiveSearch = true;

        // Mostrar notificación con resultados
        if (this.state.resultCount === 0) {
            this.notification.add(_t("No results found"), {
                type: "info",
            });
        } else {
            const message = this.state.resultCount === 1
                ? _t("1 result found")
                : _t("%s results found", this.state.resultCount);
            this.notification.add(message, {
                type: "success",
            });
        }
    }

    /**
     * Limpia la búsqueda actual
     */
    clearSearch() {
        // Resetear estado
        this.state.searchText = "";
        this.state.searchIn = {
            content: true,
            subject: false,
            author: false,
            attachment: false,
        };
        this.state.combineWith = "OR";
        this.state.dateFilter = null;
        this.state.customDateFrom = "";
        this.state.customDateTo = "";
        this.state.selectedAuthors = [];
        this.state.hasAttachments = false;
        this.state.attachmentType = null;
        this.state.attachmentSearch = "";
        this.state.minFileSize = null;
        this.state.maxFileSize = null;
        this.state.results = [];
        this.state.resultCount = 0;
        this.state.totalAvailable = 0;
        this.state.hasActiveSearch = false;

        // Resetear autores seleccionados
        this.state.availableAuthors.forEach(author => {
            author.selected = false;
        });

        // Limpiar cache
        this.searchCache.clear();

        // Notificar evento
        if (this.props.onSearchCleared) {
            this.props.onSearchCleared();
        }

        // Enfocar input
        if (this.searchInputRef.el) {
            this.searchInputRef.el.focus();
        }
    }

    /**
     * Cambia la vista de resultados
     */
    switchResultView(view) {
        this.state.currentView = view;
        if (this.state.hasActiveSearch) {
            this.executeSearch();
        }
    }

    /**
     * Abre un mensaje en el chat
     */
    openMessage(messageId) {
        // Implementar navegación al mensaje
        this.trigger("open-message", { messageId });
    }

    /**
     * Descarga un archivo adjunto
     */
    downloadAttachment(attachmentId) {
        window.open(`/web/content/${attachmentId}?download=true`, "_blank");
    }

    /**
     * Obtiene el icono para un tipo de archivo
     */
    getFileIcon(mimetype) {
        if (mimetype.includes("pdf")) return "fa-file-pdf text-danger";
        if (mimetype.includes("excel") || mimetype.includes("sheet")) return "fa-file-excel text-success";
        if (mimetype.includes("word") || mimetype.includes("document")) return "fa-file-word text-primary";
        if (mimetype.includes("image")) return "fa-file-image text-info";
        if (mimetype.includes("video")) return "fa-file-video text-warning";
        if (mimetype.includes("zip") || mimetype.includes("rar")) return "fa-file-archive text-secondary";
        return "fa-file text-muted";
    }

    /**
     * Formatea una fecha para mostrar
     */
    formatDate(dateStr) {
        if (!dateStr) return "";
        const date = new Date(dateStr);
        const now = new Date();
        const diff = now - date;
        const days = Math.floor(diff / (1000 * 60 * 60 * 24));

        if (days === 0) return _t("Today");
        if (days === 1) return _t("Yesterday");
        if (days < 7) return _t("%s days ago", days);
        if (days < 30) return _t("%s weeks ago", Math.floor(days / 7));
        if (days < 365) return _t("%s months ago", Math.floor(days / 30));
        return _t("%s years ago", Math.floor(days / 365));
    }
}