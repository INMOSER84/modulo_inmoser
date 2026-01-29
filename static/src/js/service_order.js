/** @odoo-module **/

odoo.define('inmoser_service_order.service_order', function (require) {
    'use strict';

    var core = require('web.core');
    var FormController = require('web.FormController');
    var FormView = require('web.FormView');
    var viewRegistry = require('web.view_registry');
    var _t = core._t;

    var ServiceOrderFormController = FormController.extend({
        /**
         * Override to add custom behavior for service orders
         */
        saveRecord: function () {
            var self = this;
            return this._super.apply(this, arguments).then(function (result) {
                // Custom behavior after saving a service order
                if (self.modelName === 'inmoser.service.order') {
                    var state = self.renderer.state.data.state;
                    if (state === 'done' && !self.renderer.state.data.customer_satisfaction) {
                        self.do_notify(_t('Service Order Completed'), _t('Don\'t forget to ask the customer to rate the service!'));
                    }
                }
                return result;
            });
        },
    });

    var ServiceOrderFormView = FormView.extend({
        config: _.extend({}, FormView.prototype.config, {
            Controller: ServiceOrderFormController,
        }),
    });

    viewRegistry.add('service_order_form', ServiceOrderFormView);

    console.log('Service Order JS loaded');

    return {
        ServiceOrderFormController: ServiceOrderFormController,
        ServiceOrderFormView: ServiceOrderFormView,
    };
});
