/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { ThreadViewTopbar } from '@mail/components/thread_view_topbar/thread_view_topbar';
var rpc = require('web.rpc');

export const ThreadViewTopbarCustom = {

    setup() {
        this._super(...arguments);
        this.sources = {
            0: 'content',
            1: 'subject',
            2: 'author',        
        }
        this.focusedItem = 0;
    },

    _onSearchbarKeyup(ev){
        var content = $(ev.target).val();
        if(content == ''){
            $('.o_MessageList_message').show();
            $('.o_dropdown_menu').hide();  
        }
        else{
            $('.content_message').text(content)
            $('.o_dropdown_menu').show()
        }
    },

    _onSearchKeydown(ev){
        var LiSection = $('.o_content_search_label');
        var self = this;
        switch (ev.key) {
            case 'ArrowDown':
                ev.preventDefault();
                if (Object.keys(this.sources).length) {

                    if (this.focusedItem === 0 && !this._hasInteracted) {
                        this._hasInteracted = true;
                        this.focusedItem = 0;
                    } else {
                        if (typeof this.focusedItem !== 'number' || isNaN(this.focusedItem)) {
                            this.focusedItem = -1;
                        }

                        let nextIndex = this.focusedItem + 1;
                        let sourcesLength = Object.keys(this.sources).length;

                        if (nextIndex >= sourcesLength) {
                            nextIndex = 0;
                        }

                        this.focusedItem = nextIndex;
                    }

                    LiSection.removeClass('o_selection_focus');

                    if (LiSection.length > this.focusedItem && this.focusedItem >= 0) {
                        $(LiSection[this.focusedItem]).addClass('o_selection_focus');
                    }
                }
                break;
            case 'ArrowUp':
                ev.preventDefault();
                if (Object.keys(this.sources).length) {

                    if (this.focusedItem === 0 && !this._hasInteracted) {
                        this._hasInteracted = true;
                        this.focusedItem = 0;
                    } else {
                        if (typeof this.focusedItem !== 'number' || isNaN(this.focusedItem)) {
                            this.focusedItem = 0;
                        }

                        let previousIndex = this.focusedItem - 1;
                        let sourcesLength = Object.keys(this.sources).length;

                        if (previousIndex < 0) {
                            previousIndex = sourcesLength - 1;
                        }

                        this.focusedItem = previousIndex;
                    }
                    LiSection.removeClass('o_selection_focus');
                    if (LiSection.length > this.focusedItem && this.focusedItem >= 0) {
                        $(LiSection[this.focusedItem]).addClass('o_selection_focus');
                    }
                }
                break;
            case 'Enter':
                var input = $('.o_searchview_input_content').val();
                if (this.focusedItem >= 0 && this.sources) {
                    if (input) {
                        var activeSearch = $('.o_search_ul').find('.o_selection_focus')
                        if (activeSearch.length > 0) {
                            var type = $(activeSearch).attr('type');
                            var message = input;
                            $('.o_dropdown_menu').hide();
                            this._selectSource(type, message);
                        } else {
                            var type = this.sources[this.focusedItem];
                            var message = input;
                            $('.o_dropdown_menu').hide();
                            this._selectSource(type, message);   
                        }
                    }
                    this.resetFocus();
                }
                break;
        }
    },

    resetFocus: function() {
        this._hasInteracted = false;
        var LiSection = $('.o_content_search_label');
        this.focusedItem = 0;
        LiSection.removeClass('o_selection_focus');
        if (LiSection.length > 0) {
            $(LiSection[0]).addClass('o_selection_focus');
        }
    },

    selectoption(ev){
        var type = $(ev.target).attr('type') || $(ev.currentTarget).attr('type');
        var message = $('.o_searchview_input_content').val();
        $('.o_dropdown_menu').hide();
        this._selectSource(type, message);
    },

    _selectSource(type, message){
        var Threadview  = this.threadViewTopbar.threadView;
        var Composerview = Threadview.composerView;
        var MessageSection =  $('.o_MessageList_message')
        if(Threadview && Composerview && Composerview.composer){
            var ChannelId = Composerview.composer.activeThread.channel.id
            if (ChannelId) {
                rpc.query({
                    model: 'mail.channel',
                    method: 'get_active_channel',
                    args: [ChannelId, message, type],
                }).then(data => {
                    _.each(MessageSection, function (msg) {
                        var msgId = $(msg).data('message-id');
                        if(data.includes(msgId)){
                            $(msg).show();
                        }
                        else{
                            $(msg).hide();
                        }
                    });
                });
            }
        }
        else{
            if(this.threadViewTopbar.thread.id == 'inbox' || this.threadViewTopbar.thread.id == 'starred' || this.threadViewTopbar.thread.id == 'history'){
                var data_list = [];
                if (type == 'content'){
                    rpc.query({
                        model: 'mail.message',
                        method: 'search_read',
                        domain: [['body','ilike', message]]
                    }).then(data_msg => {
                        _.each(data_msg, function (data) {
                            data_list.push(data.id)
                        });
                        _.each(MessageSection, function (msg) {
                            var msgId = $(msg).data('message-id');
                            if(data_list.includes(msgId)){
                                $(msg).show();
                            }
                            else{
                                $(msg).hide();
                            }
                        });
                    });
                }
                else if(type == 'subject'){
                    rpc.query({
                        model: 'mail.message',
                        method: 'search_read',
                        domain: [['subject','ilike', message]]
                    }).then(data_msg => {
                        _.each(data_msg, function (data) {
                            data_list.push(data.id)
                        });
                        _.each(MessageSection, function (msg) {
                            var msgId = $(msg).data('message-id');
                            if(data_list.includes(msgId)){
                                $(msg).show();
                            }
                            else{
                                $(msg).hide();
                            }
                        });
                    });
                }
                else if(type == 'author'){
                    rpc.query({
                        model: 'mail.message',
                        method: 'search_read',
                        domain: [['author_id.name','ilike', message]]
                    }).then(data_msg => {
                        _.each(data_msg, function (data) {
                            data_list.push(data.id)
                        });
                        _.each(MessageSection, function (msg) {
                            var msgId = $(msg).data('message-id');
                            if(data_list.includes(msgId)){
                                $(msg).show();
                            }
                            else{
                                $(msg).hide();
                            }
                        });
                    });
                }
            }
        }
        $('.o_searchview_facet_label').text(type);
        $('.o_facet_value').text(message);
        $('.o_searchview').removeClass('d-none');
        $('.search_content_input').addClass('d-none');
    },

    _onRemoveSearch(ev){
        $('.o_searchview_input_content').val('');
        $('.o_searchview_autocomplete').hide();
        $('.o_MessageList_message').show();
        $('.o_searchview').addClass('d-none');
        $('.search_content_input').removeClass('d-none');
    },

}

patch(ThreadViewTopbar.prototype, "search_filter_messages.ThreadViewTopbarCustom", ThreadViewTopbarCustom);